#!/usr/bin/env python
"""
Update API paths in test files to match actual API structure
"""

import os
import re
from pathlib import Path

def update_paths(file_path):
    """Replace API_V1_STR with empty string in test files"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace paths
    new_content = re.sub(r'f"{settings.API_V1_STR}([^"]+)', r'f"\1', content)
    
    if new_content != content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Updated {file_path}")
    else:
        print(f"No changes needed for {file_path}")

def main():
    """Find and update all test files"""
    test_dir = Path("tests/api")
    for test_file in test_dir.glob("test_*.py"):
        update_paths(test_file)

if __name__ == "__main__":
    main()