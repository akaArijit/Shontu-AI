# Fix indentation
filepath = r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\ingest\service.py'

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix indentation at line 1475 (index 1474) - should be 16 spaces
lines[1474] = '                _add_issue(\n'

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed indentation!")