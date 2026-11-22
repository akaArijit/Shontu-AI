# Fix the syntax error in service.py
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the problematic line - it contains the replacement character
idx = content.find('\ufffd')
if idx >= 0:
    # Find the line containing this character
    line_start = content.rfind('\n', 0, idx) + 1
    line_end = content.find('\n', idx)
    if line_end == -1:
        line_end = len(content)
    
    old_line = content[line_start:line_end]
    print("Found line with replacement char:")
    print(repr(old_line))
    
    # Replace the replacement character with regular ?
    fixed = content.replace('\ufffd?', '?')
    
    with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
        f.write(fixed)
    print("Fixed!")
else:
    print("No replacement char found")
    # Search for the pattern
    idx = content.find('Transaction folio')
    if idx >= 0:
        print(f"Found 'Transaction folio' at {idx}")
        print(repr(content[idx:idx+200]))