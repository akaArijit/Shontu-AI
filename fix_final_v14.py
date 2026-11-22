# Final fix using exact byte replacement
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb') as f:
    content = f.read()

# The correct f-string in bytes should be:
# b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
# Which represents: f"Transaction folio {row.folio_number} \\?"\'\\n

# Current problematic patterns:
# 1. b'f"Transaction folio {row.folio_number} \\\\?"\'\\n' - has 4 backslashes, ends with \'
# 2. b'f"Transaction folio {row.folio_number} \\?"\' - incomplete

# Fix all occurrences
content = open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb').read()

# Fix pattern 1: 4 backslashes + \' -> 2 backslashes + \'
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\\\?"\'\\n',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
)

# Fix pattern 2: double backslash but wrong ending
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'',
    b'f"Transaction folio {row.folio_number} \\\\?"\''
)

# Also fix the second occurrence in the else block
content = content.replace(
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,',
    b'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,'
)

# Write back
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'wb') as f:
    f.write(content)

print("Fixed!")