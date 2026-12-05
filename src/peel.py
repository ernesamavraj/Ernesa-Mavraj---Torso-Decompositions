"""Kerkim adaptiv i torsove me width te vogel (HEURISTIK).

Ideja: nisemi nga nje bashkesi kulmesh te ndaluara F (jashte torsos).
Ne cdo hap:
  1. X = boundary_closure(V - F, mu)      (bashkesia me kufi te vogel, ekzakt per F, mu te dhena)
  2. renditim torson e X me min-degree dhe gjejme kulmin v me out-degree maksimal
  3. 'bag'-u i tij = {v} + fqinjet e tij te mevonshem; i shtojme ne F nje pjese te tij
Kjo ul hap pas hapi width-in, ndersa min-cut mban kufirin e X te vogel.
Cdo X e vleresuar i shtohet arkivit (me te gjithe frontin e prapashteses se pi-se)."""
import random
from torso import out_degrees, greedy_order
from pieces import torso_graph
from closure import boundary_closure


def tail_order(adj, X, seeds=1):
    g = torso_graph(adj, X)
    nodes = sorted(X); loc = {v: i for i, v in enumerate(nodes)}
    sub = [set(loc[u] for u in g[v] if u in X) for v in nodes]
    best = None
    for s in range(seeds):
        o = greedy_order(sub, 'degree', seed=s if s else None)
        od = out_degrees(sub, o)
        if best is None or max(od) < best[0]:
            best = (max(od), [nodes[i] for i in o], od)
    return best


def peel(adj, arch, F0=(), mu=2.0, frac=0.5, steps=40, seed=0, log=None, X0=None):
    rnd = random.Random(seed)
    n = len(adj)
    F = set(F0)
    for step in range(steps):
        allowed = set(range(n)) - F
        X = boundary_closure(adj, mu, allowed) if X0 is None or step else set(X0) - F
        if len(X) < 2:
            break
        w, order, od = tail_order(adj, X)
        pi = [v for v in range(n) if v not in X] + order
        arch.add_pi(adj, pi)
        if log:
            log(step, len(X), w)
        i = max(range(len(od)), key=od.__getitem__)
        v = order[i]
        later = set(order[i:])
        g_bag = [u for u in later if u in X]
        bag = [v] + [u for u in g_bag if u != v and rnd.random() < frac]
        F |= set(bag)
    return arch
