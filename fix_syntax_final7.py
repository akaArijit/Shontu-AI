# Fix the syntax error by directly manipulating the file bytes
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb') as f:
    content = f.read()

# The issue: f-strings contain \? (two bytes: backslash, question mark)
# This is an invalid escape sequence in Python 3.12+
# Fix: change \? to \\? (four bytes: backslash, backslash, backslash, question mark)
# In bytes: replace b'\\?' with b'\\\\?'

# Fix all occurrences
content = open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb').read()

# Fix 1: \?'\n -> \\?
content = content.replace(
    b'\\?"\'\\n',
    b'\\\\?"\'\\n'
)

# Fix 2: f"Transaction folio {row.folio_number} \?"\'\\n                        "found
content = content.replace(
    b'\\?"\'\\n                        "found',
    b'\\\\?"\'\\n                        "found'
)

# Fix 3: f"Transaction folio {row.folio_number} \\?"\'\\n            code_index=code_index,
content = content.replace(
    b'\\?"\'\\n            code_index=code_index,',
    b'\\\\?"\'\\n            code_index=code_index,'
)

# Fix 4: f"Transaction folio {row.folio_number} \\?"\'\\n                        "found
content = content.replace(
    b'\\?"\'\\n                        "found',
    b'\\\\?"\'\\n                        "found'
)

# Fix 5: f"Transaction folio {row.folio_number} \\?"\'\\n            code_index=code_index,
content = content.replace(
    b'\\?"\'\\n            code_index=code_index,',
    b'\\\\?"\'\\n            code_index=code_index,'
)

# Write back
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'wb') as f:
    f.write(content)

print("Fixed!")