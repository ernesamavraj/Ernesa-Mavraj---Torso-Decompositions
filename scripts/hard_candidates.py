import os
import sys, pickle, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from torso import *
from pieces import torso_graph
n, adj = load_edge_list(sys.argv[1])
cl = pickle.load(open('work/hard_clusters.pkl', 'rb'))   # [K300, K400, K500]
core = set().union(*cl); low = set(range(n)) - core
touch = [set(v for v in c if any(u not in c for u in adj[v])) for c in cl]
res = []
def test(keep, label):
    keep = set(keep)
    g = torso_graph(adj, keep); nodes = sorted(keep); loc = {v: i for i, v in enumerate(nodes)}
    sub = [set(loc[u] for u in g[v] if u in keep) for v in nodes]
    best = min((greedy_order(sub, 'degree', seed=s) for s in range(3)), key=lambda o: max(out_degrees(sub, o)))
    w = max(out_degrees(sub, best))
    pi = [v for v in range(n) if v not in keep] + [nodes[i] for i in best]
    res.append(pi); print(f'{label}: madhesia {len(keep)}, width {w}', flush=True)
for i, name in enumerate(['K300', 'K400', 'K500']):
    others = set().union(*[touch[j] for j in range(3) if j != i])
    test(low | others, f'pa {name}')
    test(low | touch[i], f'vetem {name} + pjesa e rralle')
test(low, 'vetem pjesa e rralle')
test(low | touch[2], 'rralle + K500 (prekese)')
pickle.dump(res, open('work/hard_cands.pkl', 'wb'))
