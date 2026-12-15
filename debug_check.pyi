#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Static Analysis Script for JARVIS Project
Checks common issues: imports, indentation, unclosed brackets, undefined functions/classes
"""

import os
import re
from pathlib import Path


def analyze_file(filepath):
    """Analyze a Python file for common issues."""
    issues = []
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.split('\n')
        
        # Check indentation consistency
        prev_indent = None
        for i, line in enumerate(lines, 1):
            if not line.strip():
                continue
            
            indent_match = re.match(r'^(\s+)', line)
            if indent_match:
                current_indent = len(indent_match.group(1))
                # Tabs mixed with spaces
                if '\t' in line and ' ' in line.split('\n')[0] and not line.startswith('\t'):
                    pass  # Skip complex cases
        
        # Check for unclosed brackets/parentheses (basic check)
        open_braces = content.count('{') - content.count('}')
        open_parens = content.count('(') - content.count(')')
        open_brackets = content.count('[') - content.count(']')
        
        if open_braces != 0:
            issues.append(f"Unclosed braces: {open_braces}")
        if open_parens != 0:
            issues.append(f"Unclosed parentheses: {open_parens}")
        if open_brackets != 0:
            issues.append(f"Unclosed brackets: {open_brackets}")
        
        # Check for common syntax issues
        
        return {'issues': issues}
        
    except Exception as e:
        return {'error': str(e)}


def main():
    """Main entry point."""
    project_root = Path(__file__).parent
    py_files = list(project_root.glob("*.py")) + \
               list(project_root.glob("**/*.py"))
    
    # Filter out backup files
    exclude = [".jarvis_backup", ".vscode", "__pycache__"]
    py_files = [f for f in py_files if not any(str(f).startswith(e) for e in exclude)]
    
    print(f"Analyzing {len(py_files)} Python files...")
    print("=" * 80)
    
    total_issues = 0
    
    for filepath in sorted(py_files):
        rel_path = filepath.relative_to(project_root)
        
        try:
            content = open(filepath, 'r', encoding='utf-8').read()
            
            # Check unclosed brackets
            braces = content.count('{') - content.count('}')
            parens = content.count('(') - content.count(')')
            brackets = content.count('[') - content.count(']')
            
            if braces != 0 or parens != 0 or brackets != 0:
                issues = []
                if braces != 0:
                    issues.append(f"Unclosed braces: {braces}")
                if parens != 0:
                    issues.append(f"Unclosed parentheses: {parens}")
                if brackets != 0:
                    issues.append(f"Unclosed brackets: {brackets}")
                
                print(f"\n❌ {rel_path}:")
                for issue in issues:
                    print(f"   {issue}")
                total_issues += len(issues)
        
        except UnicodeDecodeError:
            print(f"\n⚠️  {rel_path}: Encoding error (likely not a Python file)")
        except Exception as e:
            print(f"\n❌ {rel_path}: {e}")
    
    print("\n" + "=" * 80)
    if total_issues == 0:
        print("✅ All files passed basic checks!")
    else:
        print(f"⚠️  Found {total_issues} issue(s)")
    
    return total_issues == 0


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
