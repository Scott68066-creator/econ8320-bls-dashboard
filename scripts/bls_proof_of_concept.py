#!/usr/bin/env python3
"""Retrieve seven national BLS series for ECON 8320 (no API key needed)."""
import csv
import json
import sys
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SERIES = {
    'CES0000000001': 'Total nonfarm payroll employment',
    'LNS14000000': 'Unemployment rate',
    'LNS11300000': 'Labor force participation rate',
    'CES9000000001': 'Total government employment',
    'CES9091000001': 'Federal government employment',
    'CES9092000001': 'State government employment',
    'CES9093000001': 'Local government employment',
}
API_URL = 'https://api.bls.gov/publicAPI/v1/timeseries/data/'
CURRENT_YEAR = datetime.now().year
payload = json.dumps({'seriesid': list(SERIES), 'startyear': str(CURRENT_YEAR - 2), 'endyear': str(CURRENT_YEAR)}).encode('utf-8')
request = Request(API_URL, data=payload, headers={'Content-Type': 'application/json', 'User-Agent': 'ECON8320-BLS-POC/1.0'}, method='POST')
print(f'Requesting {len(SERIES)} series, {CURRENT_YEAR-2}–{CURRENT_YEAR}, from BLS...')
try:
    with urlopen(request, timeout=35) as response:
        result = json.load(response)
except (HTTPError, URLError, TimeoutError, ValueError) as exc:
    sys.exit(f'BLS request failed: {exc}')

if result.get('status') != 'REQUEST_SUCCEEDED':
    sys.exit(f'BLS API did not succeed: {result.get("status")}; messages={result.get("message")}')

rows = []
returned = set()
for series in result.get('Results', {}).get('series', []):
    sid = series.get('seriesID', '')
    returned.add(sid)
    monthly = [d for d in series.get('data', []) if d.get('period', '') in [f'M{i:02d}' for i in range(1, 13)]]
    for d in monthly:
        rows.append({'series_id': sid, 'series_name': SERIES.get(sid, 'Unknown'), 'date': f'{d["year"]}-{d["period"][1:]}', 'value': d['value'], 'unit': 'percent' if sid.startswith('LNS') else 'thousands of jobs'})
    latest = max(monthly, key=lambda d: (int(d['year']), int(d['period'][1:]))) if monthly else None
    print(f'{sid} | {SERIES.get(sid)} | {len(monthly)} monthly observations | latest: {latest["year"]}-{latest["period"][1:]} = {latest["value"]}' if latest else f'{sid} | NO MONTHLY OBSERVATIONS')

missing = set(SERIES) - returned
if missing:
    print('WARNING: missing series:', ', '.join(sorted(missing)))
rows.sort(key=lambda r: (r['series_id'], r['date']))
out = Path('bls_seven_series.csv')
with out.open('w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['series_id', 'series_name', 'date', 'value', 'unit'])
    writer.writeheader()
    writer.writerows(rows)
print(f'\nSaved {len(rows)} observations to {out.resolve()}')
if missing or not rows:
    sys.exit(1)
