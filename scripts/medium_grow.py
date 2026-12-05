import os
import sys, pickle
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from torso import *
from pieces import torso_graph
from grow import grow
n, adj = load_edge_list(sys.argv[1])
Pv, Rv, Ov = pickle.load(open('work/med_parts.pkl', 'rb'))
keep = Rv | Ov
g = torso_graph(adj, keep); nodes = sorted(keep); loc = {v: i for i, v in enumerate(nodes)}
sub = [set(loc[u] for u in g[v] if u in keep) for v in nodes]
best = min((greedy_order(sub, 'degree', seed=s) for s in range(4)), key=lambda o: max(out_degrees(sub, o)))
X0 = [nodes[i] for i in best]
pts = grow(adj, X0, log_every=25)
pickle.dump(pts, open('work/med_grow.pkl', 'wb'))
