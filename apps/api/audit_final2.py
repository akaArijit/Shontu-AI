from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import (
    Folio, Scheme, SchemeBenchmark, Transaction, PortfolioValuation, UploadBatch
)
from sqlalchemy import select, func, and_
from sqlalchemy.orm import joinedload
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.benchmark_data import load_benchmark_levels
from datetime import date, timedelta

def _calculate_benchmark_cagr(levels, from_date, to_date):
    if not levels:
        return None, "No TRI data available"
    sorted_dates = sorted(levels.keys())
    earliest_date = sorted_dates[0]
    latest_date = sorted_dates[-1]
    effective_from_date = from_date
    if from_date < earliest_date:
        effective_from_date = earliest_date
    effective_to_date = to_date
    if to_date > latest_date:
        effective_to_date = latest_date
    from_level = None
    for d, v in sorted(levels.items()):
        if d <= effective_from_date:
            from_level = float(v)
        else:
            break
    to_level = None
    for d, v in sorted(levels.items()):
        if d <= effective_to_date:
            to_level = float(v)
        else:
            break
    if from_level is None or to_level is None or from_level == 0:
        return None, "Invalid TRI level"
    days = (effective_to_date - effective_from_date).days
    if days <= 0:
        return None, "Invalid date range"
    years = days / 365.25
    try:
        cagr = ((to_level / from_level) ** (1.0 / years) - 1) * 100
        return round(cagr, 2), None
    except (OverflowError, ZeroDivisionError):
        return None, "CAGR calculation error"

def classify_folio(folio, valuation_by_client, levels, valuation_date):
    """Mutually exclusive classification per approved rules - using PortfolioValuation.avg_holding_days"""
    scheme = folio.scheme
    client = folio.client
    mapping = scheme.benchmark if scheme else None
    benchmark_name = mapping.benchmark_name if mapping else None
    normalized_benchmark = normalize_header(benchmark_name) if benchmark_name else None
    mapping_status = mapping.status if mapping else None
    valuation = valuation_by_client.get(folio.client_id) if folio.client_id else None
    
    # Get holding period from PortfolioValuation (client-level, correct)
    holding_days = valuation.avg_holding_days if valuation and valuation.avg_holding_days else None
    
    # Check if folio has any buy/sip transactions (for INSUFFICIENT_HISTORY)
    buy_transactions = [t for t in folio.transactions if t.transaction_type in ('buy', 'switch_in', 'purchase', 'sip')]
    
    # 1. UNMAPPED
    if not mapping or not benchmark_name or benchmark_name == 'Other / Unmapped' or mapping_status == 'needs_mapping':
        return 'UNMAPPED'
    
    # 2. NO VALUATION
    if not folio.client_id or not valuation:
        return 'NO_VALUATION'
    
    # 3. INSUFFICIENT HISTORY
    # - No usable transaction history
    # - OR holding period cannot be determined (no avg_holding_days)
    if not buy_transactions:
        return 'INSUFFICIENT_HISTORY'
    if holding_days is None:
        return 'INSUFFICIENT_HISTORY'
    
    # Holding period is usable (from PortfolioValuation)
    
    # 4. DATA NOT AVAILABLE
    # - Valuation exists, holding period usable
    # - But benchmark has no TRI levels
    if normalized_benchmark not in levels:
        return 'DATA_NOT_AVAILABLE'
    
    bm_levels = levels[normalized_benchmark]
    dates = sorted(bm_levels.keys())
    from_date = valuation_date - timedelta(days=holding_days)
    if dates[0] > from_date or dates[-1] < valuation_date:
        return 'DATA_NOT_AVAILABLE'
    
    # 5. AHEAD / BEHIND / IN LINE
    client_return = float(valuation.cagr) if valuation.cagr else None
    if client_return is not None:
        cagr, _ = _calculate_benchmark_cagr(levels[normalized_benchmark], from_date, valuation_date)
        if cagr is not None:
            diff = client_return - cagr
            if diff > 0.5:
                return 'AHEAD'
            elif diff < -0.5:
                return 'BEHIND'
            else:
                return 'IN_LINE'
    
    return 'DATA_NOT_AVAILABLE'  # fallback


