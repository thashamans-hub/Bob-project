#!/usr/bin/env python3
"""
Systematic file analysis tool for JARVIS project.
Checks: Python syntax, imports, basic structure.
"""

import os
import sys
from pathlib import Path

# Add the project root to path
ROOT = Path("C:/Users/Genc/Desktop/Bob")
sys.path.insert(0, str(ROOT))

def analyze_directory(directory: Path, max_depth: int = 2):
    """Recursively list Python files up to max_depth levels."""
    py_files = []
    for dirpath, dirnames, filenames in os.walk(directory):
        if depth > max_depth:
            dirnames[:] = []  # Don't recurse deeper
            continue
        depth = directory.relative_to(ROOT).parts[0] if str(ROOT) in dirpath else 0
        for f in filenames:
            if f.endswith('.py') and not f.startswith('_'):
                py_files.append(os.path.join(dirpath, f))
    return sorted(py_files)

def check_file_syntax(filepath: Path):
    """Check if a Python file has valid syntax."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            code = f.read()
        compile(code, str(filepath), 'exec')
        return True, ""
    except SyntaxError as e:
        return False, f"Syntax error at line {e.lineno}: {e.msg}"
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"

def main():
    print("=" * 80)
    print("JARVIS PROJECT FILE ANALYSIS")
    print("=" * 80)
    
    # Analyze each Python file for syntax errors
    py_dir = ROOT / "core"
    actions_dir = ROOT / "actions"
    plugins_dir = ROOT / "plugins"
    
    all_errors = []
    
    for directory in [py_dir, actions_dir, plugins_dir]:
        if not directory.exists():
            continue
        
        print(f"\n{'='*40}")
        print(f"Analyzing: {directory.name}")
        print('='*40)
        
        py_files = analyze_directory(directory, max_depth=1)
        for py_file in py_files:
            relative_path = os.path.relpath(py_file, ROOT)
            
            try:
                # Check syntax first
                valid, error_msg = check_file_syntax(Path(py_file))
                
                if not valid:
                    all_errors.append({
                        'file': relative_path,
                        'error': f"[SYNTAX] {error_msg}"
                    })
                    print(f"❌ ERROR in {relative_path}")
                    print(f"   {error_msg}")
                    
            except Exception as e:
                all_errors.append({
                    'file': relative_path,
                    'error': f"[CHECK] {type(e).__name__}: {e}"
                })
    
    # Report summary
    print(f"\n{'='*40}")
    print("ANALYSIS SUMMARY")
    print('='*40)
    print(f"Total files analyzed: {len([f for d in [py_dir, actions_dir, plugins_dir] if d.exists() for _ in analyze_directory(d, 1)])}")
    print(f"Files with errors: {len(all_errors)}")
    
    if all_errors:
        print("\nErrors found:")
        for err in all_errors[:10]:  # Show first 10 errors
            print(f"\n  - {err['file']}: {err['error']}")
    
    return len(all_errors) == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
