"""
Descricao facetal completa de P_RDF(G) para grafos pequenos, e comparacao com o
politopo de cobertura Q*(A) da matriz A = [ I | N[G] ].

Pergunta que o script responde:
  (1) quais sao TODAS as facetas de P_RDF(G)?
  (2) quantas delas ja estao na formulacao BVV, e quantas sao novas?
  (3) vale P_RDF(G) = Q*(A) cap {x_v + y_v <= 1} ?  (isto e: a teoria de set
      covering, mais as restricoes de exclusao, ja descreve o politopo?)

Codificacao BVV:  x_v = 1 <=> f(v)=1 ;  y_v = 1 <=> f(v)=2.
Ponto de R^{2n}: (x_1..x_n, y_1..y_n).
Cobertura:  x_v + y_v + sum_{u in N(v)} y_u >= 1, isto e  x_v + (N[G] y)_v >= 1.
"""
import itertools
from fractions import Fraction

import networkx as nx
import numpy as np
import cdd


# ---------------------------------------------------------------- enumeracao

def rdf_points(G):
    """Pontos (x,y) in {0,1}^{2n} das RDFs de G."""
    V = sorted(G.nodes())
    n = len(V)
    idx = {v: i for i, v in enumerate(V)}
    pts = []
    for vals in itertools.product((0, 1, 2), repeat=n):
        f = dict(zip(V, vals))
        if all(f[v] != 0 or any(f[u] == 2 for u in G[v]) for v in V):
            p = [0] * (2 * n)
            for v in V:
                if f[v] == 1:
                    p[idx[v]] = 1
                elif f[v] == 2:
                    p[n + idx[v]] = 1
            pts.append(tuple(p))
    return pts, V, idx, n


def cover_points(G):
    """Pontos (x,y) in {0,1}^{2n} que satisfazem [I | N[G]](x,y) >= 1,
    SEM impor x_v + y_v <= 1.  Sao os vertices inteiros de Q*(A)."""
    V = sorted(G.nodes())
    n = len(V)
    idx = {v: i for i, v in enumerate(V)}
    pts = []
    for xv in itertools.product((0, 1), repeat=n):
        for yv in itertools.product((0, 1), repeat=n):
            ok = True
            for v in V:
                s = xv[idx[v]] + yv[idx[v]] + sum(yv[idx[u]] for u in G[v])
                if s < 1:
                    ok = False
                    break
            if ok:
                pts.append(tuple(xv) + tuple(yv))
    return pts


# ---------------------------------------------------------------- poliedros

def facets_from_points(pts):
    """H-representacao minimal do fecho convexo de pts.
    Devolve (ineqs, eqs) com linhas [b, a_1..a_d] significando b + a.z >= 0."""
    rows = [[1] + list(p) for p in pts]          # 1 = ponto (nao raio)
    mat = cdd.matrix_from_array(rows, rep_type=cdd.RepType.GENERATOR)
    poly = cdd.polyhedron_from_matrix(mat)
    H = cdd.copy_inequalities(poly)
    cdd.matrix_canonicalize(H)
    lin = set(H.lin_set)
    ineqs = [list(H.array[i]) for i in range(len(H.array)) if i not in lin]
    eqs = [list(H.array[i]) for i in range(len(H.array)) if i in lin]
    return ineqs, eqs


def vertices_from_ineqs(ineqs, eqs=()):
    """V-representacao a partir de b + a.z >= 0."""
    rows = [list(r) for r in ineqs] + [list(r) for r in eqs]
    lin = list(range(len(ineqs), len(ineqs) + len(eqs)))
    mat = cdd.matrix_from_array(rows, rep_type=cdd.RepType.INEQUALITY)
    if lin:
        mat.lin_set = set(lin)
    poly = cdd.polyhedron_from_matrix(mat)
    Gm = cdd.copy_generators(poly)
    return [list(r) for r in Gm.array]


# ---------------------------------------------------------------- classificacao

