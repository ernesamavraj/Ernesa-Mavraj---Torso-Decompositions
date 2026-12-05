"""Ekzekuton te gjithe projektin nga e para (Windows, Linux, macOS).
Perdorimi:  python3 run_all.py            (gjithcka, pa reduktim; ~1.5 ore)
            python3 run_all.py --quick    (pa kerkimin e permiresuar; ~4 min)
            python3 run_all.py --k 20     (reduktim ne 20 zgjidhje per instance)
Cdo hap shkruhet edhe ne results/run_log.txt."""
import os, sys, subprocess, time

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
K = 0
if '--k' in sys.argv:
    K = int(sys.argv[sys.argv.index('--k') + 1])
os.makedirs('work', exist_ok=True); os.makedirs('results', exist_ok=True)
log = open(os.path.join('results', 'run_log.txt'), 'w', encoding='utf-8')

def run(*args):
    cmd = [sys.executable] + list(args)
    line = '$ python ' + ' '.join(args)
    print(line, flush=True); log.write(line + '\n')
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
    out = (p.stdout + p.stderr).strip()
    if out:
        short = out if len(out) < 1500 else out[:700] + '\n...\n' + out[-700:]
        print(short); log.write(out + '\n')
    log.write(f'[{time.time() - t0:.1f} s, kodi i daljes {p.returncode}]\n\n'); log.flush()
    if p.returncode != 0:
        print(f'GABIM: hapi deshtoi (kodi {p.returncode}). Shih results/run_log.txt'); sys.exit(1)

import shutil
QUICK = '--quick' in sys.argv

def keep_full(nm):
    os.makedirs('results/full', exist_ok=True)
    shutil.copy(f'results/{nm}_submission.json', f'results/full/{nm}_all.json')

t_start = time.time()
run('-m', 'unittest', 'tests/test_small.py')
# 1. pipeline-t baze
run('scripts/easy_build.py', 'data/easy.gr')
run('scripts/medium_analyze.py', 'data/medium.gr')
run('scripts/medium_parts.py', 'data/medium.gr')
run('scripts/medium_grow.py', 'data/medium.gr')
run('scripts/medium_final.py', 'data/medium.gr')
run('scripts/hard_analyze.py', 'data/hard.gr')
run('scripts/hard_build.py', 'data/hard.gr')
for nm in ('easy', 'medium', 'hard'):
    run('scripts/validate.py', f'data/{nm}.gr', f'results/{nm}_submission.json', '--fix')
    keep_full(nm)
# 2. kerkimi i permiresuar (min-cut + peel); ~25 min per medium, ~45 min per hard
if not QUICK:
    for nm in ('medium', 'hard'):
        run('scripts/search.py', f'data/{nm}.gr', nm)
        run('scripts/validate.py', f'data/{nm}.gr', f'results/{nm}_submission.json', '--fix')
        keep_full(nm)
run('scripts/verify_hard_bound.py', 'data/hard.gr', 'results/hard_submission.json')
# 3. reduktimi opsional ne K zgjidhje (vetem nese platforma ka kufi)
if K > 0:
    for nm in ('easy', 'medium', 'hard'):
        run('scripts/select_k.py', f'data/{nm}.gr', f'results/{nm}_submission.json', str(K))
        run('scripts/validate.py', f'data/{nm}.gr', f'results/{nm}_submission.json')
msg = f'PERFUNDOI me sukses ne {time.time() - t_start:.0f} s. Zgjidhjet: results/*_submission.json'
print(msg); log.write(msg + '\n'); log.close()
