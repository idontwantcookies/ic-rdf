module Utils

export gera_ciclo, gera_caminho, gera_clique, gera_anticlique, gera_grafo_n_p, solução_minimal

using Random
using Test

function gera_ciclo(n)
    p = randperm(n)
    e = falses(n, n)
    for i in 1:length(p)
        u = p[i]
        v = p[mod1(i + 1, n)]
        e[u, v] = true
        e[v, u] = true
    end

    return e
end

function gera_caminho(n)
    p = randperm(n)
    e = falses(n, n)
    for i in 1:length(p)-1
        u = p[i]
        v = p[mod1(i + 1, n)]
        e[u, v] = true
        e[v, u] = true
    end

    return e
end

function gera_clique(n)
    e = trues(n, n)
    for i in 1:n
        e[i, i] = false
    end

    return e
end

function gera_anticlique(n)
    return falses(n, n)
end

function gera_grafo_n_p(n, p)
    e = falses(n, n)
    for i in 1:n
        for j in i+1:n
            aresta = rand() <= p
            e[i, j] = aresta
            e[j, i] = aresta
        end
    end
    return e
end

function solução_minimal(n, e, w, f)
    # Valida a solução com base em Cockayne, Dreyer & Hedets (2004)
    # Não é determinística para dizer que uma solução é válida,
    # mas, se apontar "inválida", certamente a solução não é minimal.

    if sum(f) != w
        return false, "soma não bate com valor da função objetivo"
    end

    mask0 = Int.(f .== 0)
    mask1 = Int.(f .== 1)
    mask2 = Int.(f .== 2)

    for i in 1:n
        if f[i] == 1
            if e[i, :]'mask1 > 1
                return false, "o vértice $i está em V1 mas tem grau maior que 1 em G[V1]; existe solução melhor"
            end
            if e[i, :]'mask2 > 0
                return false, "o vértice $i está em V1 mas possui vizinho em V2; existe solução melhor"
            end
        elseif f[i] == 0
            if e[i, :]'mask2 == 0
                return false, "o vértice $i está em V0 e não possui vizinhos em V2; solução inválida"
            end
            if e[i, :]'mask1 > 2
                return false, "o vertice $i é adjacente a mais de 2 vértices em V1; existe solução melhor"
            end
        end
    end

    return true, "solução potencialmente válida"
end

end
