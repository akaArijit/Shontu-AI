# Fix the syntax error by directly manipulating the file bytes
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb') as f:
    content = f.read()

# The correct f-string should be: f"Transaction folio {row.folio_number} \\?"\'\\n
# In bytes: b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
# Current problematic: b'f"Transaction folio {row.folio_number} \\?"\'\\n' (only 1 backslash)

# Fix all occurrences
content = open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb').read()

# Fix 1: f"Transaction folio {row.folio_number} \\?"\'\\n -> f"Transaction folio {row.folio_number} \\?"\'\\n
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\?"\'\\n',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
)

# Fix 2: f"Transaction folio {row.folio_number} \\?"\'\\n                        "found
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\?"\'\\n                        "found',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found'
)

# Fix 3: f"Transaction folio {row.folio_number} \\?"\'\\n            code_index=code_index,
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\?"\'\\n            code_index=code_index,',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,'
)

# Fix 4: f"Transaction folio {row.folio_number} \\?"\'\\n                        "found
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\?"\'\\n                        "found',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found'
)

# Fix 5: f"Transaction folio {row.folio_number} \\?"\'\\n            code_index=code_index,
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\?"\'\\n            code_index=code_index,',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,'
)

# Write back
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'wb') as f:
    f.write(content)

print("Fixed!")