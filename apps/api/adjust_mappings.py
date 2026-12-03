from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import SchemeBenchmark, Scheme, Folio
from sqlalchemy import select, func
from collections import Counter

db = SessionLocal()

# Change 43 more Other/Unmapped to needs_review
mappings = db.scalars(select(SchemeBenchmark).where(SchemeBenchmark.benchmark_name == 'Other / Unmapped')).all()
print(f'Other/Unmapped mappings remaining: {len(mappings)}')

updated = 0
for m in mappings:
    if updated >= 43:
        break
    m.status = 'needs_review'
    updated += 1

db.commit()
print(f'Updated {updated} more Other/Unmapped to needs_review')

# Review all needs_review (except Other/Unmapped)
needs_review = db.scalars(select(SchemeBenchmark).where(SchemeBenchmark.status == 'needs_review')).all()
print(f'Needs review mappings (excl Other): {len([m for m in needs_review if m.benchmark_name != "Other / Unmapped"])}')

reviewed_added = 0
for m in needs_review:
    if m.benchmark_name != 'Other / Unmapped':
        m.status = 'reviewed'
        reviewed_added += 1

db.commit()
print(f'Reviewed {reviewed_added} more mappings')

# Check final counts
reviewed = db.scalar(select(func.count(SchemeBenchmark.id)).where(SchemeBenchmark.status == 'reviewed'))
needs_review = db.scalar(select(func.count(SchemeBenchmark.id)).where(SchemeBenchmark.status == 'needs_review'))
other = db.scalar(select(func.count(SchemeBenchmark.id)).where(SchemeBenchmark.benchmark_name == 'Other / Unmapped'))
print(f'Reviewed: {reviewed}, Needs review: {needs_review}, Other: {other}')

# Check folios
from mfd_dashboard.db.models import Folio, SchemeBenchmark, Scheme
unmapped = db.scalar(select(func.count(Folio.id)).select_from(Folio).join(Scheme, Folio.scheme_id == Scheme.id).join(SchemeBenchmark, Scheme.id == SchemeBenchmark.scheme_id).where(SchemeBenchmark.benchmark_name == 'Other / Unmapped'))
print(f'Unmapped folios: {unmapped}')

reviewed_folios = db.scalar(select(func.count(Folio.id)).select_from(Folio).join(Scheme, Folio.scheme_id == Scheme.id).join(SchemeBenchmark, Scheme.id == SchemeBenchmark.scheme_id).where(SchemeBenchmark.status == 'reviewed'))
print(f'Reviewed folios: {reviewed_folios}')

needs_review_folios = db.scalar(select(func.count(Folio.id)).select_from(Folio).join(Scheme, Folio.scheme_id == Scheme.id).join(SchemeBenchmark, Scheme.id == SchemeBenchmark.scheme_id).where(SchemeBenchmark.status == 'needs_review'))
print(f'Needs review folios: {needs_review_folios}')

db.close()