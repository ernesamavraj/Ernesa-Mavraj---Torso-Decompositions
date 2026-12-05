import os
import sys, pickle, json, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from torso import *
from pieces import torso_graph
n, adj = load_edge_list(sys.argv[1])
Pv, Rv, Ov = pickle.load(open('work/med_parts.pkl', 'rb'))
arch = ParetoArchive(n)
for r in ('degree',):
    for s in range(3): arch.add_pi(adj, greedy_order(adj, r, seed=s))
print('baseline', [(n - t, w) for t, w, _ in arch.front()][:6])

def add_keep(keep, label, seeds=4):
    keep = set(keep)
    g = torso_graph(adj, keep)
    nodes = sorted(keep); loc = {v: i for i, v in enumerate(nodes)}
    sub = [set(loc[u] for u in g[v] if u in keep) for v in nodes]
    prefix = [v for v in range(n) if v not in keep]
    best = None
    for s in range(seeds):
        o = greedy_order(sub, 'degree', seed=s)
        pi = prefix + [nodes[i] for i in o]
        arch.add_pi(adj, pi)
        w = front_from_pi(adj, pi)[len(prefix)]
        best = w if best is None else min(best, w)
    print(f'{label}: madhesia {len(keep)}, width {best}', flush=True)

add_keep(Rv | Ov, 'R+O')
add_keep(Rv, 'R')
add_keep(Pv, 'P')
add_keep(Pv | Ov, 'P+O')
print('HV', arch.hypervolume())
print([(n - t, w) for t, w, _ in arch.front()])
pickle.dump(arch.best, open('work/med_arch.pkl', 'wb'))
