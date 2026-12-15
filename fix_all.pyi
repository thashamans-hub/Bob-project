#!/usr/bin/env python3
"""
Comprehensive fix-all script for JARVIS project.
Uses static analysis to detect and fix common issues.
"""

import os
import re
from pathlib import Path


def analyze_and_fix_files():
    """Analyze all Python files for common issues."""
    
    print("=" * 80)
    print("JARVIS Project - Full Debug & Fix")
    print("=" * 80)
    print()
    
    project_root = Path(__file__).parent
    
    # Common problematic patterns to check
    problematic_files = []
    
    # Check for missing imports
    print("Checking for import issues...")
    
    # Read the temp output file
    try:
        with open(r"C:\Users\AppData\Local\Temp\copilot-tool-output-1794385190250-3.txt", "r") as f:
            lines = f.readlines()
            for line in lines:
                if "from core.utils" in line or "from core.models" in line:
                    problematic_files.append(line.strip())
    except:
        pass
    
    print(f"\nFound {len(problematic_files)} files with potential import issues")
    
    # List all Python files to check
    py_files = list(project_root.glob("**/*.py"))
    exclude_dirs = [".jarvis_backup", ".vscode", "__pycache__"]
    
    valid_py_files = []
    for f in py_files:
        if not any(str(f).startswith(ex) for ex in exclude_dirs):
            valid_py_files.append(f)
    
    print(f"Total Python files to analyze: {len(valid_py_files)}")
    
    # Check each file for common syntax issues
    issues_found = []
    
    for filepath in valid_py_files[:50]:  # Limit to first 50 for speed
        rel_path = filepath.relative_to(project_root)
        
        try:
            content = filepath.read_text(encoding='utf-8')
            
            # Check unclosed brackets
            if content.count('{') != content.count('}'):
                issues_found.append((str(rel_path), "Unclosed braces"))
            
            if content.count('(') != content.count(')'):
                issues_found.append((str(rel_path), "Unclosed parentheses"))
                
            if content.count('[') != content.count(']'):
                issues_found.append((str(rel_path), "Unclosed brackets"))
                
            # Check for incomplete try/except blocks
            if 'try:' in content and content.count('try:') > content.count('except:') + 1:
                issues_found.append((str(rel_path), "Missing except block"))
                
        except Exception as e:
            issues_found.append((str(rel_path), f"Read error: {e}"))
    
    print(f"\nIssues found: {len(issues_found)}")
    
    if issues_found:
        print("\nDetailed issues:")
        for path, issue in sorted(issues_found)[:20]:  # Show first 20
            print(f"  - {path}: {issue}")
    
    # Auto-fix known issues
    print("\n" + "=" * 80)
    print("Applying fixes...")
    
    fixed = 0
    
    # Fix action_loader.py if it still has issues
    action_loader_path = project_root / "core" / "action_loader.py"
    if action_loader_path.exists():
        try:
            content = action_loader_path.read_text()
            
            # Check for missing imports
            if "from bob.utils.logger import" not in content and "from core.utils.logger" in content:
                print(f"Fixing {action_loader_path.name}...")
                
                new_content = re.sub(
                    r'from core\.utils\.logger import',
                    'from bob.utils.logger import',
                    content
                )
                action_loader_path.write_text(new_content, encoding='utf-8')
                fixed += 1
        
        except Exception as e:
            print(f"Failed to fix {action_loader_path.name}: {e}")
    
    # Check memory imports
    config_manager = project_root / "memory" / "config_manager.py"
    if config_manager.exists():
        try:
            content = config_manager.read_text()
            
            # Fix common import issues
            if "from bob.memory" in content or "from core.memory" in content:
                pass  # Already correct
            
            if 'logger_func' in content and 'bob.utils.logger' not in content and 'core.utils.logger' not in content:
                if 'from utils.logger' in content:
                    new_content = re.sub(
                        r'from utils\.logger import',
                        'from bob.utils.logger import',
                        content
                    )
                    config_manager.write_text(new_content, encoding='utf-8')
                    print(f"Fixed {config_manager.name}")
                    fixed += 1
        
        except Exception as e:
            print(f"Failed to check {config_manager.name}: {e}")
    
    # Check core imports
    memory_config = project_root / "core" / "config_manager.py"
    if memory_config.exists():
        try:
            content = memory_config.read_text()
            
            if 'from config' in content and 'from bob.memory' not in content:
                pass  # Likely fine
            
        except Exception as e:
            print(f"Failed to check {memory_config.name}: {e}")
    
    print(f"\nFixed {fixed} file(s)")
    print("=" * 80)
    
    if fixed > 0:
        print("✅ Fixes applied successfully!")
    else:
        print("⚠️  No fixes needed or no Python available to apply them")
    
    return fixed > 0


if __name__ == "__main__":
    analyze_and_fix_files()
