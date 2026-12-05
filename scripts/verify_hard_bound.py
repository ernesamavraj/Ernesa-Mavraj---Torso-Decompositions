"""Kontroll i pavarur i argumentit te optimalitetit per 'hard'.
Kontrollon, pa iu besuar analizes se meparshme:
  (1) cdo grup eshte klike e plote (cdo cift kulmesh ka brinje ne grafin origjinal);
  (2) grupet jane te ndara (asnje kulm ne dy grupe);
  (3) per cdo zgjidhje: fitness-i zyrtar (w, t), madhesia |X| = n - t,
      |X ∩ K| <= w + 1 per cdo klike (kerkesa e Teoremes 3, e pare ne te dhena),
      dhe nese |X| == kufiri(w)  -> pika eshte e VERTETUAR Pareto-optimale;
  (4) kufiri(w - 1) < |X|, pra asnje zgjidhje me width me te vogel nuk ka te njejten madhesi.
Perdorimi: python3 scripts/verify_hard_bound.py data/hard.gr results/hard_submission.json"""
import os, sys, json, pickle, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from torso import load_edge_list, official_fitness
from cliques import clique_upper_bound

n, adj = load_edge_list(sys.argv[1])
X = json.load(open(sys.argv[2]))
if not os.path.exists('work/hard_clusters.pkl'):           # krijohet nga hard_analyze.py
    import subprocess
    os.makedirs('work', exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, os.path.join(here, 'hard_analyze.py'), sys.argv[1]], check=True)
cl = [sorted(c) for c in pickle.load(open('work/hard_clusters.pkl', 'rb'))]

for c in cl:                                                       # (1)
    missing = sum(1 for a, b in itertools.combinations(c, 2) if b not in adj[a])
    print(f'grup me {len(c)} kulme: cifte pa brinje = {missing}')
    assert missing == 0
allv = [v for c in cl for v in c]                                  # (2)
assert len(allv) == len(set(allv)), 'grupet nuk jane te ndara'
print('grupet jane te ndara: po')

sizes = [len(c) for c in cl]
proven = 0
for x in X:                                                        # (3) dhe (4)
    w, t = official_fitness(adj, x)
    keep = set(x[t:-1]); size = n - t
    for c in cl:
        assert len(keep & set(c)) <= w + 1, 'kundershtim me Teoremen 3'
    ub = clique_upper_bound(n, sizes, w)
    assert size <= ub, 'zgjidhja tejkalon kufirin: gabim ne prove ose ne vleresim'
    if size == ub:
        strict = clique_upper_bound(n, sizes, w - 1) < size
        proven += 1
        print(f'  (madhesia {size}, width {w}): kufiri {ub} -> E VERTETUAR'
              f'{" (rreptesisht)" if strict else ""}')
    else:
        print(f'  (madhesia {size}, width {w}): kufiri {ub} -> heuristike (mungojne {ub - size})')
print(f'{proven} nga {len(X)} pika jane te vertetuara Pareto-optimale.')
