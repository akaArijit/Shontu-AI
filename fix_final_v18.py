# Fix the syntax error in the service.py file
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb') as f:
    content = f.read()

# The correct f-string should be: f"Transaction folio {row.folio_number} \\?"\'\\n
# In bytes: b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
# Current problematic: b'f"Transaction folio {row.folio_number} \\?"\'\\n' (only 1 backslash in the middle)

# Fix all occurrences
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\?"\'\\n',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
)

# Also fix the second occurrence in the else block
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\?"\'\\n                        "found',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found'
)

# Fix the second occurrence in the else block
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\?"\'\\n            code_index=code_index,',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,'
)

# Write back
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'wb') as f:
    f.write(content)

print("Fixed!")