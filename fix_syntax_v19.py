# Directly rewrite the fallback lines
filepath = r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\ingest\service.py'

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Replace lines 1473-1507 (0-indexed 1472-1506) with simple fallback
# Current lines 1473-1507 (1-indexed):
# 1473: '                # Fallback: try matching by client_id + scheme_key\n'
# 1474-1507: the fallback logic

new_lines = [
    '                match_status = "folio_not_found"\n',
    '                issue_message = (\n',
    '                    f"Transaction folio {row.folio_number} \\\\?"\n',
    '                    "found in the Folios export. The transaction was not matched."\n',
    '                )\n',
    '                _add_issue(\n',
    '                    issues,\n',
    '                    "transactions",\n',
    '                    row.source_row,\n',
    '                    "IWELL CODE / CLIENT NAME",\n',
    '                    review_note,\n',
    '                    "warning",\n',
    '                )\n',
]

# Replace lines 1473-1507 (0-indexed 1472-1506)
lines[1472:1507] = new_lines

# Also fix the folio_by_client_scheme dictionary
# Find and replace the dictionary construction
for i, line in enumerate(lines):
    if '# Also build lookup by (client_id, scheme_key) for fallback matching' in line:
        # Remove this line and the next line
        del lines[i:i+2]
        break

for i, line in enumerate(lines):
    if 'folio_by_client_scheme[(client_ref, folio["scheme_key"])] = index' in line:
        # Remove this line and the if statement before it
        del lines[i-1:i+1]
        break

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Directly rewrote fallback logic!")