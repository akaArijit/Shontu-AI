# Direct fix - use a more reliable approach
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The issue is on lines 1491 and 1497 (1-indexed)
# The problematic pattern: f"Transaction folio {row.folio_number} \?" {row.scheme_name}"
# The issue is that the f-string has a backslash-question mark which confuses the parser
# Fix: Use a variable for the question mark or use a different string construction

# Let's do a precise replacement using the exact byte positions
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the exact problematic strings
import re

# Pattern 1: line 1491
pattern1 = r'f"Transaction folio \{row\.folio_number\} \\\\\\?" \{row\.scheme_name\}"'
replacement1 = r'f"Transaction folio {row.folio_number} \\\\\\?"\'"'

# Pattern 2: similar
pattern2 = r'f"Transaction folio \{row\.folio_number\} \\\\\\?" \\\\""'
replacement2 = r'f"Transaction folio {row.folio_number} \\\\\\?"\'"'

# Actually, let's just do a simple string replace on the exact problematic text
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The exact problematic text (as it appears in the file)
old1 = 'f"Transaction folio {row.folio_number} \\\\?" {row.scheme_name}"'
new1 = 'f"Transaction folio {row.folio_number} \\\\\\?"\'"'

old2 = 'f"Transaction folio {row.folio_number} \\\\?"\''
new2 = 'f"Transaction folio {row.folio_number} \\\\\\?"\'"'

content = content.replace(
    'f"Transaction folio {row.folio_number} \\\\?" {row.scheme_name}"',
    'f"Transaction folio {row.folio_number} \\\\\\?"\'"'
)

content = content.replace(
    'f"Transaction folio {row.folio_number} \\\\?"\'',
    'f"Transaction folio {row.folio_number} \\\\\\?"\'"'
)

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Done!")