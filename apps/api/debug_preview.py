import sys
sys.path.insert(0, r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api')
from fastapi.testclient import TestClient
from mfd_dashboard.main import create_app
from mfd_dashboard.auth import create_api_key_for_user, create_initial_admin
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.base import Base
from mfd_dashboard.db.session import engine
from mfd_dashboard.core.paths import PREVIEWS_DIR
from tests.fixtures import four_files
import tempfile
from pathlib import Path
import os

TEST_DATA_DIR = Path(tempfile.mkdtemp(prefix='test-'))
db_url = 'sqlite:///' + (TEST_DATA_DIR / 'test.sqlite3').as_posix()
os.environ['MFD_DATABASE_URL'] = db_url
os.environ['MFD_DISABLE_MASKING'] = '1'

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)
PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

with SessionLocal() as db:
    create_initial_admin(db, 'admin', 'admin@test.local', 'TestPassword123!', 'Test Admin')

app = create_app()
client = TestClient(app)

with SessionLocal() as db:
    from mfd_dashboard.db.models import User
    admin = db.query(User).filter(User.username == 'admin').first()
    api_key, raw_key = create_api_key_for_user(db, admin, 'test-admin-key', 'admin')

client.headers.update({'X-API-Key': raw_key})

files = four_files()
FILE_FIELDS = {
    "clients": "clients_file",
    "folios": "folios_file",
    "portfolio": "portfolio_file",
    "transactions": "transactions_file",
}
response = client.post(
    "/api/v1/imports/preview",
    files={
        FILE_FIELDS[kind]: (name, data, "application/octet-stream")
        for kind, (name, data) in files.items()
    },
)
print('Status:', response.status_code)
preview = response.json()
print('Preview keys:', list(preview.keys()))
print('Has idempotency_key:', 'idempotency_key' in preview)
if 'idempotency_key' in preview:
    print('idempotency_key:', preview['idempotency_key'])