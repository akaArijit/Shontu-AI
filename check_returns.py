import requests

r = requests.get('http://127.0.0.1:8000/api/v1/benchmark-graph')
data = r.json()

# Check Nifty 500 TRI cluster
for cluster in data.get('clusters', []):
    if cluster['name'] == 'Nifty 500 TRI':
        print('Nifty 500 TRI cluster:')
        stats = cluster['stats']
        print('  Stats:', stats)
        
        # Check all 64 available folios
        available_folios = [f for f in cluster['folios'] if f['performance'] in ['ahead', 'behind', 'in_line']]
        print(f'\n  Available folios: {len(available_folios)}')
        
        xirr_count = 0
        absolute_count = 0
        
        for f in available_folios:
            folio_return = f.get('folio_comparison_return')
            benchmark_return = f.get('benchmark_return')
            benchmark_xirr = f.get('benchmark_xirr')
            benchmark_tri_return = f.get('benchmark_tri_return')
            xirr = f.get('xirr')
            comparison_method = f.get('benchmark_comparison_method')
            
            if xirr is not None:
                xirr_count += 1
            else:
                absolute_count += 1
                
            print(f'    folio={f["folio_number"]}, client={f["client_name"]}, holding_days={f.get("holding_period")}, xirr={xirr}, folio_comparison_return={folio_return}, benchmark_return={benchmark_return}, benchmark_xirr={benchmark_xirr}, benchmark_tri_return={benchmark_tri_return}, comparison_method={comparison_method}, performance={f["performance"]}')
        
        print(f'\n  XIRR folios: {xirr_count}, Absolute return folios: {absolute_count}')
        
        # Check the 1 behind folio
        behind_folios = [f for f in cluster['folios'] if f['performance'] == 'behind']
        print(f'\n  Behind folios: {len(behind_folios)}')
        for f in behind_folios:
            print(f'    folio={f["folio_number"]}, client={f["client_name"]}, holding_days={f.get("holding_period")}, xirr={f.get("xirr")}, folio_comparison_return={f.get("folio_comparison_return")}, benchmark_return={f.get("benchmark_return")}, benchmark_tri_return={f.get("benchmark_tri_return")}, benchmark_xirr={f.get("benchmark_xirr")}, difference={f.get("benchmark_difference")}, comparison_method={f.get("benchmark_comparison_method")}, performance={f["performance"]}')
        
        break