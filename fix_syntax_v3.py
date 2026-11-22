# Fix the syntax error by directly manipulating the file as text
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The problematic lines have f-strings with malformed backslash escaping
# We need to find and fix each occurrence

# Print lines around the issue to see exact content
lines = content.split('\n')
for i, line in enumerate(lines):
    if 'Transaction folio {row.folio_number}' in line and 'was not' in line:
        print(f"Line {i+1}: {repr(line)}")

# Now do targeted replacements
# The correct source code should be: f"Transaction folio {row.folio_number} \\?" (2 backslashes in source)

# Pattern 1: 3 backslashes in source (6 in repr) -> 2 backslashes
content = content.replace(
    'f"Transaction folio {row.folio_number} \\\\\\?"',
    'f"Transaction folio {row.folio_number} \\\\?"'
)

# Pattern 2: 5 backslashes in source (10 in repr) -> 2 backslashes
content = content.replace(
    'f"Transaction folio {row.folio_number} \\\\\\\\\\?"',
    'f"Transaction folio {row.folio_number} \\\\?"'
)

# Write back
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed!")