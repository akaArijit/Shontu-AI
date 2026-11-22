# Fix the structure: remove duplicate _match_client, fix elif indentation
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Remove the duplicate _match_client call at lines 1508-1515 (0-indexed 1507-1514)
del lines[1507:1515]

# Now the elif should be at line 1507 (0-indexed) - fix its indentation
# The elif should be at the same level as the outer if/else (8 spaces)
# Current line 1507 (after deletion): '            elif transaction_client_ref is None and (\n'
lines[1507] = '        elif transaction_client_ref is None and (\n'

# Now we need to add the second _match_client call before 'if folio_ref is not None:'
# Find the line with 'if folio_ref is not None:' or 'client_ref = ('
insert_idx = None
for i, line in enumerate(lines):
    if 'client_ref = (' in line and 'folio_ref' in line:
        insert_idx = i
        break

if insert_idx is not None:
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
    lines[insert_idx:insert_idx] = match_client_call
    print(f"Inserted _match_client at line {insert_idx+1}")
else:
    print("Could not find insertion point!")

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed structure!")