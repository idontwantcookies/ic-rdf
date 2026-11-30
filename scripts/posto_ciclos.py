"""A desigualdade de posto  sum_v (x_v + 2 y_v) >= gamma_R(C_n)  define faceta?

A face que ela induz e' exatamente o conjunto das RDFs de peso minimo. Entao basta
enumerar essas, montar a matriz de diferencas e olhar o posto -- nao precisa calcular
o fecho convexo, o que permite ir bem mais longe em n.
"""
import numpy as np

# DP sobre o ciclo: estado = (valor de f no vertice atual, se ele ja esta coberto).
# Mais simples e suficientemente rapido: enumeracao por produto com poda em numpy.


def rdfs_peso_minimo(n):
    """Todas as RDFs de peso minimo de C_n, como matriz de pontos (x|y) em {0,1}^{2n}."""
    # f em {0,1,2}^n via base 3, vetorizado
    total = 3 ** n
    idx = np.arange(total, dtype=np.int64)
    F = np.empty((total, n), dtype=np.int8)
    t = idx.copy()
    for j in range(n):
        F[:, j] = (t % 3).astype(np.int8)
        t //= 3
    peso = F.sum(axis=1, dtype=np.int32)

    esq = np.roll(F, 1, axis=1)      # vizinho i-1
    dir_ = np.roll(F, -1, axis=1)    # vizinho i+1
    ok = ((F != 0) | (esq == 2) | (dir_ == 2)).all(axis=1)

    w = peso[ok].min()
    sel = ok & (peso == w)
    Fm = F[sel]

    P = np.zeros((Fm.shape[0], 2 * n), dtype=np.int8)
    P[:, :n] = (Fm == 1)
    P[:, n:] = (Fm == 2)
    return P, int(w)


def dim_face(P):
    if len(P) == 0:
        return -1
    D = P[1:].astype(np.int64) - P[0].astype(np.int64)
    return int(np.linalg.matrix_rank(D)) if len(D) else 0


print(f"{'n':>3} {'n%3':>4} {'gamma_R':>8} {'ceil(2n/3)':>11} "
      f"{'#RDF min':>9} {'dim face':>9} {'2n-1':>5}  faceta?")
for n in range(4, 15):
    P, w = rdfs_peso_minimo(n)
    d = dim_face(P)
    alvo = 2 * n - 1
    print(f"{n:>3} {n%3:>4} {w:>8} {-(-2*n//3):>11} {len(P):>9} {d:>9} {alvo:>5}  "
          f"{'SIM' if d == alvo else 'nao'}")
