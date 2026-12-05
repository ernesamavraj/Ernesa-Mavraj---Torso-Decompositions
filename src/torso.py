"""
SpOC 3 - Torso Decompositions
Zgjidhje: heuristika (min-degree, min-fill) + Simulated Annealing mbi permutacionin pi.

Ideja kryesore:
  Per nje permutacion pi te fiksuar, "completion" (shtimi i brinjeve fill-in)
  NUK varet nga t. Prandaj, nese llogarisim out-degree(v) = numri i fqinjeve
  te mevonshem te v pas completion, atehere:
        width(pi, t) = max_{i >= t} outdeg(pi[i])
  pra nje pi i vetem jep TE GJITHE frontin (t = 0..n-1) me nje "suffix max".

Formati i zgjidhjes: x = pi + [t]  (pi = permutacion i 0..n-1, t ne {0..n-1}).
Objektivat (minimizim): f1 = t  (ekuivalent me maksimizimin e madhesise n - t),
                         f2 = width.
"""
import random
import math
import sys
import json
from collections import defaultdict


# ---------------------------------------------------------------- grafi
def load_edge_list(path):
    """Lexon nje graf si liste brinjesh 'u v' (nje per rresht). Kulmet 0..n-1."""
    """
    Pranon edhe formatin PACE .gr: rreshti 'p tw n m', komente 'c ...',
    brinjet 'u v' me kulme 1..n (konvertohen ne 0..n-1).
    """
    edges = []
    n = 0
    header_n = None
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith(('#', '%', 'c')):
                continue
            parts = line.split()
            if parts[0] == 'p':
                header_n = int(parts[2])
                continue
            u, v = map(int, parts[:2])
            edges.append((u, v))
    if not edges:
        return header_n or 0, build_adj(header_n or 0, [])
    lo = min(min(e) for e in edges)
    hi = max(max(e) for e in edges)
    shift = 1 if (header_n is not None and lo >= 1 and hi == header_n) else 0
    edges = [(u - shift, v - shift) for u, v in edges if u != v]
    n = header_n if header_n is not None else hi + 1
    return n, build_adj(n, edges)


def build_adj(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        if u != v:
            adj[u].add(v)
            adj[v].add(u)
    return adj


def random_graph(n, p, seed=0):
    rnd = random.Random(seed)
    edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rnd.random() < p]
    return build_adj(n, edges)


# ---------------------------------------------------------------- vleresimi
def out_degrees(adj, pi):
    """
    Llogarit out-degree te cdo pozicioni pas 'completion' sipas pi.
    Algoritem i tipit elimination-tree: bashkesia e fqinjeve te mevonshem
    te v i kalohet vetem 'prindit' (fqinji i pare i mevonshem). Kompleksiteti
    ~ O(n + fill), shume me i shpejte se ndertimi i klikave.
    """
    n = len(pi)
    pos = [0] * n
    for i, v in enumerate(pi):
        pos[v] = i
    inherited = [None] * n        # bashkesite e trasheguara nga femijet
    outdeg = [0] * n              # sipas pozicionit
    for i, v in enumerate(pi):
        H = {u for u in adj[v] if pos[u] > i}
        if inherited[v] is not None:
            H |= inherited[v]
            inherited[v] = None
        outdeg[i] = len(H)
        if H:
            parent = min(H, key=pos.__getitem__)
            H.discard(parent)
            if H:
                if inherited[parent] is None:
                    inherited[parent] = H
                else:
                    inherited[parent] |= H
    return outdeg


def front_from_pi(adj, pi):
    """Kthen listen w[t] = width per cdo t (suffix max i out-degree)."""
    od = out_degrees(adj, pi)
    n = len(pi)
    w = [0] * n
    m = 0
    for i in range(n - 1, -1, -1):
        m = max(m, od[i])
        w[i] = m
    return w


