# Direct fix - rewrite the problematic lines completely
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Line 1491 (index 1490) - current: '                            f"Transaction folio {row.folio_number} \\\\?"\'\\n'
# Should be: f"Transaction folio {row.folio_number} \\\\?"'
# The issue is the f-string ends with \"' which is wrong
# Fix: use proper escaping for the backslash-question mark sequence

# Line 1491 (index 1490): currently has f"Transaction folio {row.folio_number} \\?"'
# Need: f"Transaction folio {row.folio_number} \\?"'
# In Python source code, this means: 'f"Transaction folio {row.folio_number} \\\\?"\'\\n'

# Line 1497 (index 1496): currently f"Transaction folio {row.folio_number} \\?"'
# Need: f"Transaction folio {row.folio_number} \\?"'
# This line is: '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios export. The transaction was not matched."\n'

lines[1490] = '                            f"Transaction folio {row.folio_number} \\\\\\?"\'\\n'
lines[1496] = '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n'

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed!")