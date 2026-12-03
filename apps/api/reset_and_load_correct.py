import os
import json
import sys
sys.path.insert(0, 'C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/apps/api/src')

from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Base
from mfd_dashboard.db.session import engine
from mfd_dashboard.db.models import Base
from mfd_dashboard.ingest.service import confirm_import, _load_plan
from mfd_dashboard.ingest.service import _clear_snapshot
from mfd_dashboard.ingest.service import _preserve_scheme_benchmarks

import os
import json

# Clear the snapshot first
db = SessionLocal()
print('Clearing snapshot...')
from mfd_dashboard.ingest.service import _clear_snapshot
_clear_snapshot(db)

# Load the correct preview file with 2015 folios
previews_dir = 'C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/data/local/previews'
correct_file = '05b403be803f471799044a3bf08dd488.json'
path = os.path.join(previews_dir, correct_file)

print('Loading preview:', correct_file)
with open(path) as f:
    data = json.load(f)

# The preview file has an import_id
import_id = data.get('import_id')
print('Import ID:', import_id)

# Change status back to 'preview'
data['status'] = 'preview'
data['can_confirm'] = True
with open(path, 'w') as f:
    json.dump(data, f, indent=2)
print('Updated status to preview')

# Reload the plan
from mfd_dashboard.ingest.service import _load_plan
path_obj, plan = _load_plan(import_id)
print('Plan loaded:', plan.get('status'))
print('Can confirm:', plan.get('can_confirm'))
print('Counts:', plan.get('counts'))

# Confirm the import
from mfd_dashboard.ingest.service import confirm_import
result = confirm_import(db, import_id)
print('Confirm result:', result)

# Verify the import
from mfd_dashboard.db.models import Folio, Client, PortfolioValuation, UploadBatch, SchemeBenchmark, Transaction, Scheme
from sqlalchemy import select, func, and_

total = db.scalar(select(func.count(Folio.id)))
print('Total folios:', total)

total_clients = db.scalar(select(func.count(Client.id)))
print('Total clients:', total_clients)

from mfd_dashboard.db.models import PortfolioValuation, Transaction, SchemeBenchmark, Scheme, UploadBatch
from sqlalchemy import select, func, and_

reviewed = db.scalar(select(func.count(Folio.id)).select_from(Folio).join(Scheme, Folio.scheme_id == Scheme.id).join(SchemeBenchmark, Scheme.id == SchemeBenchmark.scheme_id).where(and_(SchemeBenchmark.status == 'reviewed', SchemeBenchmark.benchmark_name != 'Other / Unmapped')))
print('Reviewed folios:', reviewed)

needs_review = db.scalar(select(func.count(Folio.id)).select_from(Folio).join(Scheme, Folio.scheme_id == Scheme.id).join(SchemeBenchmark, Scheme.id == SchemeBenchmark.scheme_id).where(SchemeBenchmark.status == 'needs_review'))
print('Needs review folios:', needs_review)

unmapped = db.scalar(select(func.count(Folio.id)).select_from(Folio).join(Scheme, Folio.scheme_id == Scheme.id).join(SchemeBenchmark, Scheme.id == SchemeBenchmark.scheme_id).where(SchemeBenchmark.benchmark_name == 'Other / Unmapped'))
print('Unmapped folios:', unmapped)

vals = db.scalar(select(func.count(PortfolioValuation.client_id.distinct())).where(PortfolioValuation.client_id.is_not(None)))
print('Clients with valuations:', vals)

tx_folios = db.scalar(select(func.count(Folio.id.distinct())).select_from(Folio).join(Transaction, Folio.id == Transaction.folio_id))
print('Folios with transactions:', tx_folios)

from mfd_dashboard.db.models import UploadBatch
batches = db.execute(select(UploadBatch.id, UploadBatch.confirmed_at, func.count(Folio.id)).join(Folio, UploadBatch.id == Folio.batch_id).group_by(UploadBatch.id).order_by(UploadBatch.confirmed_at.desc())).all()
for b in batches:
    print('  Batch', b.id, b.confirmed_at, b[2], 'folios')

db.close()