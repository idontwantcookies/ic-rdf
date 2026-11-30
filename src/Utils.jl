module Utils

export gera_ciclo, gera_caminho, gera_clique, gera_anticlique, gera_grafo_n_p, gera_grafo_n_p_conexo
export solução_minimal, read_graph, matriz_base_politopo_cobertura

using Random
using Test
using LinearAlgebra

function read_graph(file)
    linhas = readlines(file)

    n = parse(Int, strip(linhas[1]))
    e = zeros(Int, n, n)

    for i in 1:n
        valores = split(strip(linhas[i+1]))
        for j in 1:n
            e[i, j] = parse(Int, valores[j])
        end
    end

    return n, e
end

function matriz_base_politopo_cobertura(n, e)
    A = ones(Int, n, n) - I
    B = I
    C = copy(A)
    D = zeros(Int, n, n)

    for j in 1:n
        i = findfirst(x -> x == 1, e[:, j])
        C[i, j] = 0
        D[i, j] = 1
    end

    return [A C; B D]
end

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

function gera_grafo_n_p_conexo(n, p)
    e = gera_grafo_n_p(n, p)
    idx = trues(n)
    c = 0
    for i in 1:n
        if all(e[i, :] .== false)
            idx[i] = false
            c += 1
        end
    end
    return n - c, e[idx, idx]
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
