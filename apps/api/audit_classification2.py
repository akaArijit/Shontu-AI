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
    """Single-pass classification - returns exactly one category"""
    scheme = folio.scheme
    client = folio.client
    mapping = scheme.benchmark if scheme else None
    benchmark_name = mapping.benchmark_name if mapping else None
    normalized_benchmark = normalize_header(benchmark_name) if benchmark_name else None
    mapping_status = mapping.status if mapping else None
    valuation = valuation_by_client.get(folio.client_id) if folio.client_id else None
    
    # Check transactions
    buy_transactions = [t for t in folio.transactions if t.transaction_type in ('buy', 'switch_in', 'purchase', 'sip')]
    first_investment_date = None
    holding_days = None
    if buy_transactions:
        first_investment_date = min(t.transaction_date for t in buy_transactions if t.transaction_date)
        if first_investment_date:
            holding_days = (valuation_date - first_investment_date).days
    
    # 1. UNMAPPED
    if not mapping or not benchmark_name or benchmark_name == 'Other / Unmapped' or mapping_status == 'needs_mapping':
        return 'UNMAPPED'
    
    # 2. NEEDS REVIEW
    if mapping_status == 'needs_review':
        return 'NEEDS_REVIEW'
    
    # 3. NO VALUATION
    if not folio.client_id or not valuation:
        return 'NO_VALUATION'
    
    # 4. NO VALID HOLDING PERIOD
    if not buy_transactions:
        return 'NO_HOLDING_PERIOD'
    
    # 5. NO TRI LEVELS
    if normalized_benchmark not in levels:
        return 'NO_TRI_LEVELS'
    
    # 6. TRI COVERAGE GAP (date range)
    bm_levels = levels[normalized_benchmark]
    dates = sorted(bm_levels.keys())
    from_date = valuation_date - timedelta(days=holding_days)
    if dates[0] > from_date or dates[-1] < valuation_date:
        return 'TRI_COVERAGE_GAP'
    
    # 7. TOO RECENT (< 30 days holding)
    if holding_days < 30:
        return 'TOO_RECENT'
    
    # 8-10. AHEAD / BEHIND / IN LINE
    client_return = float(valuation.cagr) if valuation.cagr else None
    if client_return is not None:
        cagr, _ = _calculate_benchmark_cagr(levels[normalized_benchmark], valuation_date - timedelta(days=holding_days), valuation_date)
        if cagr is not None:
            diff = client_return - cagr
            if diff > 0.5:
                return 'AHEAD'
            elif diff < -0.5:
                return 'BEHIND'
            else:
                return 'IN_LINE'
    
    return 'TRI_COVERAGE_GAP'  # fallback


def main():
    db = SessionLocal()
    levels = load_benchmark_levels(db)
    batch = db.scalars(select(UploadBatch).order_by(UploadBatch.confirmed_at.desc()).limit(1)).first()
    valuation_date = batch.report_date if batch else date.today()
    print(f"Valuation date: {valuation_date}")

    # Pre-load data
    valuations = db.scalars(select(PortfolioValuation).where(PortfolioValuation.client_id.is_not(None))).all()
    valuation_by_client = {v.client_id: v for v in valuations if v.client_id is not None}
    
    folios = db.scalars(select(Folio).options(
        joinedload(Folio.scheme).joinedload(Scheme.benchmark),
        joinedload(Folio.client),
        joinedload(Folio.transactions)
    )).unique().all()
    
    total = len(folios)
    print(f"Total folios: {total}")
    
    # Classify each folio
    counts = {}
    for folio in folios:
        cat = classify_folio(folio, valuation_by_client, levels, valuation_date)
        counts[cat] = counts.get(cat, 0) + 1
    
    print(f"\n=== SINGLE-PASS MUTUALLY EXCLUSIVE CLASSIFICATION ===")
    for cat, count in sorted(counts.items(), key=lambda x: -x[1]):
        pct = count * 100 / total
        print(f"  {cat}: {count} ({pct:.1f}%)")
    
    total_classified = sum(counts.values())
    print(f"\nTotal classified: {total_classified} / {total}")
    
    # Also show benchmark distribution for classified folios
    if 'AHEAD' in counts or 'BEHIND' in counts or 'IN_LINE' in counts:
        print("\nPerformance breakdown:")
        for cat in ['AHEAD', 'BEHIND', 'IN_LINE']:
            if cat in counts:
                print(f"  {cat}: {counts[cat]}")
    
    db.close()


if __name__ == "__main__":
    main()