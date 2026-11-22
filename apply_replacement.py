#!/usr/bin/env python3
"""Apply the replacement to dashboard.py"""

import sys

def main():
    # Read the original file
    with open('apps/api/src/mfd_dashboard/dashboard.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Find the exact section to replace
    start_marker = '        benchmark_return = None\n'
    start_idx = content.find(start_marker)
    if start_idx == -1:
        print("ERROR: Start marker not found!")
        return 1
    
    # Find the end of the folio_rows.append block
    append_start = content.find('folio_rows.append(')
    if append_start == -1:
        print("ERROR: folio_rows.append not found!")
        return 1
    
    # Find the matching closing brace for folio_rows.append(
    brace_count = 0
    end_idx = -1
    for i in range(content.find('folio_rows.append('), len(content)):
        if content[i] == '{':
            brace_count += 1
        elif content[i] == '}':
            brace_count -= 1
            if brace_count == 0:
                end_idx = i + 1
                break
    
    if end_idx == -1:
        print("ERROR: Could not find end of folio_rows.append block")
        return 1
    
    start_idx = content.find('        benchmark_return = None\n')
    print(f"Start: {start_idx}, End: {end_idx}")
    
    # Read the replacement content
    with open('replacement_text.txt', 'r', encoding='utf-8') as f:
        replacement = f.read()
    
    # Ensure consistent 8-space indentation
    replacement_lines = replacement.split('\n')
    indented = []
    for line in replacement.split('\n'):
        if line.strip() == '':
            indented.append('')
        else:
            indented.append('        ' + line.lstrip())
    
    replacement = '\n'.join(indented)
    
    # Build new content
    new_content = content[:content.find('        benchmark_return = None\n')] + replacement + '\n' + content[content.find('unmatched_portfolio = [') - 1:]
    
    # Write the new content
    with open('apps/api/src/mfd_dashboard/dashboard.py', 'w', encoding='utf-8') as f:
        f.write(content[:content.find('        benchmark_return = None\n')] + replacement + '\n' + content[content.find('    unmatched_portfolio = [') - 1:])
    
    print("Replacement done!")
    return 0

if __name__ == '__main__':
    sys.exit(main())