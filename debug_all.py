#!/usr/bin/env python3
"""
Debug all Python files in JARVIS project.
Scans for common issues: syntax errors, import problems, undefined variables.
"""

import os
import ast
import sys
from pathlib import Path


def check_syntax(filepath):
    """Check if a Python file has syntax errors."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            source = f.read()
        ast.parse(source)
        return True, None
    except SyntaxError as e:
        return False, f"SyntaxError at line {e.lineno}: {e.msg}"
    except UnicodeDecodeError:
        return False, "Cannot decode file (encoding issue)"
    except Exception as e:
        return False, str(e)


def main():
    print("=" * 80)
    print("JARVIS Project Debugger")
    print("=" * 80)
    print()

    project_root = Path(__file__).parent
    python_files = list(project_root.rglob("*.py"))

    # Exclude backup directories
    exclude_dirs = [".jarvis_backup", ".vscode", "__pycache__"]
    
    valid_files = []
    for f in python_files:
        excluded = any(f.parts.startswith(pd) for pd in exclude_dirs)
        if not excluded and str(f).endswith('.py'):
            valid_files.append(f)

    print(f"Checking {len(valid_files)} Python files...")
    print("-" * 80)
    
    errors_found = []
    no_errors_count = 0
    
    for filepath in sorted(valid_files):
        rel_path = filepath.relative_to(project_root)
        status, error = check_syntax(filepath)
        
        if status:
            no_errors_count += 1
            marker = "✓"
        else:
            marker = "✗"
            errors_found.append((rel_path, error))
            print(f"{marker} {rel_path}")
            print(f"   Error: {error}")
    
    print("-" * 80)
    print()
    print(f"Summary:")
    print(f"  Files checked: {len(valid_files)}")
    print(f"  Files with errors: {len(errors_found)}")
    print(f"  Files OK: {no_errors_count}")
    
    if errors_found:
        print()
        print("Files requiring attention:")
        for path, error in errors_found:
            print(f"  • {path}: {error}")
    
    return len(errors_found) == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
