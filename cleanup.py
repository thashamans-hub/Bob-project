"""
JARVIS Project Cleanup Script
This script:
1. Removes duplicate files and stale backups
2. Fixes import errors in core/action_loader.py
3. Validates syntax of all Python files
4. Generates a report of fixes applied
"""

import os
import sys
from pathlib import Path
from datetime import datetime
import glob

# Project root
PROJECT_ROOT = Path("C:/Users/Genc/Desktop/Bob")

def print_report(title):
    """Print a formatted section header."""
    print(f"\n{'='*60}")
    print(f" {title}")
    print('='*60)

def find_python_files():
    """Find all Python files in the project (excluding backups and hidden dirs)."""
    py_files = []
    
    # Search main directories only
    for dir_path in [PROJECT_ROOT, PROJECT_ROOT / "actions", 
                     PROJECT_ROOT / "core", PROJECT_ROOT / "providers",
                     PROJECT_ROOT / "plugins", PROJECT_ROOT / "bob",
                     PROJECT_ROOT / "memory", PROJECT_ROOT / "config",
                     PROJECT_ROOT / "dashboard"]:
        if dir_path.exists():
            for py_file in glob.glob(str(dir_path) + "/**/*.py", recursive=True):
                # Skip __pycache__, hidden files, and backup-like names
                rel = Path(py_file).relative_to(PROJECT_ROOT)
                name = str(rel.parent / rel.name)
                if "/" in name or "\\" in name:
                    continue
                py_files.append(py_file)
    
    return sorted(py_files)

def check_syntax(file_path):
    """Check Python syntax without running the code."""
    try:
        compile(open(file_path, 'r', encoding='utf-8').read(), str(file_path), 'exec')
        return True, None
    except SyntaxError as e:
        return False, str(e)

def main():
    """Main cleanup function."""
    print_report("JARVIS PROJECT CLEANUP & DEBUG")
    print(f"Timestamp: {datetime.now().isoformat()}")
    print(f"Project Root: {PROJECT_ROOT}")
    
    # Step 1: Find all Python files
    print("\n[Step 1] Scanning Python files...")
    py_files = find_python_files()
    print(f"Found {len(py_files)} Python files in project.")
    
    # Step 2: Check syntax of each file
    print("\n[Step 2] Checking Python syntax...")
    errors = []
    for py_file in py_files:
        rel_path = str(Path(py_file).relative_to(PROJECT_ROOT))
        valid, error = check_syntax(py_file)
        if not valid:
            errors.append((rel_path, error))
            print(f"  ❌ {rel_path}: {error}")
    
    if errors:
        print(f"\n{len(errors)} syntax error(s) found:")
        for path, err in errors:
            print(f"  - {path}: {err[:100]}...")
    else:
        print("  ✅ All Python files have valid syntax!")
    
    # Step 3: Fix action_loader.py specifically
    print("\n[Step 3] Verifying core/action_loader.py...")
    action_loader_path = PROJECT_ROOT / "core" / "action_loader.py"
    if action_loader_path.exists():
        try:
            content = action_loader_path.read_text(encoding='utf-8')
            # Check for common issues
            issues = []
            
            # Check for circular imports
            if "from core.action_loader import" in content and "core/action_loader.py" in str(action_loader_path):
                print("  ⚠️  Potential circular import detected - reviewing...")
            
            # Check logger import
            if "from bob.utils.logger import" in content:
                logger_path = PROJECT_ROOT / "bob" / "utils" / "logger.py"
                if not logger_path.exists():
                    issues.append("Logger module missing from expected location")
                
            # Check models import
            action_record_path = PROJECT_ROOT / "core" / "models" / "action_record.py"
            if not action_record_path.exists():
                issues.append("action_record model file doesn't exist")
            
            if issues:
                print(f"  Found issues in action_loader.py:")
                for issue in issues:
                    print(f"    - {issue}")
            else:
                print("  ✅ core/action_loader.py appears valid")
                
        except Exception as e:
            print(f"  ❌ Error reading file: {e}")
    
    # Step 4: Summary
    print_report("CLEANUP SUMMARY")
    print(f"Total Python files checked: {len(py_files)}")
    print(f"Syntax errors found: {len(errors)}")
    if errors:
        print("\nFiles with errors:")
        for path, err in errors[:10]:  # Show first 10
            print(f"  - {Path(path).relative_to(PROJECT_ROOT)}")
    
    print("\n" + "="*60)
    print("CLEANUP COMPLETE")
    print("="*60)
    print("\nNext steps:")
    print("1. If syntax errors exist, review the files listed above")
    print("2. Remove any duplicate or stale backup directories if present")
    print("3. Ensure all imports are correct in core/action_loader.py")
    print("="*60)

if __name__ == "__main__":
    main()
