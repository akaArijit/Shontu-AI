import sys
sys.path.insert(0, 'apps/api/src')
from mfd_dashboard.db.session import SessionLocal
from mfd_dashboard.calculations import calculate_folio_metrics, DatedAmount
from mfd_dashboard.db.models import Folio, Transaction
from sqlalchemy import select

db = SessionLocal()
try:
    folio_num = "'1000145221"
    folio = db.scalars(select(Folio).where(Folio.folio_number == folio_num)).first()
    print('Folio AUM:', folio.aum)
    print('Folio units:', folio.units)
    print('Folio value_date:', folio.value_date)
    
    transactions = db.scalars(select(Transaction).where(Transaction.folio_id == folio.id)).all()
    print('Number of transactions:', len(transactions))
    for t in transactions:
        print('  ', t.transaction_date, t.transaction_type, t.amount, t.nav, t.units)
    
    dated_transactions = [
        DatedAmount(
            flow_date=t.transaction_date,
            amount=t.amount,
            kind=t.transaction_type,
            units=t.units
        )
        for t in transactions
    ]
    
    metrics = calculate_folio_metrics(
        dated_transactions,
        current_value=folio.aum,
        valuation_date=folio.value_date
    )
    print('Metrics:')
    for k, v in metrics.items():
        print('  ' + k + ': ' + str(v))
finally:
    db.close()