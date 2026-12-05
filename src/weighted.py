"""Renditje eliminimi mbi grafin e tkurrur te binjakeve (HEURISTIK).
Cdo nyje e grafit te tkurrur perfaqeson nje klase binjakesh me peshe = madhesia e klases.
min-degree me peshe: kostoja = sum(peshat e fqinjeve) + pesha - 1
min-fill me peshe:   kostoja = sum(pesha_a * pesha_b) per ciftet jo fqinje te fqinjeve
Renditja e grafit origjinal merret duke zgjeruar cdo klase me radhe."""
import random


def weighted_order(Qadj, wt, rule='fill', seed=0):
    rnd = random.Random(seed)
    g = [set(s) for s in Qadj]
    alive = set(range(len(g)))
    order = []

    def cost(v):
        if rule == 'deg':
            return sum(wt[u] for u in g[v]) + wt[v] - 1
        nb = list(g[v]); c = 0
        for i in range(len(nb)):
            for j in range(i + 1, len(nb)):
                if nb[j] not in g[nb[i]]:
                    c += wt[nb[i]] * wt[nb[j]]
        return c

    sc = {v: cost(v) for v in alive}
    while alive:
        m = min(sc[v] for v in alive)
        v = rnd.choice(sorted(u for u in alive if sc[u] == m))
        nb = g[v]
        for a in nb:
            g[a] |= nb; g[a].discard(a); g[a].discard(v)
        alive.remove(v); g[v] = set(); order.append(v); del sc[v]
        touched = set(nb)
        if rule != 'deg':
            for a in nb:
                touched |= g[a]
        for u in touched & alive:
            sc[u] = cost(u)
    return order
