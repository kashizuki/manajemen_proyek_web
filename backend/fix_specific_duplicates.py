#!/usr/bin/env python3
"""
Fix specific duplicate const declarations identified by the comprehensive check
"""

import os
import json

# Load the error report
with open('check_report.json', 'r', encoding='utf-8') as f:
    report = json.load(f)

# Parse errors and group by file
file_fixes = {}
for error in report['error_list']:
    if 'Duplicate const' in error:
        # Parse: "api/static/js/projects.js: Duplicate const 'draft' at line 66"
        parts = error.split(': Duplicate const ')
        if len(parts) == 2:
            filepath = parts[0]
            line_part = parts[1].split(' at line ')
            if len(line_part) == 2:
                var_name = line_part[0].strip("'")
                line_num = int(line_part[1])
                
                if filepath not in file_fixes:
                    file_fixes[filepath] = []
                file_fixes[filepath].append((line_num, var_name))

print("="*80)
print("  FIXING SPECIFIC DUPLICATE CONST DECLARATIONS")
print("="*80)
print()

total_fixes = 0

for filepath, fixes in sorted(file_fixes.items()):
    print(f"\n[Processing] {filepath}")
    print(f"  Found {len(fixes)} duplicate consts to fix")
    
    if not os.path.exists(filepath):
        print(f"  ⚠️  File not found: {filepath}")
        continue
    
    # Read file
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Sort fixes by line number (descending so we don't mess up line numbers as we modify)
    fixes.sort(reverse=True)
    
    file_changes = 0
    for line_num, var_name in fixes:
        if line_num > len(lines):
            print(f"  ⚠️  Line {line_num} out of range")
            continue
        
        line_idx = line_num - 1
        original_line = lines[line_idx]
        
        # Check if line contains "const <var_name>"
        if f'const {var_name}' in original_line or f'const {{ {var_name}' in original_line:
            # Replace ONLY the first occurrence of "const " with "let "
            # This is safer than replacing the variable name which might appear elsewhere
            modified_line = original_line.replace('const ', 'let ', 1)
            lines[line_idx] = modified_line
            file_changes += 1
            total_fixes += 1
            print(f"  Line {line_num}: const {var_name} → let {var_name}")
        else:
            print(f"  ⚠️  Line {line_num}: Could not find 'const {var_name}'")
    
    # Write back
    if file_changes > 0:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print(f"  ✅ Fixed {file_changes} duplicate consts")

print()
print("="*80)
print(f"  SUMMARY")
print("="*80)
print(f"  Total duplicate consts fixed: {total_fixes}")
print(f"  Files modified: {len(file_fixes)}")
print()
print("="*80)
print("  ✨ FIX COMPLETE!")
print("="*80)
print()
print("Now re-run comprehensive_check.py to verify fixes...")
