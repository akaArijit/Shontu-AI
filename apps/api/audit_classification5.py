from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import (
    Folio, Scheme, SchemeBenchmark, Transaction, PortfolioValuation, UploadBatch
)
from sqlalchemy import select, func, and_
from sqlalchemy.orm import joinedload
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.benchmark_data import load_benchmark_levels
from datetime import date, timedelta

def main():
    db = SessionLocal()
    levels = load_benchmark_levels(db)
    batch = db.scalars(select(UploadBatch).order_by(UploadBatch.confirmed_at.desc()).limit(1)).first()
    valuation_date = batch.report_date if batch else date.today()
    print(f"Valuation date: {valuation_date}")

    # Pre-load data
    valuations = db.scalars(select(PortfolioValuation).where(PortfolioValuation.client_id.is_not(None))).all()
    valuation_by_client = {v.client_id: v for v in valuations if v.client_id is not None}
    
    # Get folios WITH transactions
    tx_folios = db.scalars(select(Folio).options(
        joinedload(Folio.scheme).joinedload(Scheme.benchmark),
        joinedload(Folio.client),
        joinedload(Folio.transactions)
    ).where(Folio.id.in_(select(Transaction.folio_id).where(Transaction.folio_id.is_not(None))))).unique().all()
    
    total_tx = len(tx_folios)
    print(f"Folios with transactions: {total_tx}")
    
    counts = {}
    for folio in tx_folios:
        scheme = folio.scheme
        client = folio.client
        mapping = scheme.benchmark if scheme else None
        benchmark_name = mapping.benchmark_name if mapping else None
        normalized_benchmark = normalize_header(benchmark_name) if benchmark_name else None
        mapping_status = mapping.status if mapping else None
        valuation = valuation_by_client.get(folio.client_id) if folio.client_id else None
        
        buy_transactions = [t for t in folio.transactions if t.transaction_type in ('buy', 'switch_in', 'purchase', 'sip')]
        first_investment_date = None
        holding_days = None
        if buy_transactions:
            first_investment_date = min(t.transaction_date for t in buy_transactions if t.transaction_date)
            if first_investment_date:
                holding_days = (valuation_date - first_investment_date).days
        
        print(f"\nFolio {folio.id}: {folio.folio_number}")
        print(f"  scheme={folio.scheme.name if folio.scheme else 'None'}")
        print(f"  mapping_status={mapping_status}, benchmark={benchmark_name}")
        print(f"  valuation={'yes' if valuation else 'no'}")
        print(f"  buy_transactions={len(buy_transactions)}")
        for t in folio.transactions:
            print(f"  TX: type={t.transaction_type}, date={t.transaction_date}")
        if buy_transactions:
            first = min(t.transaction_date for t in buy_transactions if t.transaction_date)
            print(f"  First investment: {first}, holding_days={holding_days}")
        
        # 1. UNMAPPED
        if not mapping or not benchmark_name or benchmark_name == 'Other / Unmapped' or mapping_status == 'needs_mapping':
            cat = 'UNMAPPED'
        # 2. NEEDS REVIEW
        elif mapping_status == 'needs_review':
            cat = 'NEEDS_REVIEW'
        # 3. NO VALUATION
        elif not folio.client_id or not valuation:
            cat = 'NO_VALUATION'
        # 4. NO VALID HOLDING PERIOD
        elif not buy_transactions:
            cat = 'NO_HOLDING_PERIOD'
        # 5. NO TRI LEVELS
        elif normalized_benchmark not in levels:
            cat = 'NO_TRI_LEVELS'
        # 6. TRI COVERAGE GAP
        else:
            bm_levels = levels[normalized_benchmark]
            dates = sorted(bm_levels.keys())
            from_date = valuation_date - timedelta(days=holding_days)
            if dates[0] > from_date or dates[-1] < valuation_date:
                cat = 'TRI_COVERAGE_GAP'
            # 7. TOO RECENT
            elif holding_days < 30:
                cat = 'TOO_RECENT'
            # 8-10. PERFORMANCE
            else:
                client_return = float(valuation.cagr) if valuation.cagr else None
                if client_return is not None:
                    cagr, _ = _calculate_benchmark_cagr(levels[normalized_benchmark], valuation_date - timedelta(days=holding_days), valuation_date)
                    if cagr is not None:
                        diff = client_return - cagr
                        if diff > 0.5:
                            cat = 'AHEAD'
                        elif diff < -0.5:
                            cat = 'BEHIND'
                        else:
                            cat = 'IN_LINE'
                    else:
                        cat = 'TRI_COVERAGE_GAP'
                else:
                    cat = 'TRI_COVERAGE_GAP'
        
        counts[cat] = counts.get(cat, 0) + 1
    
    total = len(tx_folios)
    print(f"\n=== TX FOLIOS CLASSIFICATION ===")
    for cat, count in sorted(counts.items(), key=lambda x: -x[1]):
        pct = count * 100 / total
        print(f"  {cat}: {count} ({pct:.1f}%)")
    
    db.close()


if __name__ == "__main__":
    main()