# Complete fix - rewrite the problematic section entirely
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The problematic section is around lines 1490-1498
# We need to replace the entire problematic block

old_block = '''                            f"Transaction folio {row.folio_number} \\\\?"\'\\n                            "found in the Folios export. The transaction was not matched."
                        )
                else:
                    match_status = "folio_not_found"
                    issue_message = (
                        f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios export. The transaction was not matched."
                    )        transaction_client_ref, _, transaction_client_note = _match_client('''

new_block = '''                            f"Transaction folio {row.folio_number} \\\\\\?"\'\\n                            "found in the Folios export. The transaction was not matched."
                        )
                else:
                    match_status = "folio_not_found"
                    issue_message = (
                        f"Transaction folio {row.folio_number} \\\\?"\'\\n                        "found in the Folios export. The transaction was not matched."
                    )        transaction_client_ref, _, transaction_client_note = _match_client('''

content = content.replace(old_block, new_block)

with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed!")