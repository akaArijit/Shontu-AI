import sys
sys.path.insert(0, r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api')
from tests.test_milestone2 import four_files, transactions_xlsx, tx, build_preview
from mfd_dashboard.ingest.service import normalize_folio, key_for_name

# Test the normalization functions
print("normalize_folio('F999'):", normalize_folio('F999'))
print("normalize_folio('F001'):", normalize_folio('F001'))
print("key_for_name('Apex Bluechip Fund'):", key_for_name('Apex Bluechip Fund'))
print("key_for_name('Apex Midcap Fund'):", key_for_name('Apex Midcap Fund'))

transactions = transactions_xlsx([tx('15-01-2024', 'Apex Bluechip Fund', 'F999', 'Alice Example', 'PURCHASE', '1000')])
files = four_files(transactions=transactions)

# Check the parsed transactions
from mfd_dashboard.ingest.xlsx import parse_transactions
from mfd_dashboard.ingest.service import normalize_folio, key_for_name

transactions_file = files['transactions'][1]
print(f"\nTransactions file: {transactions_file}")

# Parse manually
import openpyxl
wb = openpyxl.load_workbook(transactions_file, read_only=True, data_only=True)
ws = wb.active
print(f"Sheet: {ws.title}")
for row in ws.iter_rows(min_row=1, max_row=5, values_only=True):
    print(row)