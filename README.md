# Torso Decompositions - Projekt ne DAA nga Ernesa Mavraj

Fronte Pareto (madhësia e torsos, width) për instancat easy, medium dhe hard
të konkursit SpOC 3 të ESA-s.

## Përmbajtja

| Folderi | Përmbajtja |
|---|---|
| `src/` | algoritmet e përgjithshme (vlerësimi, heuristikat, min-cut, klikat, gridat) |
| `scripts/` | pipeline-t për çdo instancë, kërkimi i përmirësuar, validimi, prova për hard |
| `tests/test_small.py` | 25 teste me grafe të vogla |
| `data/` | instancat easy.gr, medium.gr, hard.gr |
| `results/*_submission.json` | zgjidhjet përfundimtare (çdo zgjidhje = π + [t]) |
| `results/run_log.txt` | log-u i ekzekutimit të plotë nga e para (4 dhjetor 2026) |
| `run_all.py`, `run_all.sh` | ekzekutimi i gjithë projektit |


```bash
pip install -r requirements.txt
python3 -m unittest tests/test_small.py
for nm in easy medium hard; do python3 scripts/validate.py data/$nm.gr results/${nm}_submission.json; done
python3 scripts/verify_hard_bound.py data/hard.gr results/hard_submission.json
```

## Riprodhimi i plotë (Windows, Linux, macOS)

```bash
pip install -r requirements.txt        # networkx, numpy
python3 run_all.py                     # gjithçka (~2 orë); në Windows: py run_all.py
python3 run_all.py --quick             # pa kërkimin e përmirësuar (~4 min)
python3 run_all.py --k 20              # me reduktim në 20 zgjidhje (vetëm për platformën ESA)
```

Hapat: testet (25) → pipeline-t bazë → `validate.py --fix` → `search.py` (min-cut +
peel, për medium dhe hard) → validim + konsolidim → `verify_hard_bound.py`.
Çdo dalje ruhet në `results/run_log.txt`. Zgjidhjet: `results/*_submission.json`.

## Çfarë është e vërtetuar

- easy: vetëm pika (1357, 15) është e vërtetuar optimale; pjesa tjetër është heuristike.
- medium: i gjithë fronti është heuristik.
- hard: pikat me width 298–499 janë të vërtetuara Pareto-optimale (kufiri i klikës,
  202 pika); pikat nën 298 janë heuristike (min-cut).

## Pikëzimi zyrtar (combine_scores, i llogaritur me validate.py)

| Instanca | Zgjidhje | 18 nëntor | 3 dhjetor | Ndryshimi |
|---|---|---|---|---|
| easy | 16 | −1 829 847 | −1 829 883 | +0.002% |
| medium | 276 | −1 665 455 | −1 696 720 | +1.88% |
| hard | 500 | −5 181 626 | −5 453 871 | +5.25% |

Formati (π + [t]), objektivat ([width, t]) dhe pika e referimit (n, n) janë ato të
kodit zyrtar të vlerësimit.
