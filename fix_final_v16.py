# Fix the syntax error by directly replacing the exact byte sequences
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb') as f:
    content = f.read()

# The correct byte sequence for the f-string should be:
# b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
# Which represents: f"Transaction folio {row.folio_number} \\?"\'\\n

# Current problematic patterns:
# 1. b'f"Transaction folio {row.folio_number} \\\\?"\'\\n' - 4 backslashes, ends with \'
# 2. b'f"Transaction folio {row.folio_number} \\\\?"' - incomplete
# 3. b'f"Transaction folio {row.folio_number} \\\\?"\' - incomplete

# Fix all occurrences
content = open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb').read()

# Fix 1: Replace 4 backslashes + \' with 2 backslashes + \'
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\?"\'\\n',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
)

# Fix 2: f"Transaction folio {row.folio_number} \\\\?"\'\\n                        f"Transaction folio {row.folio_number} \\\\?"\'\\n
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        f"Transaction folio {row.folio_number} \\\\\\?"\'\\n',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                            "found in the Folios export. The transaction was not matched."'
)

# Fix 3: f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found'
)

# Fix 4: f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found'
)

# Fix 5: f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios'
)

# Fix 6: f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,'
)

# Fix 7: f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,'
)

# Write back
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'wb') as f:
    f.write(content)

print("Fixed!")