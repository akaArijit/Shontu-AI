# Fix duplicate issue_message line
filepath = r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\ingest\service.py'

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Remove duplicate line at index 1470 (line 1471)
del lines[1470]

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed duplicate!")