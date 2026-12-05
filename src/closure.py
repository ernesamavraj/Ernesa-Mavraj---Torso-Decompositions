"""Gjetja e bashkesive me kufi te vogel (vertex boundary) me min-cut.

Per nje parameter mu > 1 gjejme X qe maksimizon  |X| - mu * |dX|,
ku dX = {v ne X qe ka te pakten nje fqinj jashte X}.

Formulimi (maximum weight closure):
  x_v = 1  <=>  v ne X                    pesha (1 - mu)  (negative)
  y_v = 1  <=>  v ne X dhe N[v] ne X       pesha mu        (pozitive)
  kufizimet: y_v = 1  =>  x_u = 1 per cdo u ne N[v]
Atehere sum x - mu*(sum x - sum y) = |X| - mu*|dX|.
Closure me peshe maksimale = ana e burimit ne min-cut (Picard 1976). EKZAKT."""
import networkx as nx
from fractions import Fraction


def boundary_closure(adj, mu, allowed=None):
    """Kthen X (set) qe maksimizon |X| - mu*|dX| ndermjet nenbashkesive te 'allowed'
    (parazgjedhje: te gjitha kulmet). Kulmet jashte 'allowed' nuk mund te jene ne X."""
    n = len(adj)
    allowed = set(range(n)) if allowed is None else set(allowed)
    f = Fraction(mu).limit_denominator(1000)
    p, q = f.numerator, f.denominator          # mu = p/q, peshat shumezohen me q
    wx, wy = q - p, p                          # (1 - mu)*q  dhe  mu*q
    G = nx.DiGraph()
    G.add_node('s'); G.add_node('t')
    INF = 10 ** 12
    for v in allowed:
        if wx < 0:
            G.add_edge(('x', v), 't', capacity=-wx)      # pesha negative -> drejt gropes
        elif wx > 0:
            G.add_edge('s', ('x', v), capacity=wx)       # mu < 1: pesha pozitive -> nga burimi
        if all(u in allowed for u in adj[v]):
            G.add_edge('s', ('y', v), capacity=wy)       # pesha pozitive -> nga burimi
            G.add_edge(('y', v), ('x', v), capacity=INF)
            for u in adj[v]:
                G.add_edge(('y', v), ('x', u), capacity=INF)
    if G.out_degree('s') == 0:
        return set()
    _, (S, _) = nx.minimum_cut(G, 's', 't')
    return {node[1] for node in S if isinstance(node, tuple) and node[0] == 'x'}


def boundary(adj, X):
    return {v for v in X if any(u not in X for u in adj[v])}
