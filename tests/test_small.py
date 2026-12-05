"""Teste me grafe te vogla. Shumica e vlerave te pritura mund te llogariten me dore
(shih dokumentacionin, seksioni 5). Ekzekutimi:  python3 -m unittest -v tests/test_small.py"""
import os, sys, itertools, random, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from torso import (build_adj, out_degrees, front_from_pi, evaluate, score,
                   greedy_order, ParetoArchive, random_graph)
from pieces import torso_graph, grid_adj
from cliques import interior_vertices, interior_removal_order, clique_upper_bound
from grow import grow
from torso import official_fitness, official_score, reorder_prefix, select_k_optimal
from closure import boundary_closure, boundary
from weighted import weighted_order
import numpy as np


# ---------- funksione ndihmese "brute force" (sipas perkufizimit, pa optimizim) ----------
def torso_by_definition(adj, X):
    """{u,v} eshte brinje e torsos <=> ekziston rruge u..v me kulme te brendshme jashte X."""
    X = set(X); E = set()
    for u in X:
        seen = {u}; stack = [u]
        while stack:
            a = stack.pop()
            for b in adj[a]:
                if b in X:
                    if b != u: E.add(frozenset((u, b)))
                elif b not in seen:
                    seen.add(b); stack.append(b)
    return E

def completion_brute(adj, pi):
    """Completion sipas pershkrimit: per cdo kulm sipas pi, fqinjet e mevonshem behen klike."""
    pos = {v: i for i, v in enumerate(pi)}
    g = [set(s) for s in adj]; od = []
    for i, v in enumerate(pi):
        H = [u for u in g[v] if pos[u] > i]
        od.append(len(H))
        for a in H:
            for b in H:
                if a != b: g[a].add(b)
    return od

def exact_front(adj):
    """Fronti Pareto i sakte me kerkim te plote (vetem per n <= 7)."""
    n = len(adj); best = {}
    for size in range(1, n + 1):
        bw = None
        for X in itertools.combinations(range(n), size):
            prefix = [v for v in range(n) if v not in X]
            for order in itertools.permutations(X):
                w = max(completion_brute(adj, prefix + list(order))[len(prefix):])
                if bw is None or w < bw: bw = w
        best[size] = bw
    front, bw = [], None
    for size in range(n, 0, -1):
        if bw is None or best[size] < bw:
            front.append((size, best[size])); bw = best[size]
    return front


class TestOutDegrees(unittest.TestCase):
    def test_path_P4(self):
        # 0-1-2-3, pi = (1,2,0,3): llogaritja me dore jep [2,2,1,0]
        adj = build_adj(4, [(0, 1), (1, 2), (2, 3)])
        self.assertEqual(out_degrees(adj, [1, 2, 0, 3]), [2, 2, 1, 0])
        self.assertEqual(front_from_pi(adj, [1, 2, 0, 3]), [2, 2, 1, 0])
        self.assertEqual(evaluate(adj, [1, 2, 0, 3, 2]), (2, 1))   # torso {0,3} me brinjen 0-3

    def test_star(self):
        adj = build_adj(5, [(0, i) for i in range(1, 5)])
        # qendra e para: gjethet behen K4 -> width 3 per t = 1
        self.assertEqual(evaluate(adj, [0, 1, 2, 3, 4, 1]), (1, 3))
        # gjethet te parat: secila ka vetem qendren me vone -> width 1 (pema ka treewidth 1)
        self.assertEqual(evaluate(adj, [1, 2, 3, 4, 0, 0]), (0, 1))

    def test_K4_and_C5(self):
        K4 = build_adj(4, [(a, b) for a in range(4) for b in range(a + 1, 4)])
        for pi in itertools.permutations(range(4)):
            self.assertEqual(evaluate(K4, list(pi) + [0]), (0, 3))
        C5 = build_adj(5, [(i, (i + 1) % 5) for i in range(5)])
        self.assertEqual(out_degrees(C5, [0, 1, 2, 3, 4]), [2, 2, 2, 1, 0])

    def test_random_against_brute_force(self):
        rnd = random.Random(1)
        for s in range(300):
            n = rnd.randint(1, 18)
            adj = random_graph(n, rnd.random() * 0.6, seed=s)
            pi = list(range(n)); rnd.shuffle(pi)
            self.assertEqual(out_degrees(adj, pi), completion_brute(adj, pi))

    def test_front_is_non_increasing(self):
        adj = random_graph(30, 0.2, seed=3)
        w = front_from_pi(adj, list(range(30)))
        self.assertTrue(all(w[i] >= w[i + 1] for i in range(29)))


