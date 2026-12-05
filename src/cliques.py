"""Funksione per grafe qe permbajne klika te medha (perdoren te instanca 'hard')."""


def interior_vertices(adj, clique):
    """Kulmet e klikes qe nuk kane asnje fqinj jashte saj.
    Keto jane 'simplicial': fqinjet e tyre formojne tashme klike."""
    c = set(clique)
    return [v for v in clique if all(u in c for u in adj[v])]


def interior_removal_order(adj, cliques):
    """Renditja greedy: ne cdo hap hiq nje kulm te brendshem nga klika qe
    eshte me e madhe ne ate moment. Kthen listen e kulmeve te hequra."""
    inter = [interior_vertices(adj, c) for c in cliques]
    size = [len(c) for c in cliques]
    order = []
    while True:
        cand = [i for i in range(len(cliques)) if inter[i]]
        if not cand:
            break
        i = max(cand, key=lambda j: size[j])
        order.append(inter[i].pop())
        size[i] -= 1
    return order


def clique_upper_bound(n, clique_sizes, w):
    """Kufiri i siperm i vertetuar: nje torso me width <= w permban
    te shumten w+1 kulme nga cdo klike, pra |X| <= n - sum max(0, |K| - (w+1))."""
    return n - sum(max(0, s - (w + 1)) for s in clique_sizes)
