# Fix the syntax error by directly manipulating the file bytes
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb') as f:
    content = f.read()

# The correct f-string should be: f"Transaction folio {row.folio_number} \\?"\n
# In bytes: b'f"Transaction folio {row.folio_number} \\\\\\\\?"\\n'
# (4 backslashes in bytes = 2 backslashes in source = literal \? in string)

# Replace all variations of backslash-question mark patterns
# We need to normalize to exactly 4 backslashes before the question mark

import re

# Read as text to use regex
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    text_content = f.read()

# The issue: in f-strings, we have patterns like:
# f"Transaction folio {row.folio_number} \?"  -> invalid escape \?
# f"Transaction folio {row.folio_number} \\?" -> valid, produces literal \?
# f"Transaction folio {row.folio_number} \\\?" -> invalid escape \? (since \\ is escaped backslash, then \?)
# f"Transaction folio {row.folio_number} \\\\?" -> valid, produces literal \\?
# etc.

# In the source code, we need exactly: f"Transaction folio {row.folio_number} \\?" 
# which in source is written as: f"Transaction folio {row.folio_number} \\\\?"

# Let's find all occurrences and fix them
import re

# Pattern: f"Transaction folio {row.folio_number} followed by backslashes and ?"
# We want to replace with exactly 2 backslashes in the source (4 in escaped form)

def fix_fstring(match):
    # match.group(0) is the full match
    # We want to ensure there are exactly 2 backslashes before the ?
    return 'f"Transaction folio {row.folio_number} \\\\\\\\?"'

# Use regex to find and replace all variations
pattern = r'f"Transaction folio \{row\.folio_number\} \\\\*?"'
text_content = re.sub(pattern, r'f"Transaction folio {row.folio_number} \\\\\\\\?"', text_content)

# Write back
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.write(text_content)

print("Fixed with regex!")