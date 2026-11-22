import sys
sys.path.insert(0, r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api')
from tests.test_milestone2 import four_files, transactions_xlsx, tx, build_preview

transactions = transactions_xlsx([tx('15-01-2024', 'Apex Bluechip Fund', 'F999', 'Alice Example', 'PURCHASE', '1000')])
files = four_files(transactions=transactions)

plan = build_preview(files)

# Check the raw transaction data
print('Transactions:')
for t in plan['transactions']:
    print(f'  folio_ref={t.get("folio_ref")}')
    print(f'  match_status={t.get("match_status")}')
    print(f'  folio_number={t.get("source_folio_number")}')
    print(f'  scheme_key={t.get("scheme_key")}')
    print(f'  source_scheme_name={t.get("source_scheme_name")}')
    print(f'  client_ref={t.get("client_ref")}')
    print()

# Check the folios
print('Folios:')
for i, f in enumerate(plan['folios']):
    print(f'  index={i}, client_ref={f.get("client_ref")}, folio_number={f.get("folio_number")}, scheme_key={f.get("scheme_key")}')