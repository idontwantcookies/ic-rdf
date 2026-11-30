"""
Verificacao computacional das proposicoes sobre o politopo P_RDF(G).

Codificacao (Burger-de Villiers-van Vuuren, 2013):
    x_v = 1  <=>  f(v) = 1
    y_v = 1  <=>  f(v) = 2
Ponto de R^{2n} associado a f:  (x_1..x_n, y_1..y_n)

P_RDF(G) = conv{ (x^f, y^f) : f e' RDF de G }
"""
import itertools
import numpy as np
import networkx as nx


def rdfs(G):
    """Gera todas as funcoes f: V -> {0,1,2} que sao RDF de G."""
    V = sorted(G.nodes())
    for vals in itertools.product((0, 1, 2), repeat=len(V)):
        f = dict(zip(V, vals))
        if all(f[v] != 0 or any(f[u] == 2 for u in G[v]) for v in V):
            yield f


def pontos(G):
    V = sorted(G.nodes())
    idx = {v: i for i, v in enumerate(V)}
    n = len(V)
    P = []
    for f in rdfs(G):
        p = np.zeros(2 * n)
        for v in V:
            if f[v] == 1:
                p[idx[v]] = 1
            elif f[v] == 2:
                p[n + idx[v]] = 1
        P.append(p)
    return np.array(P), V, idx, n


def dim_afim(P):
    if len(P) == 0:
        return -1
    D = P[1:] - P[0]
    return int(np.linalg.matrix_rank(D)) if len(D) else 0


def testa(G, nome):
    P, V, idx, n = pontos(G)
    d = dim_afim(P)
    isolado = any(G.degree(v) == 0 for v in V)
    esperado_cheio = (not isolado)
    ok_dim = (d == 2 * n) == esperado_cheio
    linhas = [f"{nome:28s} n={n:2d} |P|={len(P):5d} dim={d:3d} (2n={2*n}) "
              f"delta>=1={not isolado}  [{'OK' if ok_dim else 'FALHA'}]"]

    if not isolado:
        # Prop: x_v >= 0 e' faceta para todo v
        for v in V:
            F = P[P[:, idx[v]] == 0]
            if dim_afim(F) != 2 * n - 1:
                linhas.append(f"   FALHA x_{v}>=0 nao e' faceta (dim={dim_afim(F)})")
        # Prop: y_v >= 0 e' faceta  <=>  nenhum u tem N(u) = {v}
        for v in V:
            F = P[P[:, n + idx[v]] == 0]
            eh_faceta = dim_afim(F) == 2 * n - 1
            pendente = any(set(G[u]) == {v} for u in V)
            if eh_faceta == pendente:
                linhas.append(f"   FALHA y_{v}>=0: faceta={eh_faceta}, pendente={pendente}")
        # Prop: x_v + y_v <= 1 e' faceta para todo v
        for v in V:
            F = P[P[:, idx[v]] + P[:, n + idx[v]] == 1]
            if dim_afim(F) != 2 * n - 1:
                linhas.append(f"   FALHA x_{v}+y_{v}<=1 nao e' faceta (dim={dim_afim(F)})")
        # Restricao de cobertura: x_v + y_v + sum_{u in N(v)} y_u >= 1
        for v in V:
            col = P[:, idx[v]] + P[:, n + idx[v]] + sum(P[:, n + idx[u]] for u in G[v])
            F = P[col == 1]
            if dim_afim(F) != 2 * n - 1:
                linhas.append(f"   nota: cobertura em {v} NAO e' faceta (dim={dim_afim(F)})")
    return "\n".join(linhas)


casos = [
    (nx.path_graph(3), "P3"),
    (nx.path_graph(4), "P4"),
    (nx.path_graph(5), "P5"),
    (nx.cycle_graph(4), "C4"),
    (nx.cycle_graph(5), "C5"),
    (nx.cycle_graph(6), "C6"),
    (nx.complete_graph(4), "K4"),
    (nx.star_graph(3), "K1,3 (estrela)"),
    (nx.complete_bipartite_graph(2, 3), "K2,3"),
    (nx.petersen_graph(), "Petersen (n=10)"),
]
# grafo com vertice isolado
Giso = nx.path_graph(3)
Giso.add_node(99)
casos.append((Giso, "P3 + isolado"))
# grafo com pendente (folha) para testar y_v
Gp = nx.cycle_graph(4)
Gp.add_edge(0, 4)
casos.append((Gp, "C4 + folha"))

for G, nome in casos:
    if G.number_of_nodes() <= 8:
        print(testa(G, nome))
    else:
        P, V, idx, n = pontos(G)
        print(f"{nome:28s} n={n:2d} |P|={len(P):5d} dim={dim_afim(P):3d} (2n={2*n})")

# grafos aleatorios
print("\n--- grafos aleatorios (so dimensao) ---")
rng = np.random.default_rng(7)
for k in range(8):
    n = int(rng.integers(4, 8))
    p = float(rng.uniform(0.25, 0.8))
    G = nx.gnp_random_graph(n, p, seed=int(rng.integers(1e6)))
    print(testa(G, f"G(n={n},p={p:.2f}) iso={any(d==0 for _,d in G.degree())}"))
