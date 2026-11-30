using Test

const TESTES = [
    "UtilsTest.jl",
    "DominacaoRomanaTest.jl",
    "DominacaoRomana2Test.jl",
]

@testset "rdf-ic" begin
    for teste in TESTES
        # Cada arquivo roda em seu próprio módulo para evitar conflito
        # entre nomes definidos/exportados por arquivos diferentes.
        nome = Symbol(splitext(teste)[1])
        caminho = joinpath(@__DIR__, teste)
        @eval module $nome
        include($caminho)
        end
    end
end
