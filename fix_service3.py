# Simple string replacement approach
with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
    content = f.read()

# The exact old code block to replace (from folio_by_key to transaction_client_ref)
old_block = '''    folio_by_key: dict[tuple[str, str], int] = {}
    folios_by_number: dict[str, list[int]] = defaultdict(list)
    for index, folio in enumerate(folios):
        normalized_number = folio["normalized_folio_number"]
        folio_by_key[(normalized_number, folio["scheme_key"])] = index
        folios_by_number[normalized_number].append(index)

    transaction_rows: list[dict[str, Any]] = []
    for row in parsed["transactions"].records:
        assert isinstance(row, ParsedTransaction)
        normalized_number = normalize_folio(row.folio_number)
        scheme_key = key_for_name(row.scheme_name)
        folio_ref = folio_by_key.get((normalized_number, scheme_key))
        match_status = "matched"
        review_note: str | None = None
        issue_message: str | None = None

        if not row.folio_number:
            match_status = "missing_folio"
            issue_message = "Transaction has no folio number and was not matched to a Folios row."
        elif not row.scheme_name:
            match_status = "missing_scheme"
            issue_message = "Transaction has no scheme name and was not matched to a Folios row."
        elif folio_ref is None:
            candidates = folios_by_number.get(normalized_number, [])
            if candidates:
                match_status = "scheme_mismatch"
                issue_message = (
                    f"Transaction folio {row.folio_number} was found in Folios, but the "
                    f"scheme name '{row.scheme_name}' does not match the Folios scheme. "
                    "The transaction was not matched."
                )
            else:
                match_status = "folio_not_found"
                issue_message = (
                    f"Transaction folio {row.folio_number} �?" {row.scheme_name} was not "
                    "found in the Folios export. The transaction was not matched."
                )

        transaction_client_ref, _, transaction_client_note = _match_client('''

new_block = '''    folio_by_key: dict[tuple[str, str], int] = {}
    folios_by_number: dict[str, list[int]] = defaultdict(list)
    # Also build lookup by (client_id, scheme_key) for fallback matching
    folio_by_client_scheme: dict[tuple[int | None, str], int] = {}
    for index, folio in enumerate(folios):
        normalized_number = folio["normalized_folio_number"]
        folio_by_key[(normalized_number, folio["scheme_key"])] = index
        folios_by_number[normalized_number].append(index)
        client_ref = folio.get("client_ref")
        if client_ref is not None:
            folio_by_client_scheme[(client_ref, folio["scheme_key"])] = index

    transaction_rows: list[dict[str, Any]] = []
    for row in parsed["transactions"].records:
        assert isinstance(row, ParsedTransaction)
        normalized_number = normalize_folio(row.folio_number)
        scheme_key = key_for_name(row.scheme_name)
        folio_ref = folio_by_key.get((normalized_number, scheme_key))
        match_status = "matched"
        review_note: str | None = None
        issue_message: str | None = None

        if not row.folio_number:
            match_status = "missing_folio"
            issue_message = "Transaction has no folio number and was not matched to a Folios row."
        elif not row.scheme_name:
            match_status = "missing_scheme"
            issue_message = "Transaction has no scheme name and was not matched to a Folios row."
        elif folio_ref is None:
            candidates = folios_by_number.get(normalized_number, [])
            if candidates:
                match_status = "scheme_mismatch"
                issue_message = (
                    f"Transaction folio {row.folio_number} was found in Folios, but the "
                    f"scheme name '{row.scheme_name}' does not match the Folios scheme. "
                    "The transaction was not matched."
                )
            else:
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
                            f"Transaction folio {row.folio_number} �?" {row.scheme_name} was not "
                            "found in the Folios export. The transaction was not matched."
                        )
                else:
                    match_status = "folio_not_found"
                    issue_message = (
                        f"Transaction folio {row.folio_number} �?" {row.scheme_name} was not "
                        "found in the Folios export. The transaction was not matched."
                    )

if __name__ == '__main__':
    with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'r', encoding='utf-8') as f:
        content = f.read()

    if old_block in content:
        new_content = content.replace(old_block, new_block)
        with open('C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src/mfd_dashboard/ingest/service.py', 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("Replacement successful!")
    else:
        print("Old block not found!")
        # Debug: find the difference
        idx = content.find('folio_by_key: dict[tuple[str, str], int] = {}')
        if idx >= 0:
            print(f"Found at position {idx}")
            print(repr(content[idx:idx+2000]))
        else:
            print("Pattern not found at all")