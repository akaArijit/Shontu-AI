# Fix the variable assignment order: _match_client must happen before if folio_ref check
filepath = r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\ingest\service.py'

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the line with 'if folio_ref is not None:'
if_idx = None
for i, line in enumerate(lines):
    if 'if folio_ref is not None:' in line and i > 1500:
        if_idx = i
        break

# Find the _match_client call after it
match_idx = None
for i, line in enumerate(lines):
    if i > if_idx and 'transaction_client_ref, _, transaction_client_note = _match_client(' in line:
        match_idx = i
        break

print(f"if folio_ref at line {if_idx+1}, _match_client at line {match_idx+1}")

# The _match_client call (9 lines) should be moved to right before the if block
if match_idx is not None and if_idx is not None:
    # Extract the _match_client block (9 lines)
    match_block = lines[match_idx:match_idx+9]
    # Remove from current position
    del lines[match_idx:match_idx+9]
    # Insert before if block
    lines[if_idx:if_idx] = ['\n'] + match_block
    print("Moved _match_client before if block!")
else:
    print("Could not find both!")

with open(filepath, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed order!")