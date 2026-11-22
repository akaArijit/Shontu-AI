import sys
sys.path.insert(0, r'C:\Users\ariji\Desktop\Shontu AI\mfd-dashboard\apps\api\src')

from mfd_dashboard.benchmarks import match_benchmark_detail

demo_schemes = [
    "Apex Bluechip Fund",
    "Apex Midcap Opportunities Fund",
    "Apex Small Cap Fund",
    "Apex Healthcare Fund",
    "Apex PSU Equity Fund",
    "Apex Flexi Cap Fund",
    "Apex Large Cap Fund",
    "Apex Mid Cap 150 Index Fund",
    "Apex Small Cap 250 Index Fund",
    "Apex Pharma Fund",
    "Apex Public Sector Fund",
    "Apex Broad Market Fund",
    "Apex Blue Chip Advantage Fund",
    "Apex Unknown Sector Fund",
]

for scheme in demo_schemes:
    detail = match_benchmark_detail(scheme)
    print(f'{scheme:40s} -> {detail["benchmark_name"]:50s} | keyword: {detail.get("matched_keyword")} | type: {detail.get("match_type")} | confidence: {detail.get("confidence")}')