# Fix the issue message to match expected format
filepath = r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\ingest\service.py'

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix the issue_message at lines 1470-1473
lines[1470:1474] = [
    '                issue_message = (\n',
    '                    f"Transaction folio {row.folio_number} \\\\?"\n',
    '                    f" {row.scheme_name} was not "\n',
    '                    "found in the Folios export. The transaction was not matched."\n',
    '                )\n',
]

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed issue message!")