def evaluate(adj, x):
    """x = pi + [t] -> (t, width).  Kontrollon edhe vlefshmerine."""
    pi, t = list(x[:-1]), int(x[-1])
    n = len(adj)
    assert sorted(pi) == list(range(n)), "pi nuk eshte permutacion"
    assert 0 <= t < n, "t jashte kufijve"
    return t, front_from_pi(adj, pi)[t]


def score(w):
    """
    Hypervolume i frontit (t, w[t]) me pike reference (n, n):
    HV = sum_t (n - w[t]). Maksimizimi i HV = minimizimi i sum(w).
    """
    n = len(w)
    return sum(n - x for x in w)


# ---------------------------------------------------------------- heuristikat
def greedy_order(adj, rule="degree", seed=None):
    """
    Renditje eliminimi (pi) me heuristiken min-degree ose min-fill.
    Keto japin treewidth te vogel per t=0; per t te medhenj fronti merret
    falas nga suffix-max.
    """
    rnd = random.Random(seed)
    n = len(adj)
    g = [set(s) for s in adj]
    alive = set(range(n))
    order = []

    def fill(v):
        nb = list(g[v])
        c = 0
        for i in range(len(nb)):
            gi = g[nb[i]]
            for j in range(i + 1, len(nb)):
                if nb[j] not in gi:
                    c += 1
        return c

    while alive:
        if rule == "degree":
            best = min(len(g[v]) for v in alive)
            cand = [v for v in alive if len(g[v]) == best]
        else:  # min-fill (me e ngadalshme, me cilesi me te mire)
            sc = {v: fill(v) for v in alive}
            best = min(sc.values())
            cand = [v for v in alive if sc[v] == best]
        v = rnd.choice(cand) if seed is not None else cand[0]
        nb = g[v]
        for a in nb:
            g[a] |= nb
            g[a].discard(a)
            g[a].discard(v)
        alive.remove(v)
        g[v] = set()
        order.append(v)
    return order


# ---------------------------------------------------------------- Simulated Annealing
def simulated_annealing(adj, pi, iters=20000, T0=2.0, seed=0, verbose=False):
    """
    Levizje: (a) insert - zhvendos nje kulm ne pozicion tjeter,
             (b) swap   - nderron dy kulme.
    Objektivi: minimizo sum(w[t]) (= maksimizo hypervolume-n e frontit).
    Levizja e "zgjuar": me probabilitet 0.5 zgjedhim kulmin qe shkakton
    width-in maksimal te nje pozicioni dhe e zhvendosim me perpara.
    """
    rnd = random.Random(seed)
    n = len(pi)
    cur = list(pi)
    w = front_from_pi(adj, cur)
    cur_cost = sum(w)
    best, best_cost = list(cur), cur_cost
    for it in range(iters):
        T = T0 * (1 - it / iters) + 1e-3
        new = list(cur)
        if rnd.random() < 0.5:
            od = out_degrees(adj, new)
            # pozicion me out-degree te larte (tournament)
            i = max(rnd.sample(range(n), min(5, n)), key=od.__getitem__)
            j = rnd.randrange(0, i + 1)
            v = new.pop(i)
            new.insert(j, v)
        elif rnd.random() < 0.5:
            i, j = rnd.randrange(n), rnd.randrange(n)
            v = new.pop(i)
            new.insert(j, v)
        else:
            i, j = rnd.randrange(n), rnd.randrange(n)
            new[i], new[j] = new[j], new[i]
        c = sum(front_from_pi(adj, new))
        if c <= cur_cost or rnd.random() < math.exp((cur_cost - c) / T):
            cur, cur_cost = new, c
            if c < best_cost:
                best, best_cost = list(new), c
                if verbose:
                    print(f"  iter {it}: sum(w) = {c}")
    return best


