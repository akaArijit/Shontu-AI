# Fix the _add_issue call to use the correct message
filepath = r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\ingest\service.py'

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix the _add_issue call at lines 1474-1481
# Current:
#                 _add_issue(
#                     issues,
#                     "transactions",
#                     row.source_row,
#                     "IWELL CODE / CLIENT NAME",
#                     review_note,
#                     "warning",
#                 )
# Should use the issue_message instead of review_note

lines[1474:1482] = [
    '                _add_issue(\n',
    '                    issues,\n',
    '                    "transactions",\n',
    '                    row.source_row,\n',
    '                    "IWELL CODE / CLIENT NAME",\n',
    '                    issue_message,\n',
    '                    "warning",\n',
    '                )\n',
]

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed _add_issue call!")