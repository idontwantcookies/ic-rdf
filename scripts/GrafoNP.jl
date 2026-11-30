include(joinpath(@__DIR__, "..", "src", "Utils.jl"))

n = parse(Int, ARGS[1])
p = parse(Float64, ARGS[2])

e = Utils.gera_grafo_n_p(n, p)
e = Int.(e)

println(n)
for i in 1:n
    println(join(e[i, :], " "))
end