def normalize(row):
    """Escala a linha por um racional positivo ate coeficientes inteiros primos
    entre si, para comparar desigualdades a menos de escalar positivo."""
    fr = [Fraction(c).limit_denominator(10**9) for c in row]
    den = 1
    for f in fr:
        den = den * f.denominator // np.gcd(den, f.denominator)
    ints = [int(f * den) for f in fr]
    g = 0
    for c in ints:
        g = np.gcd(g, abs(c))
    if g:
        ints = [c // g for c in ints]
    return tuple(ints)


def bvv_inequalities(G, V, idx, n):
    """As desigualdades da formulacao BVV no formato b + a.z >= 0."""
    out = {}
    for v in V:
        i = idx[v]
        r = [0] * (2 * n + 1)
        r[1 + i] = 1
        out[normalize(r)] = f"x_{v} >= 0"

        r = [0] * (2 * n + 1)
        r[1 + n + i] = 1
        out[normalize(r)] = f"y_{v} >= 0"

        r = [0] * (2 * n + 1)                      # 1 - x_v - y_v >= 0
        r[0] = 1
        r[1 + i] = -1
        r[1 + n + i] = -1
        out[normalize(r)] = f"x_{v} + y_{v} <= 1"

        r = [0] * (2 * n + 1)                      # cobertura - 1 >= 0
        r[0] = -1
        r[1 + i] = 1
        r[1 + n + i] = 1
        for u in G[v]:
            r[1 + n + idx[u]] = 1
        out[normalize(r)] = f"cobertura({v})"
    return out


def describe(row, V, idx, n):
    """Escreve b + a.z >= 0 como desigualdade legivel."""
    b = Fraction(row[0]).limit_denominator(10**9)
    a = [Fraction(c).limit_denominator(10**9) for c in row[1:]]
    lhs = []
    for i, v in enumerate(V):
        if a[i]:
            lhs.append(f"{a[i]}*x{v}")
    for i, v in enumerate(V):
        if a[n + i]:
            lhs.append(f"{a[n + i]}*y{v}")
    return " + ".join(lhs) + f" >= {-b}"


# ---------------------------------------------------------------- analise

def analisa(G, nome, comparar_cobertura=True, mostrar=8):
    pts, V, idx, n = rdf_points(G)
    ineqs, eqs = facets_from_points(pts)
    known = bvv_inequalities(G, V, idx, n)

    novas, conhecidas = [], []
    for r in ineqs:
        key = normalize(r)
        (conhecidas if key in known else novas).append(r)

    print(f"\n{'='*74}\n{nome}:  n={n}, |RDFs|={len(pts)}, dim={2*n - len(eqs)} (2n={2*n})")
    print(f"  facetas totais ......... {len(ineqs)}")
    print(f"  ja na formulacao BVV ... {len(conhecidas)}  (de {len(known)} desigualdades BVV)")
    print(f"  NOVAS .................. {len(novas)}")

    faltando = set(known) - {normalize(r) for r in ineqs}
    if faltando:
        print(f"  BVV que NAO sao faceta:  {sorted(known[k] for k in faltando)}")

    if novas:
        # agrupa por multiconjunto de coeficientes, para ver familias
        from collections import Counter
        fams = Counter()
        for r in novas:
            a = [Fraction(c).limit_denominator(10**9) for c in r[1:]]
            b = -Fraction(r[0]).limit_denominator(10**9)
            fams[(tuple(sorted(a)), b)] += 1
        print(f"  familias distintas (multiconjunto de coefs, rhs): {len(fams)}")
        for i, r in enumerate(novas[:mostrar]):
            print(f"    {describe(r, V, idx, n)}")
        if len(novas) > mostrar:
            print(f"    ... (+{len(novas)-mostrar})")

    if comparar_cobertura:
        cpts = cover_points(G)
        cineqs, ceqs = facets_from_points(cpts)
        # R = Q*(A) cap {x_v + y_v <= 1}
        extra = []
        for v in V:
            r = [0] * (2 * n + 1)
            r[0] = 1
            r[1 + idx[v]] = -1
            r[1 + n + idx[v]] = -1
            extra.append(r)
        verts = vertices_from_ineqs(cineqs + extra, ceqs)
        frac = [g for g in verts
                if g[0] == 1 and any(Fraction(c).limit_denominator(10**9).denominator != 1
                                     for c in g[1:])]
        print(f"  Q*(A): {len(cpts)} pontos inteiros, {len(cineqs)} facetas")
        print(f"  Q*(A) cap {{x+y<=1}}: {len(verts)} vertices, "
              f"{len(frac)} fracionarios  ->  "
              f"{'IGUAL a P_RDF' if not frac else 'ESTRITAMENTE MAIOR que P_RDF'}")

    return len(novas)


if __name__ == "__main__":
    casos = [
        (nx.cycle_graph(5), "C5"),
        (nx.cycle_graph(6), "C6"),
        (nx.cycle_graph(7), "C7"),
        (nx.path_graph(4), "P4"),
        (nx.path_graph(5), "P5"),
        (nx.complete_graph(4), "K4"),
        (nx.complete_bipartite_graph(2, 3), "K2,3"),
    ]
    for G, nome in casos:
        try:
            analisa(G, nome)
        except Exception as e:
            print(f"\n{nome}: FALHOU -> {type(e).__name__}: {e}")
