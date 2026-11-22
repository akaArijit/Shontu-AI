# Fix the syntax error by rewriting the problematic lines correctly
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix line 1491 (index 1490)
# Current: '                            f"Transaction folio {row.folio_number} \\\\?"\'\\n                            "found in the Folios export. The transaction was not matched."\n'
# Should be: '                            f"Transaction folio {row.folio_number} \\\\?"\\n                            "found in the Folios export. The transaction was not matched."\n'
lines[1490] = '                            f"Transaction folio {row.folio_number} \\\\?"\\n                            "found in the Folios export. The transaction was not matched."\n'

# Fix line 1492 (index 1491)
# Current: '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios export. The transaction was not matched."\n'
lines[1491] = '                        f"Transaction folio {row.folio_number} \\\\?"\\n                        "found in the Folios export. The transaction was not matched."\n'

# Line 1493 (index 1492) seems OK - it's just the continuation string

# Fix line 1494 (index 1493)
# Current: '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,\n'
lines[1493] = '                        f"Transaction folio {row.folio_number} \\\\?"\\n            code_index=code_index,\n'

# Fix line 1495 (index 1494)
# Current: '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,\n'
lines[1494] = '                        f"Transaction folio {row.folio_number} \\\\?"\\n            code_index=code_index,\n'

# Fix line 1499 (index 1498)
# Current: '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n\n'
lines[1498] = '                        f"Transaction folio {row.folio_number} \\\\?"\\n\n'

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed quote escaping!")