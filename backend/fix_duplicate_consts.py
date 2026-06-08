#!/usr/bin/env python3
"""
Fix duplicate const declarations in JavaScript files
Automatically changes duplicate 'const' to 'let' within the same scope
"""

import os
import re
import json

# Track changes
changes_made = []

def fix_duplicate_consts_in_file(filepath):
    """Fix duplicate const declarations in a single JavaScript file"""
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Track declared const variable names by their scope depth (approximated by indentation)
    declared_consts = {}
    current_scope_depth = 0
    file_changes = 0
    
    for i, line in enumerate(lines, 1):
        # Calculate approximate scope depth based on indentation
        stripped = line.lstrip()
        if not stripped:
            continue
            
        indent_level = len(line) - len(stripped)
        
        # Reset scope tracking when we see closing braces at lower indentation
        if stripped.startswith('}'):
            # Clean up consts at deeper scopes
            keys_to_remove = [k for k in declared_consts if declared_consts[k] > indent_level]
            for k in keys_to_remove:
                del declared_consts[k]
        
        # Check if line declares a const
        const_match = re.match(r'^(\s*)const\s+([a-zA-Z_$][a-zA-Z0-9_$]*)\s*=', line)
        if const_match:
            spaces = const_match.group(1)
            var_name = const_match.group(2)
            
            # Check if this const was already declared at a similar or shallower scope
            if var_name in declared_consts:
                # This is a duplicate - change to let
                old_line = line
                new_line = line.replace('const ' + var_name, 'let ' + var_name, 1)
                lines[i-1] = new_line
                file_changes += 1
                changes_made.append({
                    'file': filepath,
                    'line': i,
                    'variable': var_name,
                    'old': old_line.strip(),
                    'new': new_line.strip()
                })
                print(f"  Line {i}: const {var_name} → let {var_name}")
            else:
                # First declaration - track it
                declared_consts[var_name] = indent_level
    
    # Write back if changes were made
    if file_changes > 0:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print(f"  ✅ Fixed {file_changes} duplicate consts in {os.path.basename(filepath)}")
        return file_changes
    else:
        print(f"  ✅ No duplicates found in {os.path.basename(filepath)}")
        return 0

def main():
    print("="*80)
    print("  FIXING DUPLICATE CONST DECLARATIONS")
    print("="*80)
    print()
    
    js_files = [
        'api/static/js/projects.js',
        'api/static/js/project_detail.js',
        'api/static/js/work_detail.js',
        'api/static/js/profile.js',
        'api/static/js/task_report.js'
    ]
    
    total_fixes = 0
    
    for js_file in js_files:
        print(f"\n[Processing] {js_file}")
        if os.path.exists(js_file):
            fixes = fix_duplicate_consts_in_file(js_file)
            total_fixes += fixes
        else:
            print(f"  ⚠️  File not found: {js_file}")
    
    print()
    print("="*80)
    print(f"  SUMMARY")
    print("="*80)
    print(f"  Total fixes applied: {total_fixes}")
    print(f"  Files modified: {len([f for f in js_files if os.path.exists(f)])}")
    print()
    
    # Save detailed report
    report = {
        'total_fixes': total_fixes,
        'changes': changes_made
    }
    
    with open('duplicate_const_fixes.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    
    print(f"  📄 Detailed report saved to: duplicate_const_fixes.json")
    print()
    print("="*80)
    print("  ✨ FIX COMPLETE!")
    print("="*80)

if __name__ == '__main__':
    main()
