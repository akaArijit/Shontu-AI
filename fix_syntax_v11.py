# Fix the structure: add _match_client call before client_ref assignment
filepath = r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\ingest\service.py'

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the line with 'client_ref = ('
insert_idx = None
for i, line in enumerate(lines):
    if 'client_ref = (' in line and 'folio_ref' in line:
        insert_idx = i
        break

print(f"Found client_ref at line {insert_idx+1}")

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

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed structure!")