# Rewrite the entire problematic section properly
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the start and end of the problematic section
# The section starts at line 1490 (issue_message = () and ends before the next section

# Let's find the exact boundaries
start_idx = None
end_idx = None
for i, line in enumerate(lines):
    if 'issue_message = (' in line and start_idx is None and i > 1480:
        start_idx = i
    if 'transaction_client_ref, _, transaction_client_note = _match_client(' in line:
        end_idx = i
        break

print(f"Section from line {start_idx+1} to {end_idx+1}")

# Create the correct replacement lines
new_lines = [
    '                        issue_message = (\n',
    '                            f"Transaction folio {row.folio_number} \\\\?"\n',
    '                            "found in the Folios export. The transaction was not matched."\n',
    '                        )\n',
    '                else:\n',
    '                    match_status = "folio_not_found"\n',
    '                    issue_message = (\n',
    '                        f"Transaction folio {row.folio_number} \\\\?"\n',
    '                        "found in the Folios export. The transaction was not matched."\n',
    '                    )\n',
    '        transaction_client_ref, _, transaction_client_note = _match_client(\n',
]

# Replace the section
lines[start_idx:end_idx] = new_lines

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Rewrote section!")