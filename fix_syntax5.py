# Fix the syntax error properly - use a different approach for the ? character
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix line 1491 and 1497 - replace the problematic f-strings
# The issue is: f"Transaction folio {row.folio_number} ?" {row.scheme_name} was not "
# We need to escape the ? or use a different approach

# Read the file line by line
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix lines 1491 and 1497 (1-indexed, so indices 1490 and 1496 in 0-indexed)
# Line 1491: '                            f"Transaction folio {row.folio_number} ?" {row.scheme_name} was not "'
# Line 1497: same issue

lines = []
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix line 1491 (index 1490)
if len(lines) > 1490:
    line = lines[1490]
    if '?{row.scheme_name}' in line:
        # Replace the problematic line
        lines[1490] = line.replace('?" {row.scheme_name}', '\\?" {row.scheme_name}')
        print("Fixed line 1491")

# Fix line 1497 (now might be at different position due to earlier changes)
# Let's search for the pattern
for i, line in enumerate(lines):
    if 'f"Transaction folio {row.folio_number} ?" {row.scheme_name} was not "' in line:
        lines[i] = line.replace('?" {row.scheme_name}', '\\?" {row.scheme_name}')
        print(f"Fixed line {i+1}")

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed!")