# Direct fix - rewrite the specific lines with proper escaping
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Line 1491 (0-indexed: 1490)
# Original problematic line: '                            f"Transaction folio {row.folio_number} \\?" {row.scheme_name}"\n'
# Need to change to use double backslash and proper quote handling

lines = []
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Line 1491 (index 1490) - fix the f-string
# The issue: f"Transaction folio {row.folio_number} \?" {row.scheme_name}" 
# The problem is the \? inside the f-string expression
# Fix: Use double backslash and single quotes for the outer string

lines[1490] = '                            f"Transaction folio {row.folio_number} \\\\\\?"\'\\n'

# Line 1497 (index 1496)
lines[1496] = '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n'

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed!")