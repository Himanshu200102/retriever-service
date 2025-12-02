#!/usr/bin/env python3
"""Script to download a GGUF model for the agent."""
import os
import sys
import requests
from pathlib import Path
from tqdm import tqdm

# Recommended models for decision-making (small, efficient)
MODELS = {
    "phi-3-mini": {
        "url": "https://huggingface.co/microsoft/Phi-3-mini-4k-instruct-gguf/resolve/main/Phi-3-mini-4k-instruct-q4_K_M.gguf",
        "size_mb": 2400,
        "description": "Microsoft Phi-3 Mini (2.4GB) - Fast and efficient"
    },
    "llama-3.2-3b": {
        "url": "https://huggingface.co/bartowski/Llama-3.2-3B-Instruct-GGUF/resolve/main/Llama-3.2-3B-Instruct-Q4_K_M.gguf",
        "size_mb": 2400,
        "description": "Meta Llama 3.2 3B (2.4GB) - Good balance"
    },
    "qwen2.5-3b": {
        "url": "https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/main/qwen2.5-3b-instruct-q4_k_m.gguf",
        "size_mb": 2400,
        "description": "Qwen 2.5 3B (2.4GB) - Excellent for reasoning"
    }
}


def download_file(url: str, filepath: Path, chunk_size: int = 8192):
    """Download a file with progress bar."""
    response = requests.get(url, stream=True)
    total_size = int(response.headers.get('content-length', 0))
    
    with open(filepath, 'wb') as f, tqdm(
        desc=filepath.name,
        total=total_size,
        unit='B',
        unit_scale=True,
        unit_divisor=1024,
    ) as bar:
        for chunk in response.iter_content(chunk_size=chunk_size):
            if chunk:
                f.write(chunk)
                bar.update(len(chunk))


def main():
    """Download a GGUF model."""
    if len(sys.argv) < 2:
        print("Usage: python download_model.py <model_name>")
        print("\nAvailable models:")
        for name, info in MODELS.items():
            print(f"  {name}: {info['description']} ({info['size_mb']}MB)")
        sys.exit(1)
    
    model_name = sys.argv[1]
    if model_name not in MODELS:
        print(f"Error: Unknown model '{model_name}'")
        print("Available models:", ", ".join(MODELS.keys()))
        sys.exit(1)
    
    model_info = MODELS[model_name]
    models_dir = Path(__file__).parent / "models"
    models_dir.mkdir(exist_ok=True)
    
    filename = model_info["url"].split("/")[-1]
    filepath = models_dir / filename
    
    if filepath.exists():
        print(f"Model already exists at {filepath}")
        response = input("Overwrite? (y/n): ")
        if response.lower() != 'y':
            print("Cancelled.")
            sys.exit(0)
    
    print(f"Downloading {model_name}...")
    print(f"URL: {model_info['url']}")
    print(f"Size: ~{model_info['size_mb']}MB")
    print(f"Destination: {filepath}")
    
    try:
        download_file(model_info["url"], filepath)
        print(f"\n✅ Model downloaded successfully!")
        print(f"\nTo use this model, set in your .env file:")
        print(f"AGENT_MODEL_PATH={filepath.absolute()}")
    except Exception as e:
        print(f"\n❌ Error downloading model: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

