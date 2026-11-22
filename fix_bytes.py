# Fix the syntax error by directly manipulating the file
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The issue is on line 1491 and 1497 where the f-string has:
# f"Transaction folio {row.folio_number} \\?" {row.scheme_name}"
# The problem is the \? inside the f-string - it needs proper escaping

# Let's do a precise byte-level replacement
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'rb') as f:
    content = f.read()

# Find the exact bytes that need to be replaced
# The problematic pattern: f"Transaction folio {row.folio_number} \\?" {row.scheme_name}"
# In bytes: b'f"Transaction folio {row.folio_number} \\\\?" {row.scheme_name}"'

# Replace with proper escaping
old1 = b'f"Transaction folio {row.folio_number} \\\\?" {row.scheme_name}"'
new1 = b'f"Transaction folio {row.folio_number} \\\\\\\\?"\'"'

old2 = b'f"Transaction folio {row.folio_number} \\\\?"\''
new2 = b'f"Transaction folio {row.folio_number} \\\\\\\\?"\'"'

content = content.replace(old1, new1)
content = content.replace(old2, new2)

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'wb') as f:
    f.write(content)

print("Fixed!")