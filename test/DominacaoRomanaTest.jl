include(joinpath(@__DIR__, "..", "src", "DominacaoRomana.jl"))
include(joinpath(@__DIR__, "..", "src", "Utils.jl"))

using Test
using Random
using .DominacaoRomana
using .Utils

const MAX_VERTICES = 50


@testset "Ciclos" begin
    for n in 3:MAX_VERTICES
        e = gera_ciclo(n)
        w, f = dominacao_romana(n, e)
        @test w == cld(2n, 3)
    end
end

@testset "Caminhos" begin
    for n in 3:MAX_VERTICES
        e = gera_caminho(n)
        w, f = dominacao_romana(n, e)
        @test w == cld(2n, 3)
    end
end

@testset "Cliques" begin
    for n in 3:MAX_VERTICES
        e = gera_clique(n)
        w, f = dominacao_romana(n, e)
        @test w == 2
    end
end

@testset "Anticliques" begin
    for n in 3:MAX_VERTICES
        e = gera_anticlique(n)
        w, f = dominacao_romana(n, e)
        @test w == n
    end
end

@testset "Grafos N-P" begin
    root = joinpath(@__DIR__, "casos_de_teste")
    for testfile in readdir(root)
        n, e = readData(joinpath(root, testfile))
        w, f = dominacao_romana(n, e)
        valida, texto = solução_minimal(n, e, w, f)
        @test valida
    end
end
