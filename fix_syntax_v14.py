# Fix the structure: add missing if block, remove duplicate elif, fix indentation
filepath = r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\ingest\service.py'

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Remove duplicate elif at line 1509 (0-indexed 1508)
del lines[1508]

# Now fix the structure from line 1508 (now 0-indexed 1507) onwards
# Replace lines 1508-1543 (0-indexed 1507-1542) with correct structure

# Current state after deletion:
# 1508: '        elif transaction_client_ref is None and (\n'
# 1509: '                row.iwell_code or row.iwell_code_2 or row.app_code or row.client_name\n'
# 1510: '            ):\n'
# ... review_note block ...
# 1523: '                )\n'
# 1524: '\n'
# 1525: '        if issue_message:\n'
# ...
# 1534: '\n'
# 1535: '        transaction_client_ref, _, transaction_client_note = _match_client(\n'
# ...
# 1542: '        )\n'
# 1543: '\n'
# 1544: '        client_ref = (\n'

# We need to replace from the first elif (line 1508) to before client_ref (line 1544)
# with the correct structure

new_section = [
    '        if folio_ref is not None:\n',
    '            folio_client_ref = folios[folio_ref]["client_ref"]\n',
    '            if (\n',
    '                transaction_client_ref is not None\n',
    '                and folio_client_ref is not None\n',
    '                and transaction_client_ref != folio_client_ref\n',
    '            ):\n',
    '                review_note = (\n',
    '                    f"Transaction client ({transaction_client_ref}) differs from "\n',
    '                    f"Folio client ({folio_client_ref})."\n',
    '                )\n',
    '                _add_issue(\n',
    '                    issues,\n',
    '                    "transactions",\n',
    '                    row.source_row,\n',
    '                    "IWELL CODE / CLIENT NAME",\n',
    '                    review_note,\n',
    '                    "info",\n',
    '                )\n',
    '        elif transaction_client_ref is None and (\n',
    '            row.iwell_code or row.iwell_code_2 or row.app_code or row.client_name\n',
    '        ):\n',
    '            review_note = (\n',
    '                "Transaction client could not be matched to Client Details; the "\n',
    '                "folio match was used."\n',
    '            )\n',
    '            _add_issue(\n',
    '                issues,\n',
    '                "transactions",\n',
    '                row.source_row,\n',
    '                "IWELL CODE / CLIENT NAME",\n',
    '                f"{review_note} {transaction_client_note or \'\'}".strip(),\n',
    '                "info",\n',
    '            )\n',
    '\n',
    '        if issue_message:\n',
    '            _add_issue(\n',
    '                issues,\n',
    '                "transactions",\n',
    '                row.source_row,\n',
    '                "FOLIO NO / SCHEME NAME",\n',
    '                issue_message,\n',
    '                "warning",\n',
    '            )\n',
    '\n',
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

# Replace lines 1508-1543 (0-indexed 1507-1542) - from first elif to before client_ref
# But we need to be careful - the _match_client call at 1535 is a duplicate of the one we're adding
# Let's find the right range

# Find the start (first elif after _add_issue)
start_idx = None
for i, line in enumerate(lines):
    if i > 1500 and 'elif transaction_client_ref is None and' in line:
        start_idx = i
        break

# Find the end (client_ref =)
end_idx = None
for i, line in enumerate(lines):
    if i > start_idx and 'client_ref = (' in line:
        end_idx = i
        break

print(f"Replacing lines {start_idx+1} to {end_idx}")

if start_idx is not None and end_idx is not None:
    lines[start_idx:end_idx] = new_section
    print("Replaced section!")
else:
    print("Could not find boundaries!")

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed structure!")