def main():
    db = SessionLocal()
    levels = load_benchmark_levels(db)
    batch = db.scalars(select(UploadBatch).order_by(UploadBatch.confirmed_at.desc()).limit(1)).first()
    valuation_date = batch.report_date if batch else date.today()
    print(f"Valuation date: {valuation_date}")

    valuations = db.scalars(select(PortfolioValuation).where(PortfolioValuation.client_id.is_not(None))).all()
    valuation_by_client = {v.client_id: v for v in valuations if v.client_id is not None}
    
    folios = db.scalars(select(Folio).options(
        joinedload(Folio.scheme).joinedload(Scheme.benchmark),
        joinedload(Folio.client),
        joinedload(Folio.transactions)
    )).unique().all()
    
    total = len(folios)
    print(f"Total folios: {total}")
    
    counts = {}
    for folio in folios:
        cat = classify_folio(folio, valuation_by_client, levels, valuation_date)
        counts[cat] = counts.get(cat, 0) + 1
    
    print(f"\n=== MUTUALLY EXCLUSIVE CLASSIFICATION (5 PRIMARY STATUSES) ===")
    for cat in ['UNMAPPED', 'NO_VALUATION', 'INSUFFICIENT_HISTORY', 'DATA_NOT_AVAILABLE', 'AHEAD', 'BEHIND', 'IN_LINE']:
        if cat in counts:
            pct = counts[cat] * 100 / total
            print(f"  {cat}: {counts[cat]} ({pct:.1f}%)")
    
    total_classified = sum(counts.values())
    print(f"\nTotal classified: {total_classified} / {total}")
    print(f"Match: {'YES' if total_classified == total else 'NO'}")
    
    # Show DATA_NOT_AVAILABLE by benchmark
    print("\n=== DATA_NOT_AVAILABLE by benchmark ===")
    da_by_bm = {}
    for folio in folios:
        cat = classify_folio(folio, valuation_by_client, levels, valuation_date)
        if cat == 'DATA_NOT_AVAILABLE':
            scheme = folio.scheme
            mapping = scheme.benchmark if scheme else None
            bm_name = mapping.benchmark_name if mapping else 'UNKNOWN'
            da_by_bm[bm_name] = da_by_bm.get(bm_name, 0) + 1
    for bm, cnt in sorted(da_by_bm.items(), key=lambda x: -x[1]):
        print(f"  {bm}: {cnt}")
    
    # Show UNMAPPED breakdown
    print("\n=== UNMAPPED breakdown ===")
    unmapped_by_reason = {'Other / Unmapped': 0, 'needs_mapping': 0, 'no_mapping': 0}
    for folio in folios:
        cat = classify_folio(folio, valuation_by_client, levels, valuation_date)
        if cat == 'UNMAPPED':
            scheme = folio.scheme
            mapping = scheme.benchmark if scheme else None
            bm_name = mapping.benchmark_name if mapping else 'NO MAPPING'
            bm_status = mapping.status if mapping else 'N/A'
            if bm_name == 'Other / Unmapped':
                unmapped_by_reason['Other / Unmapped'] += 1
            elif bm_status == 'needs_mapping':
                unmapped_by_reason['needs_mapping'] += 1
            else:
                unmapped_by_reason['no_mapping'] += 1
    for reason, cnt in unmapped_by_reason.items():
        print(f"  {reason}: {cnt}")
    
    # Show INSUFFICIENT_HISTORY breakdown
    print("\n=== INSUFFICIENT_HISTORY breakdown ===")
    ih_reasons = {'no_transactions': 0, 'no_buy_tx': 0, 'holding_none': 0}
    for folio in folios:
        cat = classify_folio(folio, valuation_by_client, levels, valuation_date)
        if cat == 'INSUFFICIENT_HISTORY':
            buy_transactions = [t for t in folio.transactions if t.transaction_type in ('buy', 'switch_in', 'purchase', 'sip')]
            valuation = valuation_by_client.get(folio.client_id) if folio.client_id else None
            if not folio.transactions:
                ih_reasons['no_transactions'] += 1
            elif not buy_transactions:
                ih_reasons['no_buy_tx'] += 1
            elif not valuation or not valuation.avg_holding_days:
                ih_reasons['holding_none'] += 1
    for reason, cnt in ih_reasons.items():
        print(f"  {reason}: {cnt}")
    
    # Show AHEAD/BEHIND/IN_LINE breakdown
    for cat in ['AHEAD', 'BEHIND', 'IN_LINE']:
        if cat in counts:
            print(f"\n=== {cat} by benchmark ===")
            bm_counts = {}
            for folio in folios:
                c = classify_folio(folio, valuation_by_client, levels, valuation_date)
                if c == cat:
                    scheme = folio.scheme
                    mapping = scheme.benchmark if scheme else None
                    bm_name = mapping.benchmark_name if mapping else 'UNKNOWN'
                    bm_counts[bm_name] = bm_counts.get(bm_name, 0) + 1
            for bm, cnt in sorted(bm_counts.items(), key=lambda x: -x[1]):
                print(f"  {bm}: {cnt}")
    
    # Verify overlap with CRISIL (NO TRI LEVELS) folios
    print("\n=== CRISIL schemes analysis ===")
    crisil_folios = 0
    for folio in folios:
        scheme = folio.scheme
        mapping = scheme.benchmark if scheme else None
        if mapping and mapping.status == 'reviewed' and mapping.benchmark_name != 'Other / Unmapped':
            bm_name = mapping.benchmark_name
            normalized = normalize_header(bm_name)
            if normalized not in levels:
                crisil_folios += 1
                cat = classify_folio(folio, valuation_by_client, levels, valuation_date)
                if cat == 'DATA_NOT_AVAILABLE':
                    pass
                else:
                    print(f"  CRISIL folio classified as {cat}: {folio.folio_number} -> {mapping.benchmark_name}")
    print(f"Total folios in CRISIL schemes (reviewed): {crisil_folios}")
    
    # Verify the 504 CRISIL folios
    print("\n=== 504 CRISIL folios reconciliation ===")
    crisil_in_data_not_available = 0
    crisil_in_insufficient = 0
    crisil_in_unmapped = 0
    crisil_in_no_val = 0
    for folio in folios:
        scheme = folio.scheme
        mapping = scheme.benchmark if scheme else None
        if mapping and mapping.status == 'reviewed' and mapping.benchmark_name != 'Other / Unmapped':
            bm_name = mapping.benchmark_name
            normalized = normalize_header(bm_name)
            if normalized not in levels:
                cat = classify_folio(folio, valuation_by_client, levels, valuation_date)
                if cat == 'DATA_NOT_AVAILABLE':
                    crisil_in_data_not_available += 1
                elif cat == 'INSUFFICIENT_HISTORY':
                    crisil_in_insufficient += 1
                elif cat == 'UNMAPPED':
                    crisil_in_unmapped += 1
                elif cat == 'NO_VALUATION':
                    crisil_in_no_val += 1
    print(f"CRISIL folios in DATA_NOT_AVAILABLE: {crisil_in_data_not_available}")
    print(f"CRISIL folios in INSUFFICIENT_HISTORY: {crisil_in_insufficient}")
    print(f"CRISIL folios in UNMAPPED: {crisil_in_unmapped}")
    print(f"CRISIL folios in NO_VALUATION: {crisil_in_no_val}")
    print(f"Total CRISIL folios: {crisil_in_data_not_available + crisil_in_insufficient + crisil_in_unmapped + crisil_in_no_val}")
    
    db.close()


if __name__ == "__main__":
    main()