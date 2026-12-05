"""Rritje greedy e torsos: nisemi nga nje X0 me renditje te mire dhe shtojme kulme
nje nga nje. Kulmi i ri v vendoset para torsos aktuale, ndaj outdeg(v) = numri i
kulmeve te X qe v arrin neper rruge jashte X. Width = max(width(X0), d(v) te shtuar)."""
import os
import sys, pickle, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from torso import *

def grow(adj, X0_order, budget_width=None, log_every=50):
    n = len(adj)
    X = set(X0_order); S = set(range(n)) - X
    added = []; points = []
    width0 = None
    while S:
        # komponentet e G[S] dhe kufijte e tyre ne X
        comp = {}; bnd = []
        for s in S:
            if s in comp: continue
            cid = len(bnd); stack = [s]; comp[s] = cid; B = set()
            while stack:
                v = stack.pop()
                for u in adj[v]:
                    if u in X: B.add(u)
                    elif u not in comp: comp[u] = cid; stack.append(u)
            bnd.append(B)
        best = None
        for v in S:
            # v hyn ne X: komponenti i tij ndahet; fqinjet e v ne torso jane
            # fqinjet direkte ne X + kufijte e nen-komponenteve te C - v (perafrim: kufiri i C)
            d = set(u for u in adj[v] if u in X) | bnd[comp[v]]
            key = (len(d), -len(adj[v]))
            if best is None or key < best[0]: best = (key, v)
        v = best[1]
        S.remove(v); X.add(v); added.append(v)
        pi = list(S) + added[::-1] + list(X0_order)
        if len(added) % log_every == 0 or not S:
            w = front_from_pi(adj, pi)[len(S)]
            points.append((len(S), w, pi))
            print(len(X), w, flush=True)
    return points