class TestTorso(unittest.TestCase):
    def test_torso_graph_matches_definition(self):
        rnd = random.Random(2)
        for s in range(200):
            n = rnd.randint(2, 12)
            adj = random_graph(n, rnd.random() * 0.5, seed=100 + s)
            X = set(rnd.sample(range(n), rnd.randint(1, n)))
            g = torso_graph(adj, X)
            E = {frozenset((u, v)) for u in X for v in g[u] if v in X}
            self.assertEqual(E, torso_by_definition(adj, X))

    def test_completion_restricted_to_X_contains_torso(self):
        # brinjet e completion-it brenda X pas eliminimit te prefiksit = brinjet e torsos
        adj = build_adj(4, [(0, 1), (1, 2), (2, 3)])
        self.assertEqual(torso_by_definition(adj, {0, 3}), {frozenset((0, 3))})


class TestExactFronts(unittest.TestCase):
    def test_C5_exact(self):
        C5 = build_adj(5, [(i, (i + 1) % 5) for i in range(5)])
        self.assertEqual(exact_front(C5), [(5, 2), (2, 1), (1, 0)])

    def test_grid_2x3_treewidth_2(self):
        adj = grid_adj(2)
        self.assertEqual(exact_front(adj)[0], (4, 2))     # C4 = rrjeti 2x2
        g23 = build_adj(6, [(0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4), (2, 5)])
        self.assertEqual(exact_front(g23)[0], (6, 2))

    def test_heuristic_not_better_than_exact(self):
        adj = random_graph(7, 0.4, seed=7)
        ex = dict(exact_front(adj))
        arch = ParetoArchive(7)
        for s in range(5): arch.add_pi(adj, greedy_order(adj, 'degree', seed=s))
        for t, w, _ in arch.front():
            size = 7 - t
            best_exact = min(v for k, v in ex.items() if k >= size)
            self.assertGreaterEqual(w, best_exact)


class TestScoreAndArchive(unittest.TestCase):
    def test_score(self):
        self.assertEqual(score([2, 2, 1, 0]), 11)          # sum(4 - w) = 2+2+3+4

    def test_archive_dominance(self):
        adj = build_adj(4, [(0, 1), (1, 2), (2, 3)])
        a = ParetoArchive(4)
        a.add_pi(adj, [1, 2, 0, 3])                        # w = [2,2,1,0]
        self.assertEqual([(t, w) for t, w, _ in a.front()], [(0, 2), (2, 1), (3, 0)])
        a.add_pi(adj, [0, 3, 1, 2])                        # rruga nga skajet: w = [1,1,1,0]
        self.assertEqual([(t, w) for t, w, _ in a.front()], [(0, 1), (3, 0)])


class TestCliques(unittest.TestCase):
    def setUp(self):
        # K4 = {0,1,2,3}, K3 = {4,5,6}, ure 3-4, kulm i varur 7 tek 6
        E = [(a, b) for a in range(4) for b in range(a + 1, 4)] + [(4, 5), (4, 6), (5, 6), (3, 4), (6, 7)]
        self.adj = build_adj(8, E)
        self.cl = [[0, 1, 2, 3], [4, 5, 6]]

    def test_interior(self):
        self.assertEqual(sorted(interior_vertices(self.adj, self.cl[0])), [0, 1, 2])
        self.assertEqual(interior_vertices(self.adj, self.cl[1]), [5])

    def test_removal_reaches_bound(self):
        order = interior_removal_order(self.adj, self.cl)
        rest = [v for v in range(8) if v not in order]
        tail = [rest[i] for i in greedy_order([set(rest.index(u) for u in self.adj[v] if u in rest) for v in rest], 'degree')]
        w = front_from_pi(self.adj, order + tail)
        # width 2 lejon 3 kulme nga K4: kufiri = 8 - 1 = 7, dhe arrihet me t = 1
        self.assertEqual(clique_upper_bound(8, [4, 3], 2), 7)
        self.assertEqual(w[1], 2)


