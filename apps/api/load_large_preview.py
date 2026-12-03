import os
import json
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import Base
from mfd_dashboard.db.session import engine
from mfd_dashboard.ingest.service import confirm_import, _load_plan
from mfd_dashboard.ingest.service import _clear_snapshot
from mfd_dashboard.ingest.service import _preserve_scheme_benchmarks

db = SessionLocal()

# Clear the snapshot first
print("Clearing snapshot...")
_clear_snapshot(db)

# Load the largest preview file
previews_dir = 'C:/Users/ariji/Desktop/Shontu AI/mfd-dashboard/data/local/previews'
largest = 'a67f64ce67ea4f4985c4ebe6a0a7e136.json'
path = os.path.join(previews_dir, largest)

with open(path) as f:
    data = json.load(f)

# The preview file has an import_id
import_id = data.get('import_id')
print(f'Import ID: {import_id}')

# Try to load the plan and confirm
try:
    path, plan = _load_plan(import_id)
    print(f'Plan loaded: {plan.get("status")}')
    print(f'Can confirm: {plan.get("can_confirm")}')
    print(f'Counts: {plan.get("counts")}')
    
    # Confirm the import
    result = confirm_import(db, import_id)
    print(f'Confirm result: {result}')
    
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()

db.close()