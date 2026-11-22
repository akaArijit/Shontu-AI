# Direct fix - read the file, find the exact problematic lines, and rewrite them
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Print the problematic lines to see their exact content
for i in range(1488, 1500):
    if i < len(lines):
        print(f"Line {i+1}: {repr(lines[i])}")

# Fix line 1491 (index 1490) - current: 'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
# Need: f"Transaction folio {row.folio_number} \\\\\\?"'
# In Python string: '                            f"Transaction folio {row.folio_number} \\\\\\\\?"\'\\n'

# Fix line 1497 (index 1496)
# Current: f"Transaction folio {row.folio_number} \\\\?"\'\\n
# Should be: f"Transaction folio {row.folio_number} \\\\?"'

print("\n--- Fixing ---")

# Fix line 1491 (index 1490)
lines[1490] = '                            f"Transaction folio {row.folio_number} \\\\\\\\?"\'\\n'

# Fix line 1497 (index 1496)
lines[1496] = '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n'

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed!")