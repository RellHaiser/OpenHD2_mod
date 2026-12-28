"""check_parts.py TEXT.sculta : runs every part of a Script text on its own and lists all that fail, instead of stopping at the first one."""
import os, re, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sculta as SC
L = open(sys.argv[1], encoding='utf-8').read().split('\n'); G, g = [], []
for l in L[1:]:
    if not l.strip(): continue
    g.append(l)
    if not l.startswith('_t'): G.append((l.split(' =')[0], g)); g = []
d = tempfile.mkdtemp()
def one(i): n, q = G[i]; r, o = SC.run('\n'.join([L[0]] + q) + '\n', os.path.join(d, '%d.glb' % i)); return n, r, o
with ThreadPoolExecutor(8) as ex: R = list(ex.map(one, range(len(G))))
for n, r, o in R:
    if r: print(n, '|', re.sub(r'\s+', ' ', o)[:230])
print(len(G), 'parts,', sum(1 for x in R if x[1]), 'bad')
