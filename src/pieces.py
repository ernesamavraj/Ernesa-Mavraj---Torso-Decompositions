"""Per nje grid k x k (me kulmin e lidhjes ne (0,0)), gjej per cdo width w
pjesen me te madhe X (forme ne qoshe) dhe nje renditje me width <= w."""
import os
import sys, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from torso import out_degrees, greedy_order

def grid_adj(k):
    idx = lambda i, j: i * k + j
    adj = [set() for _ in range(k * k)]
    for i in range(k):
        for j in range(k):
            if i + 1 < k: adj[idx(i, j)].add(idx(i+1, j)); adj[idx(i+1, j)].add(idx(i, j))
            if j + 1 < k: adj[idx(i, j)].add(idx(i, j+1)); adj[idx(i, j+1)].add(idx(i, j))
    return adj

def torso_graph(adj, keep):
    """Ndertimi i torso(G, keep) me eliminim te kulmeve jashte keep."""
    g = [set(s) for s in adj]
    for v in range(len(adj)):
        if v in keep: continue
        nb = g[v]
        for a in nb:
            g[a] |= nb; g[a].discard(a); g[a].discard(v)
        g[v] = set()
    return g

def structured(keep, k):
    ks = sorted(keep)
    keys = [lambda v: (v // k, v % k), lambda v: (v % k, v // k),
            lambda v: (v // k + v % k, v // k), lambda v: (v // k + v % k, v % k)]
    outs = []
    for f in keys:
        o = sorted(ks, key=f)
        outs += [o, o[::-1]]
    return outs

def best_tail(adj, keep, tries=6, k=None, all_orders=False):
    """Kthen (width, renditje e kulmeve te keep) me te miren nga disa heuristika."""
    keep = set(keep)
    g = torso_graph(adj, keep)
    nodes = sorted(keep); loc = {v: i for i, v in enumerate(nodes)}
    sub = [set(loc[u] for u in g[v] if u in keep) for v in nodes]
    best = None
    cands = [greedy_order(sub, 'degree'), greedy_order(sub, 'fill')]
    cands += [greedy_order(sub, 'degree', seed=s) for s in range(tries)]
    cands += [greedy_order(sub, 'fill', seed=s) for s in range(2)]
    if k:
        cands += [[loc[v] for v in o] for o in structured(keep, k)]
    if all_orders:
        return [[nodes[i] for i in o] for o in cands]
    for o in cands:
        w = max(out_degrees(sub, o)) if o else 0
        if best is None or w < best[0]:
            best = (w, [nodes[i] for i in o])
    return best

def shapes(k):
    """Forma ne qoshen (0,0): drejtkendesha a x b, 'shkallore' i+j<=s-1 te prera,
    dhe forma te rrumbullakosura (i+1/2)^p + (j+1/2)^p <= r^p (p = 1.3, 1.6, 2, 3)."""
    for a in range(1, k + 1):
        for b in range(a, k + 1):
            yield ('rect', a, b), {i * k + j for i in range(a) for j in range(b)}
    for s in range(1, 2 * k):
        for a in range(1, k + 1):
            S = {i * k + j for i in range(min(a, k)) for j in range(k) if i + j <= s - 1}
            yield ('stair', s, a), S
    for p in (1.3, 1.6, 2.0, 3.0):
        for r10 in range(10, 10 * k + 10, 3):
            r = r10 / 10
            S = {i * k + j for i in range(k) for j in range(k) if (i + 0.5) ** p + (j + 0.5) ** p <= r ** p}
            if S:
                yield ('round', p, r), S
