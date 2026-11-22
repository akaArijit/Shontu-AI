import sys
sys.path.insert(0, r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api')
from tests.test_milestone2 import four_files, transactions_xlsx, tx, build_preview

transactions = transactions_xlsx([tx('15-01-2024', 'Apex Bluechip Fund', 'F999', 'Alice Example', 'PURCHASE', '1000')])
files = four_files(transactions=transactions)

plan = build_preview(files)
print('Transactions:')
for t in plan['transactions']:
    print(f'  folio_ref={t.get("folio_ref")}, match_status={t.get("match_status")}, folio_number={t.get("source_folio_number")}, scheme={t.get("source_scheme_name")}')

print('Folios:')
for f in plan['folios']:
    print(f'  client_ref={f.get("client_ref")}, folio_number={f.get("folio_number")}, scheme={f.get("scheme_key")}')