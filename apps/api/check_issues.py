from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.db.models import ImportIssue, UploadBatch

db = SessionLocal()
try:
    batch = db.query(UploadBatch).order_by(UploadBatch.confirmed_at.desc()).first()
    print(f"Batch: {batch.import_id}")
    
    # Get all import issues
    issues = db.query(ImportIssue).filter(ImportIssue.batch_id == batch.id).all()
    print(f"Total issues: {len(issues)}")
    
    # Group by file_type
    from collections import Counter
    file_types = Counter(i.file_type for i in issues)
    print(f"\nIssues by file_type:")
    for ft, count in file_types.most_common():
        print(f"  {ft}: {count}")
    
    # Transaction issues
    txn_issues = [i for i in issues if i.file_type == 'transactions']
    print(f"\nTransaction issues: {len(txn_issues)}")
    
    # Group by field
    fields = Counter(i.field for i in txn_issues)
    print(f"\nTransaction issues by field:")
    for f, count in fields.most_common():
        print(f"  {f}: {count}")
    
    # Show first 20 transaction issues
    print(f"\nFirst 20 transaction issues:")
    for i in txn_issues[:20]:
        print(f"  Row {i.row_number} | {i.field} | {i.severity} | {i.message[:100]}")

finally:
    db.close()