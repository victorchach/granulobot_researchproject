import csv, sys
from pathlib import Path
base, after = Path(sys.argv[1]), Path(sys.argv[2])
for name in ('bench', 'ring6', 'speed', 'torque'):
    a = list(csv.DictReader((base / f'{name}.csv').open()))
    b = list(csv.DictReader((after / f'{name}.csv').open()))
    cols = [c for c in a[0] if c in b[0]]
    extra = [c for c in b[0] if c not in a[0]]
    diff = max(abs(float(x[c]) - float(y[c])) for x, y in zip(a, b) for c in cols)
    print(name, 'rows', len(a), len(b), 'max abs diff', diff, 'new columns', len(extra))
