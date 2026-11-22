import re

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The problematic lines have f-strings with malformed backslash escaping
# Pattern: f"Transaction folio {row.folio_number} \\?" {row.scheme_name}"
# Should be: f"Transaction folio {row.folio_number} \\?"\' (properly escaped)

# Fix the two occurrences
content = content.replace(
    'f"Transaction folio {row.folio_number} \\\\?"\'\\n',
    'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
)

content = content.replace(
    'f"Transaction folio {row.folio_number} \\\\?"\'\\n',
    'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
)

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed!")