"""Analiza e strukturës së 'medium': binjakët e vërtetë (N[u] = N[v]) bashkohen në një
graf-herës Q; pastaj Q ndahet në pjesën me shkallë të ulët P dhe pjesën e dendur R."""
import sys, pickle, collections
import networkx as nx
G = nx.read_edgelist(sys.argv[1], nodetype=int)
cls = collections.defaultdict(list)
for v in G: cls[frozenset(list(G[v]) + [v])].append(v)
cls = list(cls.values()); rep = {v: i for i, c in enumerate(cls) for v in c}
Q = nx.Graph(); Q.add_nodes_from(range(len(cls)))
Q.add_edges_from((rep[a], rep[b]) for a, b in G.edges() if rep[a] != rep[b])
d = dict(Q.degree()); low = {v for v in Q if d[v] <= 22}; high = set(Q) - low
P = max(nx.connected_components(Q.subgraph(low)), key=len)
Pv = {x for c in P for x in cls[c]}; Rv = {x for c in high for x in cls[c]}; Ov = set(G) - Pv - Rv
print(f'klasa binjakesh: {len(cls)}, |P|={len(Pv)}, |R|={len(Rv)}, |O|={len(Ov)}')
pickle.dump((cls, Q), open('work/med_q.pkl', 'wb')); pickle.dump((Pv, Rv, Ov), open('work/med_parts.pkl', 'wb'))
