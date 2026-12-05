"""Redukton nje skedar zgjidhjesh ne te shumten K zgjidhje, duke zgjedhur
nenbashkesine me hypervolume zyrtar MAKSIMAL (programim dinamik, i sakte).
Skedari i plote ruhet ne results/full/.
Perdorimi: python3 scripts/select_k.py data/hard.gr results/hard_submission.json 20"""
import os, sys, json, shutil
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from torso import load_edge_list, official_fitness, official_score, select_k_optimal

graph, sol, K = sys.argv[1], sys.argv[2], int(sys.argv[3])
n, adj = load_edge_list(graph)
X = json.load(open(sol))
os.makedirs('results/full', exist_ok=True)
full = os.path.join('results/full', os.path.basename(sol).replace('_submission', '_all'))
if len(X) > K or not os.path.exists(full):
    json.dump(X, open(full, 'w'))
X = json.load(open(full))                          # gjithmone nga bashkesia e plote
pts = [official_fitness(adj, x) for x in X]
assert all(w <= 500 for w, _ in pts), 'ekzekuto validate.py --fix me pare'
# vetem pikat jo te dominuara
order = sorted(range(len(X)), key=lambda i: (pts[i][0], pts[i][1]))
nd, best_t = [], n
for i in order:
    if pts[i][1] < best_t:
        nd.append(i); best_t = pts[i][1]
sel = select_k_optimal([pts[i] for i in nd], K, n)
chosen = [nd[i] for i in sel]
chosen.sort(key=lambda i: pts[i][1])
json.dump([X[i] for i in chosen], open(sol, 'w'))
full_score = official_score(pts, n); k_score = official_score([pts[i] for i in chosen], n)
print(f'{sol}: {len(X)} -> {len(chosen)} zgjidhje | pikezimi {full_score:.0f} -> {k_score:.0f} '
      f'(humbje {100 * abs(k_score - full_score) / abs(full_score):.3f}%)')
print('  pikat e zgjedhura (madhesia, width):', [(n - pts[i][1], pts[i][0]) for i in chosen])
