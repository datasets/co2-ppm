#!/usr/bin/env python3
"""Download and validate NOAA tables; preserve every numeric token verbatim."""
import argparse
import csv
import datetime
import io
import os
from pathlib import Path
import re
import urllib.request

BASE_URL = 'https://gml.noaa.gov/webdata/ccgg/trends/co2/'
USER_AGENT = 'datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)'
HEADERS = {
    'co2_mm_mlo': ['Date', 'Decimal Date', 'Average', 'Trend', 'Number of Days', 'Standard Deviation', 'Uncertainty'],
    'co2_mm_gl': ['Date', 'Decimal Date', 'Average', 'Average Uncertainty', 'Trend', 'Trend Uncertainty'],
    'co2_annmean_mlo': ['Year', 'Mean', 'Uncertainty'],
    'co2_annmean_gl': ['Year', 'Mean', 'Uncertainty'],
    'co2_gr_mlo': ['Year', 'Annual Increase', 'Uncertainty'],
    'co2_gr_gl': ['Year', 'Annual Increase', 'Uncertainty'],
}
NUMBER = re.compile(r'[+-]?\d+(?:\.\d+)?\Z')


def parse(name, text):
    monthly = name.startswith('co2_mm_')
    width = len(HEADERS[name]) + int(monthly)
    rows = []
    previous = None
    for line_number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        cells = line.split()
        if len(cells) != width or not all(NUMBER.fullmatch(v) for v in cells):
            raise ValueError(f'{name}:{line_number}: expected {width} numeric columns')
        if not re.fullmatch(r'\d{4}', cells[0]):
            raise ValueError(f'{name}:{line_number}: invalid year')
        year = int(cells[0])
        month = int(cells[1]) if monthly and cells[1].isdigit() else 1
        if monthly and not cells[1].isdigit():
            raise ValueError(f'{name}:{line_number}: invalid month')
        date = datetime.date(year, month, 1)
        if previous is not None and date <= previous:
            raise ValueError(f'{name}:{line_number}: dates must increase without duplicates')
        previous = date
        rows.append([f'{year:04d}-{month:02d}', *cells[2:]] if monthly else cells)
    if not rows:
        raise ValueError(f'{name}: no observations')
    return rows


def build(source_dir=None, root=Path('.')):
    # Fetch and parse all six sources before replacing any tracked output.
    sources, tables = {}, {}
    for name in HEADERS:
        if source_dir is not None:
            body = (source_dir / f'{name}.txt').read_bytes()
        else:
            request = urllib.request.Request(BASE_URL + name + '.txt', headers={'User-Agent': USER_AGENT})
            with urllib.request.urlopen(request, timeout=60) as response:
                body = response.read()
        text = body.decode('utf-8')
        tables[name] = parse(name, text)
        sources[name] = body
    for name, rows in tables.items():
        output = io.StringIO(newline='')
        writer = csv.writer(output, lineterminator='\n')
        writer.writerow(HEADERS[name])
        writer.writerows(rows)
        for path, body in [(root / 'data' / (name.replace('_', '-') + '.csv'), output.getvalue().encode()),
                           (root / 'archive' / (name + '.txt'), sources[name])]:
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary = path.with_suffix(path.suffix + '.tmp')
            temporary.write_bytes(body)
            os.replace(temporary, path)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--source-dir', type=Path, help='Rebuild from saved NOAA text files without downloading')
    args = cli.parse_args()
    build(args.source_dir)
