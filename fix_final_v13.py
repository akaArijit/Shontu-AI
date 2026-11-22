# Use byte-level manipulation to fix the exact bytes
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb') as f:
    content = f.read()

# The problematic lines have f-strings with backslash-question mark
# The correct f-string should be: f"Transaction folio {row.folio_number} \\?"\'
# In Python source, this needs to be written with proper escaping

# Find the exact byte positions
content = open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb').read()

# The problematic patterns:
# 1. b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        f"Transaction folio {row.folio_number} \\\\\\?"\'\\n'
# 2. b'f"Transaction folio {row.folio_number} \\\\\\?"\'\\n'
# 3. b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'

# Fix all occurrences
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        f"Transaction folio {row.folio_number} \\\\\\?"\'\\n',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                            "found in the Folios export. The transaction was not matched."'
)

content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\?"\'\\n',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
)

content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
)

# Also fix the second occurrence in the else block
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,'
)

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'wb') as f:
    f.write(content)

print("Fixed!")