# Fix the syntax error by directly manipulating the file bytes
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb') as f:
    content = f.read()

# The correct f-string should be: f"Transaction folio {row.folio_number} \\?"\n
# In bytes: b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n'
# Current problematic patterns have varying backslash counts

# Fix all occurrences: replace any \\? pattern with \\\\? (4 backslashes in bytes)
# Pattern 1: \\\\\\? -> \\\\\\\\?
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n',
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n'
)

# Pattern 2: \\\\\\\\\\? -> \\\\\\\\?
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\\\\\?"\\n',
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n'
)

# Pattern 3: \\\\\\? -> \\\\\\\\?
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\?"\\n',
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n'
)

# Also fix the ones with "found in the Folios"
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n                        "found',
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n                        "found'
)

content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\\\\\?"\\n                        "found',
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n                        "found'
)

content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\?"\\n                        "found',
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n                        "found'
)

# Fix the ones with code_index=code_index
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n            code_index=code_index,',
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n            code_index=code_index,'
)

content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\\\\\?"\\n            code_index=code_index,',
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n            code_index=code_index,'
)

content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\?"\\n            code_index=code_index,',
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n            code_index=code_index,'
)

# Fix the one with \r\n
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\?"\\n\r\n                        "found',
    b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n\r\n                        "found'
)

# Write back
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'wb') as f:
    f.write(content)

print("Fixed!")