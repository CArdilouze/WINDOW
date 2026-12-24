"""Check the intervals quoted in article.tex against the result files.

Every "value [low, high]" of the text must exist, with the same three numbers, in a result
file or in the data of figures 3 and 6 (or be listed in OTHER, with its source). The sources
are printed: check that they are the right season, region and system. Numbers quoted without
an interval are not checked.

Usage: verifier_chiffres.py
"""
import glob
import re

import numpy as np

ROOT = '/home/tow/WINDOW/'
OTHER = {(0.30, 0.20, 0.39): '/perm/tow/TEST_C2/c2_0.txt', (0.05, -0.05, 0.14): '/perm/tow/TEST_C2/c2_0.txt'}
NUMBER = r'([+-]?\d+\.\d+)'

# --- Known triplets: {(value, low, high): sources}
known = {}
for path in sorted(glob.glob(ROOT + 'DATA/ARTICLE/RESULTATS/*.txt')):
    with open(path) as f:
        for line in f:
            for m in re.finditer(NUMBER + r'\s*\[' + NUMBER + r'\s+' + NUMBER + r'\]', line):
                source = path.split('/')[-1] + ' (' + ' '.join(line.split())[:28] + ')'
                known.setdefault(tuple(float(x) for x in m.groups()), []).append(source)
for figure in (3, 6):
    with np.load(f'{ROOT}DATA/ARTICLE/fig{figure}.npz') as z:
        for name in z:
            if z[name].shape[-1:] == (3,):
                for row in np.atleast_2d(z[name]):
                    known.setdefault(tuple(np.round(row.astype(float), 2) + 0.), []).append(f'fig{figure}.npz {name}')

# --- Triplets of the text
with open(ROOT + 'ARTICLE/article.tex') as f:
    text = f.read().replace('$-$', '-')
missing = total = 0
for m in re.finditer(NUMBER + r' \[' + NUMBER + ', ' + NUMBER + r'\]', text):
    triplet = tuple(float(x) for x in m.groups())
    sources = known.get(triplet) or ([OTHER[triplet]] if triplet in OTHER else [])
    total += 1
    missing += not sources
    print(f'{m.group(0):24s}', ' | '.join(sources[:3]) or '*** ABSENT ***')
print(f'{total} intervalles, {missing} absents')
