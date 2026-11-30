# rdf-ic

Formulações de programação linear inteira para o problema da **Dominação Romana**
(*Roman Domination*) em grafos, resolvidas com [JuMP](https://jump.dev) e
[HiGHS](https://highs.dev).

Dado um grafo `G = (V, E)`, uma função de dominação romana é uma
`f: V → {0, 1, 2}` tal que todo vértice com `f(u) = 0` tem ao menos um vizinho
`v` com `f(v) = 2`. O peso da função é `Σ f(u)`, e `γR(G)` é o menor peso
possível.

## Instalação

### 1. Instale o Julia

A forma recomendada é via [juliaup](https://github.com/JuliaLang/juliaup):

```bash
curl -fsSL https://install.julialang.org | sh
```

Abra um novo terminal (o instalador adiciona `~/.juliaup/bin` ao `PATH` pelo
`~/.profile`) e confirme:

```bash
julia --version
```

O projeto requer Julia 1.10 ou superior.

### 2. Clone o repositório

```bash
git clone git@github.com:idontwantcookies/ic-rdf.git
```

### 3. Instale as dependências

O repositório traz um ambiente Julia próprio (`Project.toml` + `Manifest.toml`),
com as versões exatas de todos os pacotes. Para baixá-las:

```bash
julia --project=. -e 'using Pkg; Pkg.instantiate()'
```

Isso instala `JuMP` e `HiGHS` (e suas dependências) sem mexer no seu ambiente
global do Julia.

> **Importante:** todos os comandos abaixo usam `--project=.`, que ativa esse
> ambiente. Sem essa flag, o Julia usa o ambiente global e não encontrará os
> pacotes. Alternativamente, exporte `JULIA_PROJECT=.` no seu shell, ou use
> `] activate .` dentro do REPL.

## Uso

### Rodar os testes

```bash
julia --project=. test/runtests.jl
```

Leva cerca de 40 segundos. Cada arquivo de teste também roda isoladamente:

```bash
julia --project=. test/UtilsTest.jl
```

### Resolver uma instância

```bash
julia --project=. src/DominacaoRomana.jl test/casos_de_teste/G_10_0.2_001.txt
```

Saída:

```
Valores de f(u):
f(1) = 0
f(2) = 0
...
f(8) = 2
f(9) = 1
f(10) = 0

γR= 6
```

### Gerar um grafo aleatório

Modelo `G(n, p)`: `n` vértices, cada aresta presente com probabilidade `p`.

```bash
julia --project=. scripts/GrafoNP.jl 20 0.3 > meu_grafo.txt
```

## Formato de entrada

Texto puro: a primeira linha traz o número `n` de vértices; as `n` linhas
seguintes trazem a matriz de adjacências, com valores separados por espaço.

```
5
0 0 1 0 1
0 0 1 0 1
1 1 0 0 0
0 0 0 0 1
1 1 0 1 0
```

## Estrutura

```
src/
  DominacaoRomana.jl    formulação com 2 variáveis binárias por vértice (x, y)
  DominacaoRomana2.jl   formulação com 3 variáveis binárias por vértice (x[i,j], j = 0,1,2)
  Utils.jl              geradores de grafos, leitura de arquivos, validação de soluções
  SetCover.jl           esboço; ainda não implementado
test/
  runtests.jl           roda todos os arquivos de teste abaixo
  UtilsTest.jl          posto da matriz base do politopo de cobertura
  DominacaoRomanaTest.jl
  DominacaoRomana2Test.jl
  casos_de_teste/       instâncias em disco usadas pelos testes
scripts/
  GrafoNP.jl            gerador de grafos aleatórios G(n, p)
```

Os módulos em `src/` também podem ser usados a partir do REPL:

```julia
julia> include("src/DominacaoRomana.jl")

julia> using .DominacaoRomana

julia> n, e = readData("test/casos_de_teste/G_10_0.2_001.txt");

julia> w, f = dominacao_romana(n, e)
```

## Usando o Gurobi

Ambas as formulações trazem as linhas do [Gurobi](https://www.gurobi.com)
comentadas. Para usá-lo no lugar do HiGHS, instale o pacote no ambiente:

```bash
julia --project=. -e 'using Pkg; Pkg.add("Gurobi")'
```

e, no arquivo desejado, troque `using HiGHS` / `Model(HiGHS.Optimizer)` pelas
linhas equivalentes do Gurobi. O Gurobi exige uma licença própria.
