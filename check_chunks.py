#!/usr/bin/env python3
"""Check if chunk files exist and are accessible."""
import os
import glob
import sys

project_id = sys.argv[1] if len(sys.argv) > 1 else "p_a4d103d9fd"

base_path = "/home/himanshu-gcp/DataRoom-ai-sheetal/uploads"
derived_dir = f"{base_path}/projects/{project_id}/derived"

print(f"Checking project: {project_id}")
print(f"Base path: {base_path}")
print(f"Derived directory: {derived_dir}\n")

if not os.path.exists(derived_dir):
    print(f"❌ Derived directory does not exist: {derived_dir}")
    sys.exit(1)

print(f"✅ Derived directory exists\n")

# List all file_ids
file_ids = [d for d in os.listdir(derived_dir) if os.path.isdir(os.path.join(derived_dir, d))]
print(f"Found {len(file_ids)} file_id(s): {file_ids}\n")

# Check each file_id
for file_id in file_ids:
    file_dir = os.path.join(derived_dir, file_id)
    print(f"Checking {file_id}...")
    print(f"  Directory: {file_dir}")
    
    if not os.path.exists(file_dir):
        print(f"  ❌ Directory does not exist")
        continue
    
    # List version directories
    try:
        version_dirs = [d for d in os.listdir(file_dir) if os.path.isdir(os.path.join(file_dir, d))]
        print(f"  Version directories: {version_dirs}")
        
        # Find chunks.jsonl files
        chunk_files = glob.glob(f"{file_dir}/*/chunks.jsonl")
        print(f"  Found {len(chunk_files)} chunk file(s)")
        
        for chunk_file in chunk_files:
            size = os.path.getsize(chunk_file)
            print(f"    - {chunk_file} ({size} bytes)")
            
            # Try to read first line
            try:
                with open(chunk_file, 'r') as f:
                    first_line = f.readline().strip()
                    if first_line:
                        print(f"      First line preview: {first_line[:100]}...")
                    else:
                        print(f"      ⚠️  File is empty or first line is blank")
            except Exception as e:
                print(f"      ❌ Error reading file: {e}")
        
        if not chunk_files:
            print(f"  ⚠️  No chunks.jsonl files found in any version directory")
    except Exception as e:
        print(f"  ❌ Error listing directory: {e}")
    
    print()





