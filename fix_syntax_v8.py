# Rewrite the entire problematic section properly (lines 1490-1508)
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# The section to replace: lines 1490-1508 (0-indexed: 1489-1507)
# This covers both issue_message blocks and the _match_client call

new_section = [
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
    '                _add_issue(\n',
    '                    issues,\n',
    '                    "transactions",\n',
    '                    row.source_row,\n',
    '                    "IWELL CODE / CLIENT NAME",\n',
    '                    review_note,\n',
    '                    "warning",\n',
    '                )\n',
    '            elif transaction_client_ref is None and (\n',
]

# Replace lines 1490-1516 (0-indexed 1489-1515)
# The end should be at the 'elif transaction_client_ref is None' line
lines[1489:1515] = new_section

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Rewrote section!")