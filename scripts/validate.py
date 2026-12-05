"""Kontrollon zgjidhjet me te njejtat rregulla si vleresuesi zyrtar i ESA-s
(graph_torso_udp.fitness + combine_scores) dhe, me --fix, rendit prefiksin
qe asnje kulm te mos kete shkalle > 500.
Perdorimi: python3 scripts/validate.py data/medium.gr results/medium_submission.json [--fix]"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from torso import load_edge_list, out_degrees, front_from_pi, official_fitness, official_score, reorder_prefix, ParetoArchive

graph, sol = sys.argv[1], sys.argv[2]
fix = '--fix' in sys.argv
n, adj = load_edge_list(graph)
X = json.load(open(sol))
pts, fixed, out = [], 0, []
for x in X:
    f = official_fitness(adj, x)
    t = int(x[-1])
    if f[0] > 500 and fix:
        expected = front_from_pi(adj, x[:-1])[t]          # width pas t sipas perkufizimit
        pi = reorder_prefix(adj, x[:-1], t)
        x = pi + [t]
        f = official_fitness(adj, x)
        assert f == [expected, t], (f, expected)           # torsoja dhe width-i nuk ndryshuan
        fixed += 1
    out.append(x); pts.append(f)
bad = sum(1 for w, _ in pts if w > 500)
print(f'{sol}: {len(X)} zgjidhje, te ndrequra {fixed}, me width 501 (te penalizuara): {bad}')
print(f'pikezimi zyrtar (combine_scores = -HV, reference ({n},{n})): {official_score(pts, n):.0f}')
if fix:
    # Konsolidimi: cdo pi i ndrequr jep vlera width per TE GJITHE t-te (Lema 1).
    # E njejta pi kalon rregullin e 500 per cdo t, sepse rregulli kontrollon te gjithe hapat.
    arch = ParetoArchive(n)
    for x in out:
        arch.add_pi(adj, x[:-1])
    out2 = [pi + [t] for t, w, pi in arch.front()]
    pts2 = [official_fitness(adj, x) for x in out2]
    assert all(w <= 500 for w, _ in pts2)
    if -official_score(pts2, n) > -official_score(pts, n):
        out = out2
        print(f'  konsolidimi: {len(out2)} zgjidhje, pikezimi {official_score(pts2, n):.0f}')
    json.dump(out, open(sol, 'w'))
