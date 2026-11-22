# Fix remaining occurrences
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix lines 1494, 1495, 1499
content = content.replace(
    'f"Transaction folio {row.folio_number} \\\\\\?"\'\\n            code_index=code_index,',
    'f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,'
)

content = content.replace(
    'f"Transaction folio {row.folio_number} \\\\?"\'\\n',
    'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
)

# Write back
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed remaining!")