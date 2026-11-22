# Fix the syntax error in the fallback matching code
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and fix the problematic lines
for i, line in enumerate(lines):
    if 'f"Transaction folio {row.folio_number} ?" {row.scheme_name} was not "' in line:
        # Fix the escaped quote issue
        lines[i] = line.replace('?" {row.scheme_name}', '\\?" {row.scheme_name}')
        print(f"Fixed line {i+1}")

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed!")