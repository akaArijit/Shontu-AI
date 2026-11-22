# Fix the syntax error in the service.py file
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb') as f:
    content = f.read()

# The correct byte sequence for the f-string should be:
# b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
# Which represents: f"Transaction folio {row.folio_number} \\?"\'\\n

# Current problematic patterns (in bytes):
# 1. b'f"Transaction folio {row.folio_number} \\\\\\?"\'\\n' - 4 backslashes
# 2. b'f"Transaction folio {row.folio_number} \\\\?"\'\\n' - 2 backslashes but missing proper closing

# Fix 1: Replace 4 backslashes with 2 backslashes
content = open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb').read()

content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\?"\'\\n',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
)

# Fix 2: f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found'
)

# Fix 3: f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,'
)

# Write back
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'wb') as f:
    f.write(content)

print("Fixed!")