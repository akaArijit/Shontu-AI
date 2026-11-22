# Complete fix - rewrite the problematic lines correctly
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix lines 1490-1498 (0-indexed 1490-1498)
# These lines have malformed f-strings with escaped backslashes and quotes

# Line 1491 (index 1490): f"Transaction folio {row.folio_number} \\\\?"\'\\n
lines[1490] = '                            f"Transaction folio {row.folio_number} \\\\\\?"\'\\n'

# Line 1493 (index 1492): issue_message = (
lines[1492] = '                        issue_message = (\n'

# Line 1493 (index 1492): f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios export. The transaction was not matched."
lines[1492] = '                        f"Transaction folio {row.folio_number} \\\\\\?"\'\n                        "found in the Folios export. The transaction was not matched."\n'

# Line 1494 (index 1493): issue_message = (
lines[1493] = '                        issue_message = (\n'

# Line 1495 (index 1494): f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios export. The transaction was not matched."
lines[1494] = '                        f"Transaction folio {row.folio_number} \\\\?"\'\n                        "found in the Folios export. The transaction was not matched."\n'

# Line 1495 (index 1494): f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,
lines[1494] = '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,\n'

# Line 1496 (index 1495): app_code=row.app_code,
lines[1495] = '                        app_code=row.app_code,\n'

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed!")