class TestGrow(unittest.TestCase):
    def test_grow_on_path(self):
        adj = build_adj(6, [(i, i + 1) for i in range(5)])
        pts = grow(adj, [0, 5], log_every=1)
        for t, w, pi in pts:
            self.assertEqual(evaluate(adj, pi + [t])[1], w)


class TestValidation(unittest.TestCase):
    def test_invalid(self):
        adj = build_adj(3, [(0, 1)])
        with self.assertRaises(AssertionError): evaluate(adj, [0, 0, 1, 0])
        with self.assertRaises(AssertionError): evaluate(adj, [0, 1, 2, 3])


def esa_perm2fitness(adj, x, max_tw=500):
    """Kopje fjale per fjale e graph_torso_udp._perm2fitness/fitness (torch -> numpy)."""
    n = len(adj)
    G = np.zeros((n, n), dtype=bool)
    for u in range(n):
        for v in adj[u]: G[u, v] = True
    x = np.array(x, dtype=np.int32); perm, t = x[:-1], x[-1]
    if len(set(perm)) != len(perm): return [max_tw + 1, n]
    max_degree = 0; torso = G.copy()
    for step, vertex in enumerate(perm):
        nz = np.where(torso[vertex])[0]; degree = len(nz)
        if step >= t and degree > max_degree: max_degree = degree
        if degree > max_tw: max_degree = max_tw + 1; break
        for a, b in itertools.combinations(nz, 2): torso[a, b] = torso[b, a] = True
        torso[vertex, nz] = False; torso[nz, vertex] = False
    return [max_degree, int(t)]


def hv_brute(points, n):
    """Siperfaqja e dominuar, e numeruar qelize per qelize (pikat jane numra te plote)."""
    area = 0
    for a in range(n):
        for b in range(n):
            if any(w <= a and t <= b for w, t in points): area += 1
    return area


class TestOfficialEvaluator(unittest.TestCase):
    def test_matches_esa_logic(self):
        rnd = random.Random(5)
        for s in range(150):
            n = rnd.randint(2, 14)
            adj = random_graph(n, rnd.random() * 0.7, seed=500 + s)
            pi = list(range(n)); rnd.shuffle(pi)
            x = pi + [rnd.randrange(n)]
            for mt in (500, 2, 3):                      # max_tw i vogel teston nderprerjen
                self.assertEqual(official_fitness(adj, x, mt), esa_perm2fitness(adj, x, mt))

    def test_abort_before_t(self):
        # Ylli me qender 0 dhe 4 gjethe; max_tw = 3. Qendra e para ka shkalle 4 > 3,
        # ndaj vleresuesi nderpritet edhe pse t = 1 (qendra nuk eshte ne torso).
        adj = build_adj(5, [(0, i) for i in range(1, 5)])
        self.assertEqual(official_fitness(adj, [0, 1, 2, 3, 4, 1], max_tw=3), [4, 1])
        # Me prefiks te rirenditur (nuk ka cfare te rirenditet ketu: prefiksi = {0}) mbetet njesoj;
        # por me t = 0 dhe gjethet te parat, asnje shkalle nuk kalon 3:
        self.assertEqual(official_fitness(adj, [1, 2, 3, 4, 0, 0], max_tw=3), [1, 0])

    def test_reorder_prefix_keeps_width(self):
        rnd = random.Random(9)
        for s in range(100):
            n = rnd.randint(3, 20)
            adj = random_graph(n, rnd.random() * 0.6, seed=900 + s)
            pi = list(range(n)); rnd.shuffle(pi); t = rnd.randrange(n)
            new = reorder_prefix(adj, pi, t)
            self.assertEqual(sorted(new[:t]), sorted(pi[:t]))
            self.assertEqual(new[t:], pi[t:])
            self.assertEqual(front_from_pi(adj, new)[t], front_from_pi(adj, pi)[t])

    def test_official_score(self):
        # dy pika (width, t) me n = 4: (1, 2) dhe (3, 0)
        # HV = (3-1)*(4-2) + (4-3)*(4-0) = 4 + 4 = 8
        self.assertEqual(official_score([(1, 2), (3, 0)], 4), -8)
        rnd = random.Random(4)
        for _ in range(50):
            n = rnd.randint(2, 9)
            pts = [(rnd.randrange(n), rnd.randrange(n)) for _ in range(rnd.randint(1, 6))]
            self.assertEqual(-official_score(pts, n), hv_brute(pts, n))


