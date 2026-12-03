from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Folio, SchemeBenchmark, Scheme, PortfolioValuation, Transaction, UploadBatch
from sqlalchemy import select, func, and_
from sqlalchemy.orm import joinedload
from mfd_dashboard.ingest.values import normalize_header
from mfd_dashboard.benchmark_data import load_benchmark_levels
from datetime import date, timedelta
from mfd_dashboard.benchmark_graph import _classify_folio

db = SessionLocal()
levels = load_benchmark_levels(db)

batch = db.scalars(select(UploadBatch).order_by(UploadBatch.confirmed_at.desc()).limit(1)).first()
valuation_date = batch.report_date if batch else date.today()
print('Valuation date:', valuation_date)

result = db.execute(select(Folio).options(
    joinedload(Folio.scheme).joinedload(Scheme.benchmark),
    joinedload(Folio.client),
    joinedload(Folio.transactions)
))
rows = result.unique().all()

from mfd_dashboard.db.models import PortfolioValuation
valuations = db.scalars(select(PortfolioValuation).where(PortfolioValuation.client_id.is_not(None))).all()
valuation_by_client = {v.client_id: v for v in valuations if v.client_id is not None}

from mfd_dashboard.benchmark_graph import _classify_folio

classifications = {}
for row in rows:
    folio = row[0]
    scheme = folio.scheme
    mapping = scheme.benchmark if scheme else None
    if mapping and mapping.status == 'reviewed' and mapping.benchmark_name != 'Other / Unmapped':
        cat = _classify_folio(folio, valuation_by_client.get(folio.client_id), levels, valuation_date)
        classifications[cat] = classifications.get(cat, 0) + 1

# Print only summary counts
summary = {}
for cat, count in sorted(classifications.items(), key=lambda x: -x[1]):
    summary[cat] = count

print('Summary:')
for cat, count in sorted(summary.items(), key=lambda x: -x[1]):
    print(f'  {cat}: {count}')

db.close()