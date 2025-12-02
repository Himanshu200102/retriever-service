"""Summarization and context-compression module using Llama GGUF with provenance headers and citations."""

import logging
import os
import re
from typing import List, Optional, Dict, Tuple, Any

import numpy as np
import httpx
from agent import get_agent
from config import settings
from models import ChunkResult

logger = logging.getLogger(__name__)


class ChunkSummarizer:
    """
    Summarizes chunks using the Llama GGUF model, with:
    - Query-aware context compression (extractive + LLM)
    - Provenance headers (Doc, Page, Section)
    - Token-aware context merging (1,000-2,500 tokens)
    - Citation extraction and enforcement
    """

    def __init__(self):
        """Initialize the summarizer with the agent's model."""
        self.agent = get_agent()
        self.model = self.agent.model if hasattr(self.agent, "model") else None
        self._embedding_model = None  # Lazy-loaded sentence embedding model
        self._tokenizer = None  # Lazy-loaded tokenizer for token counting
        self._file_name_cache: Dict[str, str] = {}  # Cache for file_id -> filename mapping

    # ---------------------------
    # Public API
    # ---------------------------

    def summarize_chunks(
        self,
        chunks: List[ChunkResult],
        query: str,
        projectid: Optional[str] = None,
        max_chunks_to_summarize: int = 15,  # Retrieve 15 chunks as requested
        sentences_per_chunk: int = 5,
        min_context_tokens: int = 1000,
        max_context_tokens: int = 2500,
    ) -> Optional[Dict[str, Any]]:
        """
        Summarize the top chunks related to a query, with context compression and citations.

        Pipeline:
        1. Take top-N chunks by score (default 15)
        2. Extractive compression per chunk (keep top-K sentences)
        3. Add provenance headers: [Doc: X | Page: Y | Section: Z]
        4. Merge context blocks with token limits (1,000-2,500 tokens)
        5. LLM generates answer with enforced citations
        6. Extract and format citations

        Returns:
            Dict with 'summary' (str) and 'compression_stats' (dict), or None if summarization fails
        """
        if not chunks:
            return None

        # Fetch file names for all unique file IDs in chunks
        if projectid:
            self._fetch_file_names(projectid, chunks)

        # Even if LLM model is not available, we can still do extractive compression and show stats
        # The LLM step will be skipped, but compression stats will still be generated
        llm_available = self.model is not None
        if not llm_available:
            logger.warning("Llama model not available. Will perform extractive compression only (no LLM summarization).")

        # Take top N chunks (already sorted by relevance score)
        chunks_to_summarize = chunks[:max_chunks_to_summarize]
        if not chunks_to_summarize:
            return None

        try:
            # Calculate original stats
            original_total_chars = sum(len(chunk.text) for chunk in chunks_to_summarize)
            original_total_tokens = sum(self._count_tokens(chunk.text) for chunk in chunks_to_summarize)
            original_total_sentences = sum(len(self._split_into_sentences(chunk.text)) for chunk in chunks_to_summarize)

            # 3A. Extractive compression (semantic shrinking)
            compressed_texts, compression_info = self._compress_chunks_extractive(
                chunks_to_summarize,
                query=query,
                sentences_per_chunk=sentences_per_chunk,
            )

            # Calculate compressed stats
            compressed_total_chars = sum(len(text) for text in compressed_texts.values())
            compressed_total_tokens = sum(self._count_tokens(text) for text in compressed_texts.values())
            compressed_total_sentences = sum(info.get('sentences_kept', 0) for info in compression_info.values())

            # 4A. Add provenance headers and merge context blocks
            final_context, context_stats = self._build_final_context(
                chunks_to_summarize,
                compressed_texts,
                min_tokens=min_context_tokens,
                max_tokens=max_context_tokens,
            )

            # 5. LLM compression / summarization with citation enforcement (if model available)
            if llm_available:
                prompt = self._create_citation_prompt(query, final_context)

                response = self.model(
                    prompt,
                    max_tokens=800,  # Allow more tokens for citations
                    temperature=0.3,  # Lower temperature for more focused summaries
                    stop=["</answer>", "\n\n\n"],
                    echo=False,
                )

                answer = response["choices"][0]["text"].strip()
                answer = self._clean_summary(answer)

                # 6. Citation extraction (automatic)
                answer_with_citations = self._extract_and_format_citations(
                    answer, chunks_to_summarize
                )
            else:
                # If LLM not available, create a simple summary from compressed chunks
                answer_with_citations = self._create_fallback_summary(
                    chunks_to_summarize, query, compressed_texts
                )

            # Build compression statistics
            compression_stats = {
                "chunks_processed": len(chunks_to_summarize),
                "original": {
                    "total_chars": original_total_chars,
                    "total_tokens": original_total_tokens,
                    "total_sentences": original_total_sentences,
                    "avg_chars_per_chunk": original_total_chars // len(chunks_to_summarize) if chunks_to_summarize else 0,
                    "avg_tokens_per_chunk": original_total_tokens // len(chunks_to_summarize) if chunks_to_summarize else 0,
                },
                "after_extractive_compression": {
                    "total_chars": compressed_total_chars,
                    "total_tokens": compressed_total_tokens,
                    "total_sentences": compressed_total_sentences,
                    "avg_chars_per_chunk": compressed_total_chars // len(compressed_texts) if compressed_texts else 0,
                    "avg_tokens_per_chunk": compressed_total_tokens // len(compressed_texts) if compressed_texts else 0,
                    "compression_ratio": round(compressed_total_chars / original_total_chars, 3) if original_total_chars > 0 else 0,
                    "sentences_kept_per_chunk": sentences_per_chunk,
                },
                "final_context": {
                    "blocks_used": context_stats.get("blocks_used", 0),
                    "total_tokens": context_stats.get("total_tokens", 0),
                    "target_range": f"{min_context_tokens}-{max_context_tokens}",
                },
                "summary": {
                    "length_chars": len(answer_with_citations),
                    "length_tokens": self._count_tokens(answer_with_citations),
                }
            }

            logger.info(
                f"Generated compressed summary for {len(chunks_to_summarize)} chunks with citations. "
                f"Compression: {compression_stats['after_extractive_compression']['compression_ratio']:.1%}"
            )
            
            return {
                "summary": answer_with_citations,
                "compression_stats": compression_stats
            }

        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return None

    # ---------------------------
    # Token counting
    # ---------------------------

    def _get_tokenizer(self):
        """Lazy-load tokenizer for token counting (approximate if tiktoken not available)."""
        if self._tokenizer is None:
            try:
                import tiktoken

                # Use cl100k_base (GPT-4 tokenizer) as a reasonable approximation
                self._tokenizer = tiktoken.get_encoding("cl100k_base")
                logger.info("Loaded tiktoken for token counting")
            except ImportError:
                logger.warning(
                    "tiktoken not available, using approximate token counting (4 chars = 1 token)"
                )
                self._tokenizer = None
        return self._tokenizer

    def _count_tokens(self, text: str) -> int:
        """Count tokens in text using tiktoken or approximation."""
        tokenizer = self._get_tokenizer()
        if tokenizer:
            return len(tokenizer.encode(text))
        else:
            # Approximation: ~4 characters per token
            return len(text) // 4

    # ---------------------------
    # Extractive compression
    # ---------------------------

    def _get_embedding_model(self):
        """Lazy-load sentence embedding model, shared with LanceDB config if available."""
        if self._embedding_model is None:
            try:
                from sentence_transformers import SentenceTransformer

                model_name = getattr(
                    settings, "lancedb_embedding_model", "all-MiniLM-L6-v2"
                ) or "all-MiniLM-L6-v2"
                self._embedding_model = SentenceTransformer(model_name)
                logger.info(f"Loaded sentence embedding model for compression: {model_name}")
            except Exception as e:
                logger.error(f"Failed to load embedding model for compression: {e}")
                raise
        return self._embedding_model

    def _split_into_sentences(self, text: str) -> List[str]:
        """Very lightweight sentence splitter."""
        if not text:
            return []
        # Split on punctuation followed by whitespace, keep punctuation
        parts = re.split(r"(?<=[.!?])\s+", text.strip())
        # Filter out empty pieces
        return [s.strip() for s in parts if s.strip()]

    def _compress_chunks_extractive(
        self,
        chunks: List[ChunkResult],
        query: str,
        sentences_per_chunk: int = 5,
    ) -> Tuple[Dict[str, str], Dict[str, Dict]]:
        """
        For each chunk, keep only the top-K most query-relevant sentences.

        Returns:
            Tuple of:
            - Dict mapping chunk_ref -> compressed text (without provenance header)
            - Dict mapping chunk_ref -> compression info (sentences_kept, sentences_total, etc.)
        """
        model = self._get_embedding_model()

        # Encode query once
        query_embedding = model.encode(query)

        compressed: Dict[str, str] = {}
        compression_info: Dict[str, Dict] = {}

        for chunk in chunks:
            sentences = self._split_into_sentences(chunk.text)
            if not sentences:
                continue

            try:
                sent_embeddings = model.encode(sentences)
            except Exception as e:
                logger.warning(
                    f"Failed to embed sentences for chunk {chunk.chunk_ref}: {e}"
                )
                continue

            # Cosine similarity between query and each sentence
            q = np.array(query_embedding)
            s = np.array(sent_embeddings)
            # Normalize
            q_norm = q / (np.linalg.norm(q) + 1e-8)
            s_norm = s / (np.linalg.norm(s, axis=1, keepdims=True) + 1e-8)
            sims = s_norm @ q_norm

            # Get indices of top-K sentences
            k = min(sentences_per_chunk, len(sentences))
            top_idx = np.argsort(-sims)[:k]
            # Preserve original order of sentences in text
            top_idx_sorted = sorted(top_idx.tolist())

            selected_sentences = [sentences[i] for i in top_idx_sorted]
            compressed_text = " ".join(selected_sentences)
            compressed[chunk.chunk_ref] = compressed_text
            
            # Store compression info
            compression_info[chunk.chunk_ref] = {
                "sentences_total": len(sentences),
                "sentences_kept": k,
                "compression_ratio": round(k / len(sentences), 3) if sentences else 0,
            }

        return compressed, compression_info

    # ---------------------------
    # Context building with provenance
    # ---------------------------

    def _build_provenance_header(self, chunk: ChunkResult) -> str:
        """
        Build provenance header in format: [Doc: <filename> | Page: <page> | Section: <section>]
        
        These headers are NOT shown to the user later, but allow the LLM to cite correctly.
        """
        parts = []
        
        # Doc: Use filename if available, otherwise fileid
        doc_name = self._get_file_name(chunk.fileid)
        parts.append(f"Doc: {doc_name}")
        
        # Page: Use page range
        page_start = chunk.page_range[0] if chunk.page_range else 1
        parts.append(f"Page: {page_start}")
        
        # Section: Use section_path if available
        if chunk.section_path:
            section = " > ".join(chunk.section_path)
            parts.append(f"Section: {section}")
        
        return f"[{' | '.join(parts)}]"

    def _build_final_context(
        self,
        chunks: List[ChunkResult],
        compressed_texts: Dict[str, str],
        min_tokens: int = 1000,
        max_tokens: int = 2500,
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Build final context with provenance headers, merging blocks to fit token limits.
        
        Target: 1,000-2,500 tokens to fit within small open-source LLM window.
        
        Returns:
            Tuple of (final_context_string, stats_dict)
        """
        context_blocks = []
        total_tokens = 0

        for chunk in chunks:
            compressed_text = compressed_texts.get(chunk.chunk_ref, chunk.text)
            if not compressed_text:
                continue

            # Build provenance header
            header = self._build_provenance_header(chunk)
            
            # Build block: header + compressed text
            block = f"{header}\n{compressed_text}"
            block_tokens = self._count_tokens(block)

            # Check if adding this block would exceed max_tokens
            if total_tokens + block_tokens > max_tokens:
                # If we're below min_tokens, try to add a truncated version
                if total_tokens < min_tokens:
                    remaining_tokens = max_tokens - total_tokens
                    # Truncate the compressed text to fit
                    truncated = self._truncate_to_tokens(
                        compressed_text, remaining_tokens - self._count_tokens(header) - 10
                    )
                    if truncated:
                        block = f"{header}\n{truncated}"
                        context_blocks.append(block)
                        total_tokens += self._count_tokens(block)
                break

            context_blocks.append(block)
            total_tokens += block_tokens

            # If we've reached a good size (above min_tokens), we can stop early
            if total_tokens >= min_tokens and len(context_blocks) >= 3:
                # But continue if we're still below max_tokens and have more chunks
                if total_tokens + 200 > max_tokens:  # Leave some buffer
                    break

        final_context = "\n\n".join(context_blocks)
        stats = {
            "blocks_used": len(context_blocks),
            "total_tokens": total_tokens,
        }
        logger.info(
            f"Built final context: {len(context_blocks)} blocks, ~{total_tokens} tokens"
        )
        return final_context, stats

    def _truncate_to_tokens(self, text: str, max_tokens: int) -> str:
        """Truncate text to approximately max_tokens."""
        if max_tokens <= 0:
            return ""
        
        tokenizer = self._get_tokenizer()
        if tokenizer:
            tokens = tokenizer.encode(text)
            if len(tokens) <= max_tokens:
                return text
            truncated_tokens = tokens[:max_tokens]
            return tokenizer.decode(truncated_tokens)
        else:
            # Approximation
            max_chars = max_tokens * 4
            return text[:max_chars] + "..." if len(text) > max_chars else text

    # ---------------------------
    # Prompt construction with citation enforcement
    # ---------------------------

    def _create_citation_prompt(self, query: str, final_context: str) -> str:
        """
        Create prompt that enforces citation format.
        
        Format: (Citation: Doc=<DOC_ID>, Page=<PAGE>)
        """
        prompt = f"""You are a data-room assistant.

You MUST answer based ONLY on the provided context.

If the context does not contain the answer, say "Not found in the provided documents."

When citing, use this format:
(Citation: Doc=<DOC_ID>, Page=<PAGE>)

# Query:
{query}

# Context:
{final_context}

# Answer:"""
        return prompt

    # ---------------------------
    # Citation extraction
    # ---------------------------

    def _extract_and_format_citations(
        self, answer: str, chunks: List[ChunkResult]
    ) -> str:
        """
        Extract citations from answer and ensure they're properly formatted.
        
        Looks for patterns like:
        - (Citation: Doc=X, Page=Y)
        - Doc: X | Page: Y (from provenance headers)
        
        Also attaches source metadata if citations are missing.
        """
        # Pattern to match citation format: (Citation: Doc=..., Page=...)
        citation_pattern = r"\(Citation:\s*Doc=([^,]+),\s*Page=(\d+)\)"
        
        # Find all citations in the answer
        citations_found = re.findall(citation_pattern, answer, re.IGNORECASE)
        
        # Create a mapping of file_id -> filename for citation replacement
        file_id_to_name = {}
        for chunk in chunks:
            if chunk.fileid:
                file_id_to_name[chunk.fileid] = self._get_file_name(chunk.fileid)
        
        # Replace file IDs with file names in citations
        def replace_citation(match):
            doc_ref = match.group(1)
            page = match.group(2)
            # If doc_ref is a file_id, replace with filename
            if doc_ref in file_id_to_name:
                doc_ref = file_id_to_name[doc_ref]
            return f"(Citation: Doc={doc_ref}, Page={page})"
        
        # If no citations found, try to infer from context
        if not citations_found:
            # Check if answer mentions any fileids or page numbers
            fileid_pattern = r"\b(f_[a-z0-9]+|p_[a-z0-9]+)\b"
            page_pattern = r"\b(page|pages?)\s+(\d+)\b"
            
            fileids_mentioned = re.findall(fileid_pattern, answer, re.IGNORECASE)
            pages_mentioned = re.findall(page_pattern, answer, re.IGNORECASE)
            
            # If we find mentions but no citations, add them at the end
            if fileids_mentioned or pages_mentioned:
                # Try to match with chunks
                sources = []
                for chunk in chunks[:5]:  # Check top 5 chunks
                    if chunk.fileid in answer or any(
                        str(p) in answer for p in chunk.page_range
                    ):
                        file_name = self._get_file_name(chunk.fileid)
                        sources.append(f"(Citation: Doc={file_name}, Page={chunk.page_range[0]})")
                
                if sources:
                    answer += "\n\nSources: " + ", ".join(set(sources))
        
        # Ensure citations are properly formatted with file names
        answer = re.sub(citation_pattern, replace_citation, answer, flags=re.IGNORECASE)
        
        return answer

    def _create_fallback_summary(
        self,
        chunks: List[ChunkResult],
        query: str,
        compressed_texts: Dict[str, str]
    ) -> str:
        """Create a simple summary when LLM is not available."""
        summary_parts = [f"Based on the query '{query}', here are the key points from the documents:\n"]
        
        for i, chunk in enumerate(chunks[:5], 1):  # Top 5 chunks
            compressed = compressed_texts.get(chunk.chunk_ref, chunk.text[:200])
            summary_parts.append(f"{i}. {compressed[:150]}...")
            if chunk.page_range:
                summary_parts.append(f"   (Source: {chunk.fileid}, Page {chunk.page_range[0]})")
        
        return "\n".join(summary_parts)

    # ---------------------------
    # File name fetching
    # ---------------------------

    def _fetch_file_names(self, projectid: str, chunks: List[ChunkResult]) -> None:
        """Fetch file names from chunking service and cache them."""
        if not projectid or not chunks:
            return
        
        # Get unique file IDs from chunks
        unique_file_ids = list(set(chunk.fileid for chunk in chunks if chunk.fileid))
        if not unique_file_ids:
            return
        
        # Check cache first - only fetch if we don't have all file names
        missing_file_ids = [fid for fid in unique_file_ids if fid not in self._file_name_cache]
        if not missing_file_ids:
            return  # All file names already cached
        
        try:
            chunking_service_url = os.getenv("CHUNKING_SERVICE_URL", "http://localhost:8002")
            auth_token = os.getenv("CHUNKING_SERVICE_AUTH_TOKEN")
            
            headers = {}
            if auth_token:
                headers["Authorization"] = f"Bearer {auth_token}"
            
            # Use sync httpx client
            with httpx.Client(timeout=10.0) as client:
                response = client.get(
                    f"{chunking_service_url}/projects/{projectid}/files",
                    params={"user_id": "temp_user_001"},
                    headers=headers
                )
                
                if response.status_code == 200:
                    files = response.json()
                    for file_info in files:
                        file_id = file_info.get("_id") or file_info.get("id")
                        filename = file_info.get("filename") or file_info.get("name")
                        if file_id and filename and file_id in missing_file_ids:
                            self._file_name_cache[file_id] = filename
        except Exception as e:
            logger.warning(f"Failed to fetch file names: {e}")
    
    def _get_file_name(self, fileid: str) -> str:
        """Get file name from cache, or return fileid if not found."""
        return self._file_name_cache.get(fileid, fileid)

    # ---------------------------
    # Utils
    # ---------------------------

    def _clean_summary(self, summary: str) -> str:
        """Clean and format the summary text."""
        summary = summary.strip()

        prefixes_to_remove = [
            "Summary:",
            "Here's a summary:",
            "Based on the chunks:",
            "The summary is:",
            "Answer:",
            "# Answer:",
        ]

        for prefix in prefixes_to_remove:
            if summary.lower().startswith(prefix.lower()):
                summary = summary[len(prefix) :].strip()

        if summary and not summary[0].isupper():
            summary = (
                summary[0].upper() + summary[1:] if len(summary) > 1 else summary.upper()
            )

        return summary


# Global summarizer instance
_summarizer_instance: Optional[ChunkSummarizer] = None


def get_summarizer() -> ChunkSummarizer:
    """Get or create the global summarizer instance."""
    global _summarizer_instance
    if _summarizer_instance is None:
        _summarizer_instance = ChunkSummarizer()
    return _summarizer_instance
