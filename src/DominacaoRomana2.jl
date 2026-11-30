module DominacaoRomana2

export readData, printSolution, dominacao_romana

using JuMP
using HiGHS
# using Gurobi


function readData(file)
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

function printSolution(n, x, sol)
    println("Valores de f(u):")
    for i = 1:n
        if value(x[i, 0]) >= 0.5
            println("f($(i)) = 0")
        elseif value(x[i, 1]) >= 0.5
            println("f($(i)) = 1")
        elseif value(x[i, 2]) >= 0.5
            println("f($(i)) = 2")
        else
            println("Erro: f($(i)) não possui um valor válido (0, 1 ou 2).")
        end
    end
    println()
    println("γR= ", sol)
end

function dominacao_romana(n, e)
    model = Model(HiGHS.Optimizer)
    # model = Model(Gurobi.Optimizer)
    set_silent(model)

    @variable(model, x[i=1:n, j=0:2], Bin)

    @constraint(model, [i = 1:n], sum(e[i, j] * x[j, 2] for j = 1:n) >= x[i, 0])
    @constraint(model, [i = 1:n], sum(x[i, j] for j = 0:2) == 1)
    @objective(model, Min, sum(j * x[i, j] for i = 1:n for j = 0:2))

    # print(model)
    optimize!(model)

    sol = objective_value(model)

    return sol, x
end

if abspath(PROGRAM_FILE) == @__FILE__
    n, e = readData(ARGS[1])
    sol, x = dominacao_romana(n, e)
    printSolution(n, x, sol)
end

end
