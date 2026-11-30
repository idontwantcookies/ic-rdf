include(joinpath(@__DIR__, "..", "src", "DominacaoRomana2.jl"))

using Test
using Random
using .DominacaoRomana2

const MAX_VERTICES = 50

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

@testset "Ciclos" begin
    for n in 3:MAX_VERTICES
        e = gera_ciclo(n)
        sol, x = dominacao_romana(n, e)
        @test sol == cld(2n, 3)
    end
end

@testset "Caminhos" begin
    for n in 3:MAX_VERTICES
        e = gera_caminho(n)
        sol, x = dominacao_romana(n, e)
        @test sol == cld(2n, 3)
    end
end

@testset "Cliques" begin
    for n in 3:MAX_VERTICES
        e = gera_clique(n)
        sol, x = dominacao_romana(n, e)
        @test sol == 2
    end
end
