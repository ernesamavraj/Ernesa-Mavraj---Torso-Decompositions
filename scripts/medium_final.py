import os
import sys, pickle, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src'))
from torso import *
n, adj = load_edge_list(sys.argv[1])
arch = ParetoArchive(n)
arch.best = pickle.load(open('work/med_arch.pkl', 'rb'))
for t, w, pi in pickle.load(open('work/med_grow.pkl', 'rb')):
    arch.add_pi(adj, pi)
import os
for f in [f for f in ('work/wpi_fill_1.pkl',) if os.path.exists(f)]:
    arch.add_pi(adj, pickle.load(open(f, 'rb')))
fr = arch.front()
sols = [pi + [t] for t, w, pi in fr]
for x, (t, w, _) in zip(sols, fr): assert evaluate(adj, x) == (t, w)
json.dump(sols, open('results/medium_submission.json', 'w'))
print(len(fr), 'zgjidhje; HV', arch.hypervolume())
pts = [(n - t, w) for t, w, _ in fr]
print([p for p in pts if p[1] % 20 == 0 or p[0] > 300])
