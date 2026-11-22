# Fix duplicate _add_issue line
filepath = r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\ingest\service.py'

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Remove duplicate line at index 1474 (line 1475)
del lines[1474]

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed duplicate!")