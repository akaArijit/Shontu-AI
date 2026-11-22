# Fix by directly writing the correct lines
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Print the problematic lines to verify
for i, line in enumerate(lines[1488:1500], start=1490):
    print(f"{i+1}: {repr(lines[i])}")

print("---")

# Now fix them
# Line 1491 (index 1490): needs to be fixed
# Line 1497 (index 1496) - similar issue

# Read the file as a single string and do a more aggressive replacement
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The problematic pattern is: f"Transaction folio {row.folio_number} \\?" {row.scheme_name}"
# This needs to become a valid string. The issue is the backslash-question mark in the f-string.
# Solution: Use a raw string or escape properly.

# Let's do a more aggressive replacement
import re

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix both occurrences
# Pattern: f"Transaction folio {row.folio_number} \\?" {row.scheme_name}"
# Replace with properly escaped version

import re

# Pattern 1: line 1491
content = re.sub(
    r'f"Transaction folio \{row\.folio_number\} \\\\\\?" \{row\.scheme_name\}"',
    r'f"Transaction folio {row.folio_number} \\\\\\?"\'"',
    content
)

# Pattern 2 (second occurrence)
content = content.replace(
    'f"Transaction folio {row.folio_number} \\\\?"\'',
    'f"Transaction folio {row.folio_number} \\\\\\?"\''
)

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed!")