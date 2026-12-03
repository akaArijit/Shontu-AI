from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import ImportIssue, UploadBatch

db = SessionLocal()
try:
    batch = db.query(UploadBatch).order_by(UploadBatch.confirmed_at.desc()).first()
    
    issues = db.query(ImportIssue).filter(ImportIssue.batch_id == batch.id, ImportIssue.file_type == 'folios').all()
    print(f"Total folio issues: {len(issues)}")
    
    from collections import Counter
    fields = Counter(i.field for i in issues)
    print(f"\nFolio issues by field:")
    for f, count in fields.most_common():
        print(f"  {f}: {count}")
    
    messages = Counter(i.message for i in issues)
    print(f"\nFolio issues by message (top 20):")
    for m, count in messages.most_common(20):
        print(f"  ({count}) {m[:120]}")
    
    # Check severity
    severity = Counter(i.severity for i in issues)
    print(f"\nSeverity: {dict(severity)}")

finally:
    db.close()