class TestSelectK(unittest.TestCase):
    def test_dp_equals_brute_force(self):
        rnd = random.Random(11)
        for _ in range(200):
            n = rnd.randint(5, 30)
            # front jo i dominuar: t rritese, width rreptazi zbritese
            F = rnd.randint(1, min(9, n))
            ts = sorted(rnd.sample(range(n), F)); ws = sorted(rnd.sample(range(n), F), reverse=True)
            pts = list(zip(ws, ts))
            k = rnd.randint(1, F)
            best = max(-official_score([pts[i] for i in c], n)
                       for r in range(1, k + 1) for c in itertools.combinations(range(F), r))
            got = select_k_optimal(pts, k, n)
            self.assertLessEqual(len(got), k)
            self.assertEqual(-official_score([pts[i] for i in got], n), best)

    def test_hand_example(self):
        # n = 10, pikat (width, t): (9,0), (5,2), (1,6). Me k = 1:
        # (9,0) -> 1*10 = 10; (5,2) -> 5*8 = 40; (1,6) -> 9*4 = 36  => zgjidhet (5,2)
        self.assertEqual(select_k_optimal([(9, 0), (5, 2), (1, 6)], 1, 10), [1])


class TestClosure(unittest.TestCase):
    def test_exact_against_brute_force(self):
        """boundary_closure duhet te gjeje maksimumin e sakte te |X| - mu*|dX|."""
        rnd = random.Random(21)
        for s in range(120):
            n = rnd.randint(2, 10)
            adj = random_graph(n, rnd.random() * 0.6, seed=2100 + s)
            allowed = set(rnd.sample(range(n), rnd.randint(1, n)))
            mu = rnd.choice([0.5, 1.5, 2, 3.5])
            val = lambda X: len(X) - mu * len(boundary(adj, X))
            best = max(val(set(c)) for r in range(len(allowed) + 1)
                       for c in itertools.combinations(sorted(allowed), r))
            X = boundary_closure(adj, mu, allowed)
            self.assertTrue(X <= allowed)
            self.assertAlmostEqual(val(X), best)

    def test_hand_example(self):
        # Rruga 0-1-2-3-4, kulmi 4 i ndaluar, mu = 2.
        # X = {0,1,2,3}: |X| = 4, kufiri {3} -> 4 - 2 = 2.  X = {0,1,2}: 3 - 2*1 = 1.  Optimumi: {0,1,2,3}.
        adj = build_adj(5, [(0, 1), (1, 2), (2, 3), (3, 4)])
        self.assertEqual(boundary_closure(adj, 2, {0, 1, 2, 3}), {0, 1, 2, 3})


class TestWeighted(unittest.TestCase):
    def test_permutation(self):
        adj = random_graph(15, 0.3, seed=3)
        o = weighted_order(adj, [1] * 15, 'fill', seed=1)
        self.assertEqual(sorted(o), list(range(15)))


if __name__ == '__main__':
    unittest.main()
