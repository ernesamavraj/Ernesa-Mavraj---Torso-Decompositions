"""Kerkimi i permiresuar (HEURISTIK) per medium dhe hard: min-cut + 'peel' adaptiv.
Nis nga zgjidhjet e pipeline-it baze (results/full/<emri>_all.json), shton cdo
torso te gjetur ne arkivin Pareto dhe shkruan arkivin e ri ne te njejtin skedar.

Perdorimi:
  python3 scripts/search.py data/medium.gr medium [raunde]
  python3 scripts/search.py data/hard.gr   hard   [raunde]
Rezultati eshte deterministik per nje numer te dhene raundesh (seed = numri i raundit).

medium: faza 1 = min-cut me F = k kulmet me shkalle me te larte (k = 25, 50, ...),
        faza 2 = peel nga F = bosh.
hard:   min-cut me F = kulmet e brendshme te klikave (+ klika te tera) dhe mu ne [0.5, 13];
        raundet 'peel' jane opsionale (parazgjedhje 0)."""
import os, sys, json, time, pickle, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from torso import load_edge_list, ParetoArchive, official_score, front_from_pi
from closure import boundary_closure
from peel import peel, tail_order

graph, tag = sys.argv[1], sys.argv[2]
n, adj = load_edge_list(graph)
DEFAULT_ROUNDS = {'medium': 60, 'hard': 0}
rounds = int(sys.argv[3]) if len(sys.argv) > 3 else DEFAULT_ROUNDS.get(tag, 10)
full = f'results/full/{tag}_all.json'
arch = ParetoArchive(n)
for x in json.load(open(full)):
    arch.add_pi(adj, x[:-1])
hv = lambda: -official_score([(w, t) for t, w, _ in arch.front()], n)
base = hv(); t0 = time.time()
print(f'{tag}: HV fillestar {base:.0f}', flush=True)

if tag == 'medium':
    # faza 0: min-fill me peshe mbi grafin e tkurrur te binjakeve
    from weighted import weighted_order
    cls, Q = pickle.load(open('work/med_q.pkl', 'rb'))
    Qadj = [set(Q[v]) for v in range(len(cls))]; wt = [len(c) for c in cls]
    o = weighted_order(Qadj, wt, 'fill', seed=1)
    pi = [x for c in o for x in cls[c]]
    arch.add_pi(adj, pi)
    print(f'  faza 0 (min-fill me peshe): width i grafit te plote {front_from_pi(adj, pi)[0]}, HV {hv():.0f}  {time.time() - t0:.0f}s', flush=True)
    deg = sorted(range(n), key=lambda v: -len(adj[v]))
    cands = [(k, mu) for k in range(25, n, 25) for mu in (1.2, 1.5, 2, 3, 5, 8, 15)]
    random.Random(0).shuffle(cands)
    for k, mu in cands:
        X = boundary_closure(adj, mu, set(range(n)) - set(deg[:k]))
        if len(X) >= 2:
            w, order, _ = tail_order(adj, X, seeds=2)
            arch.add_pi(adj, [v for v in range(n) if v not in X] + order)
    print(f'  faza 1 (min-cut, {len(cands)} kombinime): HV {hv():.0f}  {time.time() - t0:.0f}s', flush=True)
    cfgs = [(mu, frac) for mu in (1.5, 2, 4) for frac in (0.1, 0.3, 0.6)]
    F0, steps = (), 60
else:
    # hard: min-cut me F = kulmet e brendshme te klikave (+ klika te tera), mu ne nje rrjete te imet
    from cliques import interior_removal_order
    cl = sorted(pickle.load(open('work/hard_clusters.pkl', 'rb')), key=len)   # K300, K400, K500
    I = set(interior_removal_order(adj, cl))
    families = [('F = kulmet e brendshme', I), ('F += K500', I | cl[2]), ('F += K400', I | cl[1]),
                ('F += K300', I | cl[0]), ('F += K300 + K400', I | cl[0] | cl[1]),
                ('F += K300 + K500', I | cl[0] | cl[2])]
    mus = [0.5, 0.8, 0.9, 0.95, 0.99] + [round(1.01 + 0.03 * i, 2) for i in range(400)]
    seen = set()
    for label, F in families:
        new = 0
        for mu in mus:
            X = boundary_closure(adj, mu, set(range(n)) - F)
            key = frozenset(X)
            if len(X) < 2 or key in seen:
                continue
            seen.add(key); new += 1
            w, order, _ = tail_order(adj, X)
            arch.add_pi(adj, [v for v in range(n) if v not in X] + order)
        print(f'  {label}: {new} bashkesi te reja, HV {hv():.0f}  {time.time() - t0:.0f}s', flush=True)
    cfgs = [(mu, frac) for mu in (1.02, 1.1, 1.3, 2) for frac in (0.05, 0.2, 0.5)]
    F0, steps = I, 80

for r in range(rounds):
    mu, frac = cfgs[r % len(cfgs)]
    peel(adj, arch, F0=F0, mu=mu, frac=frac, steps=steps, seed=r)
    print(f'  raundi {r + 1}/{rounds} (mu={mu}, frac={frac}): HV {hv():.0f}  {time.time() - t0:.0f}s', flush=True)

sols = [pi + [t] for t, _, pi in arch.front()]
for x, (t, w, _) in zip(sols, arch.front()):
    assert front_from_pi(adj, x[:-1])[t] == w
json.dump(sols, open(full, 'w'))
json.dump(sols, open(f'results/{tag}_submission.json', 'w'))
print(f'{tag}: {len(sols)} zgjidhje, HV {base:.0f} -> {hv():.0f} (+{100 * (hv() - base) / base:.2f}%)')
