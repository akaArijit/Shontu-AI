# Complete fix - rewrite the entire problematic section
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# The problematic section is lines 1490-1498 (1-indexed)
# We need to completely rewrite these lines correctly

# The correct format for the f-string should be:
# f"Transaction folio {row.folio_number} \\\\?"\'
# In Python source, this is written as:
# 'f"Transaction folio {row.folio_number} \\\\?"\'\\n'
# But wait, that's not right either. Let me think...
# The f-string should produce: Transaction folio 123 \?
# So the f-string should be: f"Transaction folio {row.folio_number} \\\\?"\'
# In Python source, this is: 'f"Transaction folio {row.folio_number} \\\\\\?"\'\\n'

# Let me write the correct lines
new_lines = [
    '                            f"Transaction folio {row.folio_number} \\\\\\?"\'\\n',
    '                        issue_message = (',
    '                            f"Transaction folio {row.folio_number} \\\\?"\'\\n',
    '                            "found in the Folios export. The transaction was not matched."\n',
    '                        )',
    '                else:',
    '                    match_status = "folio_not_found"',
    '                    issue_message = (',
    '                        f"Transaction folio {row.folio_number} \\\\\\?"\'\\n',
    '                        "found in the Folios export. The transaction was not matched."\n',
    '                    )',
]

# Replace lines 1490-1498 (0-indexed 1490-1498)
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Replace lines 1490-1498 (indices 1490-1498)
new_lines = lines[:1490] + [line + '\n' for line in new_lines] + lines[1500:]

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Fixed!")