# ---------------------------------------------------------------- arkivi Pareto
class ParetoArchive:
    """Ruan per cdo t zgjidhjen me width me te vogel, pastaj filtron dominimin."""

    def __init__(self, n):
        self.n = n
        self.best = {}  # t -> (width, pi)

    def add_pi(self, adj, pi):
        w = front_from_pi(adj, pi)
        for t, wt in enumerate(w):
            if t not in self.best or wt < self.best[t][0]:
                self.best[t] = (wt, list(pi))

    def front(self):
        """Pikat jo-te-dominuara (t, w, pi), te renditura sipas t."""
        pts = sorted((t, w, pi) for t, (w, pi) in self.best.items())
        res, bw = [], math.inf
        for t, w, pi in pts:
            if w < bw:           # t me i vogel me width me te vogel => jo e dominuar
                res.append((t, w, pi))
                bw = w
        return res

    def hypervolume(self, ref=None):
        pts = self.front()
        rt, rw = ref if ref else (self.n, self.n)
        hv = 0
        for k, (t, w, _) in enumerate(pts):
            t_next = pts[k + 1][0] if k + 1 < len(pts) else rt
            hv += (t_next - t) * (rw - w)
        return hv


def select_k(front, k, ref):
    """Nese platforma lejon vetem k zgjidhje: zgjedh ne menyre greedy ato me kontribut HV me te madh."""
    chosen = []
    rest = list(front)

    def hv(pts):
        pts = sorted(pts)
        s = 0
        for i, (t, w, _) in enumerate(pts):
            tn = pts[i + 1][0] if i + 1 < len(pts) else ref[0]
            s += (tn - t) * (ref[1] - w)
        return s

    while rest and len(chosen) < k:
        b = max(rest, key=lambda p: hv(chosen + [p]))
        chosen.append(b)
        rest.remove(b)
    return sorted(chosen)


# ---------------------------------------------------------------- main
def solve(adj, sa_iters=5000, restarts=3, verbose=True):
    n = len(adj)
    arch = ParetoArchive(n)
    starts = [greedy_order(adj, "degree"), greedy_order(adj, "fill")]
    starts += [greedy_order(adj, "degree", seed=s) for s in range(restarts)]
    for k, p in enumerate(starts):
        arch.add_pi(adj, p)
        if verbose:
            print(f"start {k}: sum(w)={sum(front_from_pi(adj, p))}, HV arkivi={arch.hypervolume()}")
    best_start = min(starts, key=lambda p: sum(front_from_pi(adj, p)))
    for r in range(restarts):
        p = simulated_annealing(adj, best_start, iters=sa_iters, seed=r)
        arch.add_pi(adj, p)
        if verbose:
            print(f"SA {r}: sum(w)={sum(front_from_pi(adj, p))}, HV arkivi={arch.hypervolume()}")
    return arch


if __name__ == "__main__":
    if len(sys.argv) > 1:
        n, adj = load_edge_list(sys.argv[1])
    else:
        n = 60
        adj = random_graph(n, 0.08, seed=1)
        print(f"Graf testues i rastit: n={n}, m={sum(map(len, adj)) // 2}")
    arch = solve(adj, sa_iters=3000)
    fr = arch.front()
    print("\nFronti Pareto (madhesia e torsos = n - t, width):")
    for t, w, _ in fr:
        print(f"  size={n - t:4d}  width={w}")
    # verifikim i pavarur i cdo zgjidhjeje
    sols = [pi + [t] for t, _, pi in fr]
    for x, (t, w, _) in zip(sols, fr):
        assert evaluate(adj, x) == (t, w)
    with open("submission.json", "w") as f:
        json.dump(sols, f)
    print(f"\n{len(sols)} zgjidhje u ruajten ne submission.json (format: pi + [t])")


