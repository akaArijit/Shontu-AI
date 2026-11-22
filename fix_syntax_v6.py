# Fix the syntax error by rewriting the problematic lines with proper implicit concatenation
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix line 1491 (index 1490) - split into two lines for implicit concatenation
lines[1490] = '                            f"Transaction folio {row.folio_number} \\\\?"\n'
# Insert the continuation line after line 1491
lines.insert(1491, '                            "found in the Folios export. The transaction was not matched."\n')

# Fix line 1492 (now index 1492 after insertion) - split into two lines
lines[1492] = '                        f"Transaction folio {row.folio_number} \\\\?"\n'
lines.insert(1493, '                        "found in the Folios export. The transaction was not matched."\n')

# Line 1494 (now index 1495) - the old line 1493 was the continuation, now it's shifted
# Fix line 1494 (now index 1494)
lines[1494] = '                        f"Transaction folio {row.folio_number} \\\\?"\n'
lines.insert(1495, '            code_index=code_index,\n')

# Fix line 1495 (now index 1496 after insertion)
lines[1496] = '                        f"Transaction folio {row.folio_number} \\\\?"\n'
lines.insert(1497, '            code_index=code_index,\n')

# Fix line 1499 (now index 1500 after insertions)
lines[1500] = '                        f"Transaction folio {row.folio_number} \\\\?"\n'
lines.insert(1501, '\n')

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed with proper line structure!")