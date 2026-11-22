# Direct fix - rewrite the problematic lines completely
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix line 1491 (index 1490)
lines[1490] = '                            f"Transaction folio {row.folio_number} \\\\\\?"\'\n'

# Fix line 1497 (index 1496)
lines[1496] = '                        f"Transaction folio {row.folio_number} \\\\\\?"\'\n'

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed!")