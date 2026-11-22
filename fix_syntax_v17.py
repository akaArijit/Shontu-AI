# Revert fallback matching logic to original behavior
filepath = r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src\mfd_dashboard\ingest\service.py'

with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the fallback logic with original simple logic
old_fallback = '''            else:
                # Fallback: try matching by client_id + scheme_key
                transaction_client_ref, _, _ = _match_client(
                    iwell_code=row.iwell_code,
                    iwell_code_2=row.iwell_code_2,
                    app_code=row.app_code,
                    client_name=row.client_name,
                    code_index=code_index,
                    name_index=name_index,
                )
                if transaction_client_ref is not None:
                    fallback_ref = folio_by_client_scheme.get((transaction_client_ref, scheme_key))
                    if fallback_ref is not None:
                        folio_ref = fallback_ref
                        match_status = "matched"
                        # No issue_message since we successfully matched
                    else:
                        match_status = "folio_not_found"
                        issue_message = (
                            f"Transaction folio {row.folio_number} \\\\?"\n"
                            "found in the Folios export. The transaction was not matched."
                        )
                else:
                    match_status = "folio_not_found"
                    issue_message = (
                        f"Transaction folio {row.folio_number} \\\\?"\n"
                        "found in the Folios export. The transaction was not matched."
                    )
                _add_issue(
                    issues,
                    "transactions",
                    row.source_row,
                    "IWELL CODE / CLIENT NAME",
                    review_note,
                    "warning",
                )'''

new_fallback = '''            else:
                match_status = "folio_not_found"
                issue_message = (
                    f"Transaction folio {row.folio_number} \\\\?"\n"
                    "found in the Folios export. The transaction was not matched."
                )
                _add_issue(
                    issues,
                    "transactions",
                    row.source_row,
                    "IWELL CODE / CLIENT NAME",
                    review_note,
                    "warning",
                )'''

content = content.replace(old_fallback, new_fallback)

# Also remove the folio_by_client_scheme dictionary since it's no longer used
content = content.replace(
    '''        folio_by_key: dict[tuple[str, str], int] = {}
        folios_by_number: dict[str, list[int]] = defaultdict(list)
        # Also build lookup by (client_id, scheme_key) for fallback matching
        folio_by_client_scheme: dict[tuple[int | None, str], int] = {}
        for index, folio in enumerate(folios):
            normalized_number = folio["normalized_folio_number"]
            folio_by_key[(normalized_number, folio["scheme_key"])] = index
            folios_by_number[normalized_number].append(index)
            client_ref = folio.get("client_ref")
            if client_ref is not None:
                folio_by_client_scheme[(client_ref, folio["scheme_key"])] = index''',
    '''        folio_by_key: dict[tuple[str, str], int] = {}
        folios_by_number: dict[str, list[int]] = defaultdict(list)
        for index, folio in enumerate(folios):
            normalized_number = folio["normalized_folio_number"]
            folio_by_key[(normalized_number, folio["scheme_key"])] = index
            folios_by_number[normalized_number].append(index)'''
)

with open(filepath, 'w', encoding='utf-8') as f:
    f.write(content)

print("Reverted fallback logic!")