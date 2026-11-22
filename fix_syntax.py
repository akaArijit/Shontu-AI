# Fix the syntax error in the service.py file
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the syntax error - the special character is causing issues
# Find the problematic line
idx = content.find('f"Transaction folio {row.folio_number} \ufffd?"')
if idx >= 0:
    # Find the end of the line
    line_end = content.find('\n', idx)
    if line_end == -1:
        line_end = len(content)
    
    old_line = content[idx:line_end]
    print(f"Found problematic line: {repr(old_line)}")
    
    # Fix the string - replace the special character sequence
    fixed_line = old_line.replace('\ufffd?"', '?"')
    content = content[:idx] + fixed_line + content[line_end:]
    
    with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("Fixed syntax error!")
else:
    print("Could not find the problematic line")
    # Search for the pattern
    idx = content.find('Transaction folio')
    if idx >= 0:
        print(f"Found 'Transaction folio' at {idx}")
        print(repr(content[idx:idx+200]))