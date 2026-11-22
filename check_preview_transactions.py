import asyncio
import httpx
from pathlib import Path

async def test():
    async with httpx.AsyncClient(base_url='http://127.0.0.1:8000') as client:
        base = Path('samples/investwell_demo')
        files = {
            'clients_file': open(base / 'demo_client_details.xlsx', 'rb'),
            'folios_file': open(base / 'demo_folios.xlsx', 'rb'),
            'portfolio_file': open(base / 'demo_portfolio_valuation.xlsx', 'rb'),
            'transactions_file': open(base / 'demo_transactions.xlsx', 'rb'),
        }
        
        form_data = {}
        for key, f in files.items():
            form_data[key] = (f.name, f, 'application/octet-stream')
        
        try:
            resp = await client.post('/api/v1/imports/preview', files=form_data)
            result = resp.json()
            print('Transactions:')
            for t in result.get('transactions', [])[:5]:
                print(f'  folio={t.get("source_folio_number")}, scheme={t.get("source_scheme_name")}, scheme_name={t.get("scheme_name")}, match_status={t.get("match_status")}')
        except Exception as e:
            print('Error:', e)
        finally:
            for f in files.values():
                f.close()

asyncio.run(test())