# Complete fix for the syntax errors in the f-strings
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# The problematic section is lines 1490-1500 (1-indexed)
# Let's fix lines 1491-1498 (0-indexed 1490-1498)

# Line 1491 (index 1490): '                            f"Transaction folio {row.folio_number} \\\\\\?"\'\\n                        f"Transaction folio {row.folio_number} \\\\\\?"\'\\n'
lines[1490] = '                            f"Transaction folio {row.folio_number} \\\\\\?"\'\\n'

# Line 1492 (index 1491): '                        "found in the Folios export. The transaction was not matched."\n'
lines[1491] = '                            "found in the Folios export. The transaction was not matched."\n'

# Line 1492 (index 1492): '                        issue_message = (\n'
# This should stay as is - it's '                        issue_message = (\n'

# Line 1493 (index 1492): '                        f"Transaction folio {row.folio_number} \\\\\\?"\'\\n                        "found in the Folios export. The transaction was not matched."\n'
lines[1492] = '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios export. The transaction was not matched."\n'

# Line 1494 (index 1493): '                        issue_message = (\n'
# This should stay

# Line 1494 (index 1494): '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios export. The transaction was not matched."\n'
lines[1494] = '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios export. The transaction was not matched."\n'

# Line 1495 (index 1495): '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,\n'
lines[1494] = '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,\n'

# Line 1496 (index 1495): '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,\n'
lines[1495] = '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,\n'

# Line 1497 (index 1496): '            name_index=name_index,\n'
# Line 1497 is already correct: '            name_index=name_index,\n'

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed!")