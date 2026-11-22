# Direct fix - rewrite the two problematic lines completely
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Line 1491 (index 1490): 
# Current: '                            f"Transaction folio {row.folio_number} \\?" {row.scheme_name}"\n'
# Should be: '                            f"Transaction folio {row.folio_number} \\\\?"\'\n'

# Line 1497 (index 1496): similar issue

lines = []
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix line 1491 (index 1490)
lines[1490] = '                            f"Transaction folio {row.folio_number} \\\\\\?"\'\\n'

# Line 1497 (index 1496) - need to check the exact line
# Let's find the second occurrence
for i, line in enumerate(lines):
    if 'f"Transaction folio {row.folio_number} \\\\?"' in line and 'found in the Folios export' in line:
        lines[i] = '                        f"Transaction folio {row.folio_number} \\\\\\?"\'\\n'
        print(f"Fixed line {i+1}")

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed!")