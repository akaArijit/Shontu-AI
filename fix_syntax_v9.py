# Fix duplicate line and restore _match_client call
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Remove duplicate line 1509 (0-indexed 1508)
del lines[1508]

# Now we need to add back the _match_client call before the elif
# The elif is now at line 1508 (0-indexed 1507)
# Insert before it
match_client_call = [
    '        transaction_client_ref, _, transaction_client_note = _match_client(\n',
    '            iwell_code=row.iwell_code,\n',
    '            iwell_code_2=row.iwell_code_2,\n',
    '            app_code=row.app_code,\n',
    '            client_name=row.client_name,\n',
    '            code_index=code_index,\n',
    '            name_index=name_index,\n',
    '        )\n',
    '\n',
]

# Insert before the elif (now at index 1507)
lines[1507:1507] = match_client_call

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed duplicate and added _match_client call!")