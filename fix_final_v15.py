# Complete fix using direct byte manipulation
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb') as f:
    content = f.read()

# The issue is with f-strings containing backslash-question mark
# The correct format in source code should be:
# 'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
# Which represents: f"Transaction folio {row.folio_number} \\?"\'\\n

# Current problematic patterns in the file:
# 1. b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        f"Transaction folio {row.folio_number} \\\\?"\'\\n'
# 2. b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
# 3. b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,'

# Replace all problematic patterns at byte level
content = open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb').read()

# Pattern 1: Two f-strings concatenated incorrectly
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        f"Transaction folio {row.folio_number} \\\\?"\'\\n',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                            "found in the Folios export. The transaction was not matched."'
)

# Pattern 2: f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found'
)

# Pattern 3: f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,'
)

# Pattern 4: f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found'
)

# Write back
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'wb') as f:
    f.write(content)

print("Fixed!")