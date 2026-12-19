"""Verify a local replay against the published summary and regenerate the comparison."""
import hashlib
import csv
import json
import math
import sys
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent
TABLE = ROOT / "summary.csv"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def extract(path):
    with path.open() as f:
        records = list(csv.DictReader(f))
    groups = {}
    for r in records:
        key = int(r['return_period']), float(r['cutoff']), r['subset']
        length, overlap = float(r['road_km']), float(r['overlap_km'])
        require(0 <= overlap <= length and math.isclose(100*overlap/length, float(r['overlap_percent'])), 'Length check')
        groups.setdefault(key,{})[r['layer']] = overlap
    require(len(records) == 144 and len(groups) == 48, 'Incomplete grid')
    for g in groups.values():
        require(g['pc'] < g['rcp26'] < g['rcp85'], 'Scenario ordering changed')
    g = groups[100,0,'major']
    return [('Historical',g['pc']), ('SSP1-2.6',g['rcp26']), ('SSP5-8.5',g['rcp85'])]


MEASURE = 'Lokoja | Major roads intersecting positive GIRI cells, 100-year layer (km)'


def render(rows):
    height = len(rows)*41 + 82
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {height}" width="860" height="{height}" role="img">',
           f'<title>{escape(MEASURE)}</title>',
           '<rect width="100%" height="100%" rx="10" fill="#f2f7fa"/>',
           '<g font-family="Arial, sans-serif" fill="#10304b" font-size="16">',
           f'<text x="22" y="34" font-size="18" font-weight="bold">{escape(MEASURE)}</text>']
    scale = 486 / max(value for _, value in rows)
    for i, (label, value) in enumerate(rows):
        y = 60 + 41*i
        color = '#146c73' if i%2 == 0 else '#265487'
        svg += [f'<text x="22" y="{y+16}">{escape(label)}</text>',
                f'<rect x="262" y="{y}" width="{scale*value:.3f}" height="21" rx="3" fill="{color}"/>',
                f'<text x="831" y="{y+16}" text-anchor="end" font-weight="bold">{value:.2f}</text>']
    return '\n'.join(svg+['</g></svg>',''])


if __name__ == '__main__':
    require(hashlib.sha256(TABLE.read_bytes()).hexdigest() == "f1164a02bf0e1f349ae7554eccc93ee1daceac1efe064a652d5b2873e88c0419", "Summary checksum mismatch")
    with TABLE.open() as f:
        rows = [(x['comparison'], float(x['value'])) for x in csv.DictReader(f)]
    require(len(dict(rows)) == len(rows) and all(math.isfinite(v) and v >= 0 for _,v in rows), 'Invalid table')
    if len(sys.argv) > 1:
        actual = extract(Path(sys.argv[1]))
        require(len(rows) == len(actual), 'Different number of rows')
        for (key, n), (name, val) in zip(rows, actual):
            require(key == name and math.isclose(n, val, abs_tol=1e-7), key)
        print('Replay agrees with the reference summary')
    (ROOT/'comparison.svg').write_text(render(rows), encoding='utf8')
