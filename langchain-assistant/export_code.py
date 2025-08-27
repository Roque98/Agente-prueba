#!/usr/bin/env python3
"""
Script to export all necessary code files to a single text file
Excludes .env files, virtual environments, and other unnecessary files
"""

import os
import glob
from datetime import datetime

def should_include_file(file_path):
    """Determine if a file should be included in the export"""
    
    # Files to exclude
    exclude_patterns = [
        '*.env*',
        '*/__pycache__/*',
        '*/venv/*',
        '*/node_modules/*',
        '*.pyc',
        '*.pyo',
        '*.pyd',
        '*.so',
        '*.egg-info/*',
        '*/.git/*',
        '*/.vscode/*',
        '*/build/*',
        '*/dist/*',
        '*.log',
        '*.tmp',
        '*.cache',
        'export_code.py',  # Don't include this script itself
        'code_export.txt'  # Don't include previous exports
    ]
    
    # Directories to exclude
    exclude_dirs = [
        'venv', '__pycache__', '.git', '.vscode', 'node_modules',
        'build', 'dist', '.pytest_cache', '.coverage'
    ]
    
    # Check if file matches exclude patterns
    for pattern in exclude_patterns:
        if glob.fnmatch.fnmatch(file_path.replace('\\', '/'), pattern):
            return False
    
    # Check if file is in excluded directories
    path_parts = file_path.replace('\\', '/').split('/')
    for part in path_parts:
        if part in exclude_dirs:
            return False
    
    return True

def get_file_extension_comment(file_path):
    """Get appropriate comment syntax for file type"""
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext in ['.py']:
        return '#'
    elif ext in ['.js', '.ts', '.jsx', '.tsx']:
        return '//'
    elif ext in ['.html', '.xml']:
        return '<!-- -->'
    elif ext in ['.css']:
        return '/* */'
    elif ext in ['.sql']:
        return '--'
    elif ext in ['.yml', '.yaml']:
        return '#'
    elif ext in ['.json']:
        return None  # JSON doesn't support comments
    else:
        return '#'  # Default

def export_code_to_file(root_dir, output_file='code_export.txt'):
    """Export all necessary code files to a single text file"""
    
    included_extensions = [
        '.py', '.js', '.ts', '.jsx', '.tsx', '.html', '.css',
        '.json', '.yml', '.yaml', '.md', '.txt', '.sql',
        '.ini', '.cfg', '.conf', '.toml'
    ]
    
    with open(output_file, 'w', encoding='utf-8') as output:
        # Write header
        output.write("=" * 80 + "\n")
        output.write(f"CODE EXPORT - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        output.write("LangChain SQL Assistant Project\n")
        output.write("=" * 80 + "\n\n")
        
        # Write project structure first
        output.write("PROJECT STRUCTURE:\n")
        output.write("-" * 40 + "\n")
        
        for root, dirs, files in os.walk(root_dir):
            # Filter directories
            dirs[:] = [d for d in dirs if should_include_file(os.path.join(root, d))]
            
            level = root.replace(root_dir, '').count(os.sep)
            indent = '  ' * level
            output.write(f"{indent}{os.path.basename(root)}/\n")
            
            sub_indent = '  ' * (level + 1)
            for file in files:
                file_path = os.path.join(root, file)
                if should_include_file(file_path) and any(file.endswith(ext) for ext in included_extensions):
                    output.write(f"{sub_indent}{file}\n")
        
        output.write("\n" + "=" * 80 + "\n")
        output.write("FILE CONTENTS:\n")
        output.write("=" * 80 + "\n\n")
        
        # Walk through directory and process files
        file_count = 0
        for root, dirs, files in os.walk(root_dir):
            # Filter directories to avoid excluded ones
            dirs[:] = [d for d in dirs if should_include_file(os.path.join(root, d))]
            
            for file in sorted(files):
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, root_dir)
                
                # Check if file should be included
                if not should_include_file(file_path):
                    continue
                
                # Check file extension
                if not any(file.endswith(ext) for ext in included_extensions):
                    continue
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Write file header
                    output.write("/" * 80 + "\n")
                    output.write(f"// FILE: {relative_path}\n")
                    output.write("/" * 80 + "\n")
                    
                    # Write content
                    output.write(content)
                    
                    # Ensure proper spacing between files
                    if not content.endswith('\n'):
                        output.write('\n')
                    output.write('\n')
                    
                    file_count += 1
                    print(f"Exported: {relative_path}")
                
                except Exception as e:
                    output.write(f"// ERROR reading {relative_path}: {str(e)}\n\n")
                    print(f"Error reading {relative_path}: {str(e)}")
        
        # Write footer
        output.write("=" * 80 + "\n")
        output.write(f"EXPORT COMPLETED - {file_count} files exported\n")
        output.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        output.write("=" * 80 + "\n")
    
    print(f"\nExport completed! {file_count} files exported to {output_file}")

if __name__ == "__main__":
    # Get the current directory (project root)
    project_root = os.path.dirname(os.path.abspath(__file__))
    
    print("Starting code export...")
    print(f"Project root: {project_root}")
    
    # Export code
    export_code_to_file(project_root)
    
    print("Code export finished!")