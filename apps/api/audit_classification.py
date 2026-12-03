from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import (
    Folio, Scheme, SchemeBenchmark, Transaction, PortfolioValuation, UploadBatch
)
from sqlalchemy import select, func, and_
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

def main():
    db = SessionLocal()
    levels = load_benchmark_levels(db)
    batch = db.scalars(select(UploadBatch).order_by(UploadBatch.confirmed_at.desc()).limit(1)).first()
    valuation_date = batch.report_date if batch else date.today()
    print(f"Valuation date: {valuation_date}")

    # Total folios
    total = db.scalar(select(func.count(Folio.id)))
    print(f"Total folios: {total}")

    # 1. UNMAPPED (Other / Unmapped)
    unmapped = db.scalar(select(func.count(Folio.id)).select_from(Folio).join(Scheme, Folio.scheme_id == Scheme.id).join(SchemeBenchmark, Scheme.id == SchemeBenchmark.scheme_id).where(SchemeBenchmark.benchmark_name == 'Other / Unmapped'))
    print(f"1. UNMAPPED (Other / Unmapped): {unmapped}")

    # 2. NEEDS REVIEW (mapping needs_review, NOT Other / Unmapped)
    needs_review = db.scalar(select(func.count(Folio.id)).select_from(Folio).join(Scheme, Folio.scheme_id == Scheme.id).join(SchemeBenchmark, Scheme.id == SchemeBenchmark.scheme_id).where(and_(SchemeBenchmark.status == 'needs_review', SchemeBenchmark.benchmark_name != 'Other / Unmapped')))
    print(f"2. NEEDS REVIEW (needs_review, not Other): {needs_review}")

    # 3. NO VALUATION (client has no PortfolioValuation)
    no_val = db.scalar(select(func.count(Folio.id)).where(~Folio.client_id.in_(select(PortfolioValuation.client_id).where(PortfolioValuation.client_id.is_not(None)))))
    print(f"3. NO VALUATION (client no PortfolioValuation): {no_val}")

    # 4. NO TRANSACTIONS
    no_tx = db.scalar(select(func.count(Folio.id)).where(~Folio.id.in_(select(Transaction.folio_id).where(Transaction.folio_id.is_not(None)))))
    print(f"4. NO TRANSACTIONS: {no_tx}")

    # 5. NO VALID HOLDING PERIOD (has tx but no buy/switch_in/purchase/sip)
    tx_folio_ids = set(t[0] for t in db.execute(select(Transaction.folio_id).where(Transaction.folio_id.is_not(None)).distinct()).all())
    valid_holding = 0
    for fid in tx_folio_ids:
        first_tx = db.scalar(select(func.min(Transaction.transaction_date)).where(and_(Transaction.folio_id == fid, Transaction.transaction_type.in_(('buy', 'switch_in', 'purchase', 'sip')))))
        if first_tx:
            valid_holding += 1
    no_holding = len(tx_folio_ids) - valid_holding
    print(f"5. NO VALID HOLDING PERIOD (has tx but no buy/sip): {no_holding} / {len(tx_folio_ids)} tx folios")

    # 6. NO TRI LEVELS (CRISIL etc.) - for eligible folios
    tx_folios = db.execute(select(Folio.id, Folio.folio_number, Folio.scheme_id, SchemeBenchmark.benchmark_name, 
        func.min(Transaction.transaction_date).label('first_tx'))
        .select_from(Folio)
        .join(Transaction, Folio.id == Transaction.folio_id)
        .join(Scheme, Folio.scheme_id == Scheme.id)
        .join(SchemeBenchmark, Scheme.id == SchemeBenchmark.scheme_id)
        .where(and_(SchemeBenchmark.status == 'reviewed', SchemeBenchmark.benchmark_name != 'Other / Unmapped'))
        .group_by(Folio.id, Folio.folio_number, Folio.scheme_id, SchemeBenchmark.benchmark_name)).all()

    fully_eligible = 0
    no_tri = 0
    coverage_gap = 0
    ahead = 0
    behind = 0
    in_line = 0
    too_recent = 0

    for f in tx_folios:
        if f.first_tx:
            days = (valuation_date - f.first_tx).days
            if days < 30:
                too_recent += 1
            # Check valuation
            folio = db.get(Folio, f.id)
            val = db.scalar(select(PortfolioValuation).where(PortfolioValuation.client_id == folio.client_id)) if folio.client_id else None
            if val:
                fully_eligible += 1
                bm_key = normalize_header(f.benchmark_name)
                if bm_key in levels:
                    bm_levels = levels[bm_key]
                    dates = sorted(bm_levels.keys())
                    from_date = valuation_date - timedelta(days=days)
                    if dates[0] <= from_date and dates[-1] >= valuation_date:
                        # TRI covers - classify by performance
                        client_return = float(val.cagr) if val.cagr else None
                        if client_return is not None:
                            cagr, _ = _calculate_benchmark_cagr(bm_levels, from_date, valuation_date)
                            if cagr is not None:
                                diff = client_return - cagr
                                if diff > 0.5:
                                    ahead += 1
                                elif diff < -0.5:
                                    behind += 1
                                else:
                                    in_line += 1
                            else:
                                coverage_gap += 1
                        else:
                            coverage_gap += 1
                    else:
                        no_tri += 1
                else:
                    coverage_gap += 1
            else:
                coverage_gap += 1

    print(f"\n=== MUTUALLY EXCLUSIVE BREAKDOWN ===")
    print(f"1. UNMAPPED (Other / Unmapped): {unmapped}")
    print(f"2. NEEDS REVIEW (needs_review, not Other): {needs_review}")
    print(f"3. NO VALUATION: {no_val}")
    print(f"4. NO TRANSACTIONS: {no_tx}")
    print(f"5. NO VALID HOLDING PERIOD: {no_holding}")
    print(f"6. NO TRI LEVELS (CRISIL etc.): {no_tri}")
    print(f"7. TRI COVERAGE GAP (date range): {coverage_gap}")
    print(f"8. TOO RECENT (<30 days): {too_recent}")
    print(f"9. AHEAD: {ahead}")
    print(f"10. BEHIND: {behind}")
    print(f"11. IN LINE: {in_line}")
    
    total_classified = unmapped + needs_review + no_val + no_tx + no_holding + no_tri + coverage_gap + ahead + behind + in_line
    print(f"\nTotal classified: {total_classified} / {total}")
    print(f"Too recent (<30 days) - subset of above: {too_recent}")

    db.close()

if __name__ == "__main__":
    main()