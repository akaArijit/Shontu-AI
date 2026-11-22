# Complete fix - rewrite the entire problematic section
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# The problematic lines are 1491-1498 (1-indexed)
# In Python, the f-string should be: f"Transaction folio {row.folio_number} \\?"\'\\n
# Which in source code is: 'f"Transaction folio {row.folio_number} \\\\?"\'\\n'

# Replace lines 1491-1498 (1-indexed) = indices 1490-1497
# Current problematic lines (1491-1498):
# 1491: f"Transaction folio {row.folio_number} \\\\\\?"\'\\n                        f"Transaction folio {row.folio_number} \\\\\\?"\'\\n
# 1492: f"Transaction folio {row.folio_number} \\\\\\?"\'\\n
# 1493: "found in the Folios export. The transaction was not matched."\\n
# 1494: issue_message = (
# 1495: f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,
# 1496: app_code=row.app_code,
# 1497: name_index=name_index,
# 1496: )
# 1497: )

# Correct version:
# Line 1491: '                            f"Transaction folio {row.folio_number} \\\\?"\'\\n'
# 1492: '                            "found in the Folios export. The transaction was not matched."\\n'
# 1493: '                        )\\n'
# 1496: '                    issue_message = (\\n'
# 1497: '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n            code_index=code_index,\\n'
# 1496: '                        app_code=row.app_code,\\n'
# 1497: '            name_index=name_index,\\n'
# 1497: '        )\\n'

lines = []
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix the problematic lines (indices 1490-1498 in 0-indexed = lines 1491-1499)
new_segment = [
    '                            f"Transaction folio {row.folio_number} \\\\?"\'\\n',          # line 1491
    '                            "found in the Folios export. The transaction was not matched."\\n',  # line 1492
    '                        )\\n',                                                                 # line 1493
    '                else:\\n',                                                                    # line 1494
    '                    match_status = "folio_not_found"\\n',                                    # line 1495
    '                    issue_message = (\\n',                                                   # line 1495
    '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n',                # line 1496
    '                            "found in the Folios export. The transaction was not matched."\\n', # line 1496
    '                    )\\n',                                                                    # line 1497
    '        )\\n',                                                                                # line 1497
    '        if folio_ref is not None:\\n',                                                        # line 1497
]

# Replace lines 1491-1498 (0-indexed 1490-1498)
lines[1490:1499] = [line + '\\n' for line in [
    '                            f"Transaction folio {row.folio_number} \\\\?"\'\\n',
    '                            "found in the Folios export. The transaction was not matched."\\n',
    '                        )\\n',
    '                else:\\n',
    '                    match_status = "folio_not_found"\\n',
    '                    issue_message = (\\n',
    '                        f"Transaction folio {row.folio_number} \\\\?"\'\\n',
    '                            "found in the Folios export. The transaction was not matched."\\n',
    '                    )\\n',
    '        )\\n',
    '        if folio_ref is not None:\\n',
]]

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Fixed!")