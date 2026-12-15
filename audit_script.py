"""
Comprehensive file audit and analysis script for JARVIS/Bob project.
Scans all Python files, checks syntax, identifies common issues.
"""

import os
import sys
from pathlib import Path
import ast


def check_syntax(filepath):
    """Check if a Python file has valid syntax."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
        ast.parse(content)
        return True, "OK"
    except SyntaxError as e:
        return False, f"Syntax error at line {e.lineno}: {e.msg}"
    except Exception as e:
        return False, str(e)


def check_common_issues(filepath):
    """Check for common Python issues."""
    issues = []
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read()
            
        # Check for bare except
        if 'except:\n' in content or 'except :\n' in content:
            issues.append("Bare 'except:' clause found")
        
        # Check for print statements (debugging)
        if 'print(' in content and '"""' not in content.split('print(')[-1].split(')')[0]:
            pass  # Don't flag prints - they might be intentional
        
        # Check for empty blocks
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if line.strip() == '' and i > 0:
                prev = lines[i-1] if i > 0 else ''
                next_line = lines[i+1] if i < len(lines)-1 else ''
                # Only flag if it looks like an accidental empty block
                if prev.rstrip().endswith(':') and not prev.rstrip().strip('):'):
                    if i < len(lines) - 1 and next_line.strip() == '':
                        issues.append(f"Potential empty block at line {i+1}")
        
    except Exception as e:
        pass
    
    return issues


def analyze_project(root_path):
    """Analyze all Python files in the project."""
    root = Path(root_path)
    
    results = {
        "total_files": 0,
        "valid_syntax": 0,
        "invalid_syntax": [],
        "common_issues": {},
        "large_files": [],
        "empty_files": []
    }
    
    # Find all Python files
    py_files = list(root.rglob("*.py"))
    results["total_files"] = len(py_files)
    
    for filepath in py_files:
        rel_path = str(filepath.relative_to(root))
        
        # Skip test files and cache dirs
        if any(skip in rel_path.lower() for skip in ['test', 'stub', '__pycache__', '.pyc']):
            continue
        
        is_valid, msg = check_syntax(filepath)
        size = filepath.stat().st_size
        
        if not is_valid:
            results["invalid_syntax"].append({
                "file": rel_path,
                "error": msg
            })
        else:
            results["valid_syntax"] += 1
            
        # Track large files (> 20KB)
        if size > 20 * 1024:
            results["large_files"].append({
                "file": rel_path,
                "size_kb": size / 1024
            })
            
        # Check for common issues (only on valid files)
        issues = check_common_issues(filepath)
        for issue in issues:
            key = issue.split(":")[0] if ":" in issue else issue[:50]
            results["common_issues"][key] = results["common_issues"].get(key, 0) + 1
    
    return results


def main():
    """Run the audit."""
    project_root = Path("C:/Users/Genc/Desktop/Bob")
    
    print(f"Scanning project: {project_root}")
    print("-" * 60)
    
    results = analyze_project(project_root)
    
    print(f"\nSummary:")
    print(f"  Total Python files: {results['total_files']}")
    print(f"  Valid syntax: {results['valid_syntax']}")
    print(f"  Invalid syntax: {len(results['invalid_syntax'])}")
    
    if results["invalid_syntax"]:
        print(f"\nFiles with syntax errors:")
        for item in results["invalid_syntax"][:10]:  # Show first 10
            print(f"  - {item['file']}: {item['error'][:80]}")
    
    if results["large_files"]:
        print(f"\nLarge files (>20KB):")
        for item in sorted(results["large_files"], key=lambda x: x['size_kb'], reverse=True)[:10]:
            print(f"  - {item['file']}: {item['size_kb']:.1f} KB")
    
    if results["common_issues"]:
        print(f"\nCommon issues found:")
        for issue, count in sorted(results["common_issues"].items(), key=lambda x: -x[1])[:10]:
            print(f"  - {issue}: {count}")
    
    return results


if __name__ == "__main__":
    main()
