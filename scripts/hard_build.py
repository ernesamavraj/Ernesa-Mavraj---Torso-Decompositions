"""Hard: 3 klika (K300, K400, K500) + pjese e rralle. Kulmet 'e brendshme' te nje klike
(pa fqinje jashte saj) jane simplicial: heqja e tyre nuk shton asnje brinje ne torso.
Heqim gjithmone nje kulm te brendshem nga klika me e madhe aktuale -> fronti optimal
per width >= (madhesia e pjeses se klikave qe prek boten e jashtme)."""
import os
import sys, pickle, json, time, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from torso import *
from cliques import interior_removal_order, clique_upper_bound
n, adj = load_edge_list(sys.argv[1])
cl = pickle.load(open('work/hard_clusters.pkl', 'rb'))
prefix = interior_removal_order(adj, cl)
P = set(prefix)
Xmin = [v for v in range(n) if v not in P]
loc = {v: i for i, v in enumerate(Xmin)}
sub = [set(loc[u] for u in adj[v] if u not in P) for v in Xmin]
best = None
for s in range(6):
    o = greedy_order(sub, 'degree', seed=s if s else None)
    w = max(out_degrees(sub, o))
    if best is None or w < best[0]: best = (w, o)
print('width e torsos minimale:', best[0])
pi = prefix + [Xmin[i] for i in best[1]]
w = front_from_pi(adj, pi)
arch = ParetoArchive(n); arch.add_pi(adj, pi)
fr = arch.front()
sols = [p + [t] for t, _, p in fr]
for x, (t, ww, _) in zip(sols, fr): assert evaluate(adj, x) == (t, ww)
# kufiri i siperm teorik (argumenti i klikes): |X| <= n - sum max(0, |K| - (w+1))
def ub(w): return clique_upper_bound(n, [len(c) for c in cl], w)
gap = [(n - t, ww, ub(ww)) for t, ww, _ in fr if ww >= best[0]]
print('pika (madhesia, width, kufiri teorik):', gap[::40] + gap[-3:])
json.dump(sols, open('results/hard_submission.json', 'w'))
print(len(sols), 'zgjidhje; HV', arch.hypervolume())
