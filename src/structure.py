import os
import sys, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import networkx as nx
from torso import load_edge_list, out_degrees

def find_grids(G):
    """Gjen blloqet biconnected qe jane grida k x k dhe u jep koordinata (i, j)."""
    grids = []
    for b in nx.biconnected_components(G):
        if len(b) <= 2:
            continue
        H = G.subgraph(b)
        k = int(round(len(b) ** 0.5))
        assert k * k == len(b) and H.number_of_edges() == 2 * k * (k - 1), "blloku nuk eshte grid"
        corners = [v for v in H if H.degree(v) == 2]
        c0 = corners[0]
        d0 = nx.single_source_shortest_path_length(H, c0)
        c1 = next(c for c in corners if d0[c] == k - 1)
        d1 = nx.single_source_shortest_path_length(H, c1)
        coord = {}
        for v in H:
            i = (d0[v] + d1[v] - (k - 1)) // 2
            j = (d0[v] - d1[v] + (k - 1)) // 2
            coord[v] = (i, j)
        assert len(set(coord.values())) == len(b)
        grids.append({'k': k, 'nodes': set(b), 'coord': coord})
    grids.sort(key=lambda g: g['k'])
    return grids

if __name__ == '__main__':
    G = nx.read_edgelist(sys.argv[1], nodetype=int)
    grids = find_grids(G)
    ingrid = set().union(*[g['nodes'] for g in grids])
    for g in grids:
        att = [(v, g['coord'][v]) for v in g['nodes'] for u in G[v] if u not in g['nodes']]
        print(f"grid {g['k']}x{g['k']}: lidhjet me jashte {att}")
    print('kulme jashte gridave:', G.number_of_nodes() - len(ingrid))
    T = G.subgraph(set(G) - ingrid)
    print('pjesa tjeter eshte pyll:', nx.is_forest(T), 'komponente:', nx.number_connected_components(T))
