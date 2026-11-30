include(joinpath(@__DIR__, "..", "src", "Utils.jl"))

using Test
using LinearAlgebra
using .Utils

const MAX_VERTICES = 50


@testset "Ciclos" begin
    for n in 3:MAX_VERTICES
        e = gera_ciclo(n)
        A = matriz_base_politopo_cobertura(n, e)
        @test rank(A) == 2n
    end
end

@testset "Caminhos" begin
    for n in 3:MAX_VERTICES
        e = gera_caminho(n)
        A = matriz_base_politopo_cobertura(n, e)
        @test rank(A) == 2n
    end
end

@testset "Cliques" begin
    for n in 3:MAX_VERTICES
        e = gera_clique(n)
        A = matriz_base_politopo_cobertura(n, e)
        @test rank(A) == 2n
    end
end

@testset "Grafos N-P conexos" begin
    for n in 3:MAX_VERTICES
        n, e = gera_grafo_n_p_conexo(n, 0.3)
        if n < 3
            continue
        end
        A = matriz_base_politopo_cobertura(n, e)
        @test rank(A) == 2n
    end
end
