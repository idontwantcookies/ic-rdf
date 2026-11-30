
module DominacaoRomana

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

function printSolution(n, f, w)
    println("Valores de f(u):")
    for i = 1:n
        println("f($(i)) = $(f[i])")
    end
    println()
    println("γR= ", w)
end

function constroi_f(n, x, y)
    f = zeros(Int16, n)
    for i = 1:n
        if value(x[i]) <= 0.5 && value(y[i]) <= 0.5
            f[i] = 0
        elseif value(x[i]) >= 0.5 && value(y[i]) <= 0.5
            f[i] = 1
        elseif value(x[i]) <= 0.5 && value(y[i]) >= 0.5
            f[i] = 2
        else
            throw(error("O vertice $i foi atribuido a V1 e a V2 simultaneamente."))
        end
    end
    return f
end

function dominacao_romana(n, e)
    model = Model(HiGHS.Optimizer)
    # model = Model(Gurobi.Optimizer)
    set_silent(model)

    @variable(model, x[i=1:n], Bin)
    @variable(model, y[i=1:n], Bin)

    @constraint(model, [i = 1:n], x[i] + y[i] + sum(e[i, j] * y[j] for j = 1:n) >= 1)
    @constraint(model, [i = 1:n], x[i] + y[i] <= 1)
    @objective(model, Min, sum(2 * y[i] + x[i] for i = 1:n))

    # print(model)
    optimize!(model)

    w = round(Int, objective_value(model))
    f = constroi_f(n, x, y)

    return w, f
end

if abspath(PROGRAM_FILE) == @__FILE__
    n, e = readData(ARGS[1])
    w, f = dominacao_romana(n, e)
    printSolution(n, f, w)
end

end
