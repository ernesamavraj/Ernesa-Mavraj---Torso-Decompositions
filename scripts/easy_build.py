"""Ndertimi i frontit Pareto per instancen 'easy' duke shfrytezuar strukturen:
pemë (257 kulme) + 8 grida k x k (k = 8..15), secili i lidhur me nje ure ne nje qoshe."""
import os
import sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
import networkx as nx
from torso import load_edge_list, out_degrees, front_from_pi, evaluate, greedy_order
from structure import find_grids
from pieces import grid_adj, best_tail, shapes

path = sys.argv[1]
n, adj = load_edge_list(path)
G = nx.Graph(); G.add_nodes_from(range(n))
G.add_edges_from((u, v) for u in range(n) for v in adj[u] if u < v)
grids = find_grids(G)
ingrid = set().union(*[g['nodes'] for g in grids])
tree = sorted(set(range(n)) - ingrid)
tloc = {v: i for i, v in enumerate(tree)}
tsub = [set(tloc[u] for u in adj[v] if u in tloc) for v in tree]
tree_order = [tree[i] for i in greedy_order(tsub, 'degree')]   # gjethe te parat -> width 1

# per cdo grid: harta nga indeksi lokal (i*k+j, me lidhjen ne (0,0)) te kulmi real
for g in grids:
    k = g['k']
    att = next(v for v in g['nodes'] for u in adj[v] if u not in g['nodes'])
    ai, aj = g['coord'][att]
    def f(c, ai=ai, aj=aj, k=k):
        i, j = c
        if ai: i = k - 1 - i
        if aj: j = k - 1 - j
        return i * k + j
    g['loc2v'] = {f(c): v for v, c in g['coord'].items()}
    g['att'] = att

# tabela: per cdo k, te gjitha format me width te sakte (duke perfshire kulmin T te pemes)
def piece_table(k):
    a = grid_adj(k) + [set()]
    T = k * k
    a[0].add(T); a[T].add(0)             # T = kulmi i pemes, i lidhur me qoshen (0,0)
    table = []
    seen = set()
    for name, S in shapes(k):
        key = frozenset(S)
        if key in seen: continue
        seen.add(key)
        orders = best_tail(grid_adj(k), S, tries=2, k=k, all_orders=True)
        cands = []
        for order in orders:
            cands.append(order)
            if 0 in S: cands.append([x for x in order if x != 0] + [0])
        bw = None
        for o in cands:
            pi = [x for x in range(k * k) if x not in S] + o + [T]
            od = out_degrees(a, pi)
            w = max(od[k * k - len(S):]) if S else 0
            if bw is None or w < bw[0]: bw = (w, o)
        table.append((len(S), bw[0], name, bw[1]))
    return table

tables = {}
def best_piece(k, w):
    if k not in tables: tables[k] = piece_table(k)
    c = [t for t in tables[k] if t[1] <= w]
    s = max(c, key=lambda t: t[0])
    return s[0], s[2], s[3]

results = []
W = max(g['k'] for g in grids)
for w in range(1, W + 1):
    keep, tail = set(tree), []
    for g in grids:
        size, name, order = best_piece(g['k'], w)
        verts = [g['loc2v'][x] for x in order]
        # varianti: kulmi i lidhjes ne fund te renditjes se pjeses
        tail.append(verts)
        keep |= set(verts)
    best = None
    for variant in range(2):
        t_order = []
        for verts in tail:
            if variant and verts:
                att = [v for v in verts if any(u in tloc for u in adj[v])]
                verts = [v for v in verts if v not in att] + att
            t_order += verts
        t_order += tree_order
        prefix = [v for v in range(n) if v not in keep]
        pi = prefix + t_order
        t = len(prefix)
        width = front_from_pi(adj, pi)[t]
        if best is None or width < best[0]:
            best = (width, t, pi)
    width, t, pi = best
    assert evaluate(adj, pi + [t]) == (t, width)
    results.append((n - t, width, pi + [t]))
    print(f"cak w={w:2d}: madhesia={n - t:5d}, width real={width}", flush=True)

# piket ekstreme: w=0 -> nje kulm
pi0 = list(range(n)); results.append((1, 0, pi0 + [n - 1]))
# filtro dominimin
results.sort(key=lambda r: (-r[0], r[1]))
front, bw = [], 10**9
for s, w, x in results:
    if w < bw: front.append((s, w, x)); bw = w
print('\nFronti final:', [(s, w) for s, w, _ in front])
json.dump([x for _, _, x in front], open('results/easy_submission.json', 'w'))