# ---------------------------------------------------------------- perputhja me vleresuesin zyrtar
def official_fitness(adj, x, max_tw=500):
    """Riprodhon graph_torso_udp.fitness te ESA-s (pa torch):
    kthen [width, t]. Nese π ka perseritje -> [max_tw+1, n].
    Nese NE CILINDO HAP (edhe para t) nje kulm ka me shume se max_tw fqinje
    te mbetur, vleresimi nderpritet dhe width = max_tw + 1."""
    n = len(adj)
    pi, t = [int(v) for v in x[:-1]], int(x[-1])
    if len(set(pi)) != len(pi):
        return [max_tw + 1, n]
    od = out_degrees(adj, pi)
    width = 0
    for step, d in enumerate(od):
        if step >= t and d > width:
            width = d
        if d > max_tw:
            return [max_tw + 1, t]
    return [width, t]


def official_score(points, n):
    """combine_scores i ESA-s: -HV i pikave (width, t) me reference (n, n).
    HV 2D llogaritet ketu pa pygmo (vetem pikat jo te dominuara kontribuojne)."""
    pts = sorted(set((float(w), float(t)) for w, t in points if w < n and t < n))
    # llogaritje e drejtperdrejte me shirita sipas width
    front = []
    best_t = float(n)
    for w, t in pts:
        if t < best_t:
            front.append((w, t)); best_t = t
    hv = 0.0
    for i, (w, t) in enumerate(front):
        w_next = front[i + 1][0] if i + 1 < len(front) else n
        hv += (w_next - w) * (n - t)
    return -hv


def reorder_prefix(adj, pi, t, max_tw=500):
    """Rendit kulmet e hequra (pi[:t]) me min-degree brenda prefiksit.
    Torsoja dhe width-i pas t NUK ndryshojne (Lema 2), por shkallet ne prefiks
    ulen, qe vleresuesi zyrtar te mos e nderprese llogaritjen (> max_tw)."""
    prefix = list(pi[:t]); P = set(prefix)
    g = [set(s) for s in adj]
    order = []
    import heapq
    heap = [(len(g[v]), v) for v in prefix]; heapq.heapify(heap)
    alive = set(prefix)
    while heap:
        d, v = heapq.heappop(heap)
        if v not in alive or d != len(g[v]):
            continue
        nb = g[v]
        for a in nb:
            g[a] |= nb; g[a].discard(a); g[a].discard(v)
        alive.discard(v); g[v] = set(); order.append(v)
        for a in nb:
            if a in alive: heapq.heappush(heap, (len(g[a]), a))
    return order + list(pi[t:])


def select_k_optimal(points, k, n):
    """Zgjedh SAKTESISHT k pikat (ose me pak) qe maksimizojne HV me reference (n, n).
    points: lista (width, t) e pikave jo te dominuara. Kthen indekset e zgjedhura.
    Programim dinamik: renditim sipas t-se rritese (width zbritese). Nese i
    eshte pika e zgjedhur me t me te vogel, pjesa e saj e HV-se eshte
    (t_j - t_i) * (n - w_i), ku j eshte pika e radhes e zgjedhur (ose n ne fund).
        f(i, 1) = (n - t_i)(n - w_i)
        f(i, c) = max( f(i, 1), max_{j > i} (t_j - t_i)(n - w_i) + f(j, c - 1) )
    Pergjigja = max_i f(i, k). Koha O(k * F^2), hapesira O(k * F)."""
    idx = sorted(range(len(points)), key=lambda i: points[i][1])
    P = [points[i] for i in idx]
    F = len(P)
    if F <= k:
        return idx
    f = [[0.0] * F for _ in range(k + 1)]
    nxt = [[-1] * F for _ in range(k + 1)]
    for i in range(F):
        w, t = P[i]
        f[1][i] = (n - t) * (n - w)
    for c in range(2, k + 1):
        for i in range(F):
            w, t = P[i]
            best, arg = f[1][i], -1
            for j in range(i + 1, F):
                v = (P[j][1] - t) * (n - w) + f[c - 1][j]
                if v > best:
                    best, arg = v, j
            f[c][i], nxt[c][i] = best, arg
    i = max(range(F), key=lambda i: f[k][i])
    chosen, c = [], k
    while i != -1 and c >= 1:
        chosen.append(idx[i])
        i = nxt[c][i]
        c -= 1
    return chosen
