# Fix the _add_issue call - missing issues parameter
filepath = r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\ingest\service.py'

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix the _add_issue call at line 1475 (index 1474)
# Current:
#                 _add_issue(
#                     "transactions",
#                     row.source_row,
#                     "IWELL CODE / CLIENT NAME",
#                     issue_message,
#                     "warning",
#                 )
# Should be:
#                 _add_issue(
#                     issues,
#                     "transactions",
#                     row.source_row,
#                     "IWELL CODE / CLIENT NAME",
#                     issue_message,
#                     "warning",
#                 )

lines[1475] = '                _add_issue(\n'
# Insert 'issues,' after line 1475
lines.insert(1476, '                    issues,\n')

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed _add_issue call!")