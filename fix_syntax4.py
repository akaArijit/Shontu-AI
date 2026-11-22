# Fix the syntax error in service.py - replace \ufffd? with ?
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Count occurrences
count = content.count('\ufffd')
print(f"Found {count} replacement characters")

# Replace all occurrences
fixed = content.replace('\ufffd?', '?')

# Write back
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.write(fixed)

print("Fixed!")
print(f"Replaced {count} occurrences")