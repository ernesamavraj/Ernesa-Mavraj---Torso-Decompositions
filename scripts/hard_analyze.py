"""Hard: ndan kulmet me shkallë të lartë (> 40) dhe i grupon në klika të plota."""
import sys, pickle
import networkx as nx
G = nx.read_edgelist(sys.argv[1], nodetype=int)
high = {v for v in G if G.degree(v) > 40}
H = G.subgraph(high)
rem, clusters = set(high), []
while rem:
    v = next(iter(rem)); Nv = set(H[v])
    c = {v} | {u for u in Nv & rem if len(Nv & set(H[u])) > 0.6 * len(Nv)}
    clusters.append(c); rem -= c
for c in clusters:
    k = len(c); e = H.subgraph(c).number_of_edges()
    print(f'grup {k} kulme, i plote: {e == k * (k - 1) // 2}')
pickle.dump(clusters, open('work/hard_clusters.pkl', 'wb'))
