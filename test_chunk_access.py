#!/usr/bin/env python3
"""Test script to check if chunk files are accessible from retriever container."""

import os
import glob

project_id = "p_a4d103d9fd"  # Change this to your project ID

base_paths = [
    "/home/himanshu-gcp/DataRoom-ai-sheetal/uploads",
    "/app/uploads",
    "./uploads"
]

print("Testing chunk file access...")
print(f"Project ID: {project_id}\n")

for base_path in base_paths:
    projects_dir = f"{base_path}/projects"
    print(f"Checking: {projects_dir}")
    
    if os.path.exists(projects_dir):
        print(f"  ✅ Projects directory exists")
        
        proj_dir = f"{projects_dir}/{project_id}"
        if os.path.exists(proj_dir):
            print(f"  ✅ Project directory exists: {proj_dir}")
            
            derived_dir = f"{proj_dir}/derived"
            if os.path.exists(derived_dir):
                print(f"  ✅ Derived directory exists: {derived_dir}")
                
                # List file_ids
                file_ids = [d for d in os.listdir(derived_dir) if os.path.isdir(os.path.join(derived_dir, d))]
                print(f"  📁 Found {len(file_ids)} file_id(s): {file_ids[:5]}")
                
                # Find chunk files
                chunk_files = glob.glob(f"{derived_dir}/*/chunks.jsonl")
                print(f"  📄 Found {len(chunk_files)} chunk file(s)")
                
                if chunk_files:
                    print(f"  Example: {chunk_files[0]}")
            else:
                print(f"  ❌ Derived directory not found")
        else:
            print(f"  ❌ Project directory not found")
    else:
        print(f"  ❌ Projects directory not found")
    
    print()





