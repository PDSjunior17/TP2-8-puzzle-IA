# 8-Puzzle — Algoritmos de Busca

Trabalho prático da disciplina de Inteligência Artificial (PUC Minas).
Implementação de algoritmos de busca para resolver o jogo 8-puzzle.

## Algoritmos implementados

- **A\*** com três heurísticas: Peças Fora do Lugar (H1), Distância de Manhattan (H2) e Distância Euclidiana (H3)
- **BFS** — Busca em Largura
- **DFS** — Busca em Profundidade
- **UCS** — Busca de Custo Uniforme
- **Gulosa (Greedy)** — com heurística de Manhattan

## Arquivos

| Arquivo | Descrição |
|---|---|
| `puzzle.py` | Implementação dos algoritmos de busca e lógica do puzzle |
| `interface.py` | Interface gráfica — Duelo de Algoritmos |
| `coletor_metricas.py` | Coleta automatizada de métricas para todos os algoritmos |
| `resultados_8puzzle.csv` | Resultados gerados pelo coletor de métricas |

## Como rodar

### Pré-requisitos

- Python 3.8 ou superior
- Tkinter (já incluso na instalação padrão do Python)

### Interface gráfica (Duelo de Algoritmos)

```bash
python3 interface.py
```

Permite colocar dois algoritmos lado a lado resolvendo o mesmo puzzle simultaneamente, com animação passo a passo e comparação de métricas.

### Terminal interativo

```bash
python3 puzzle.py
```

Digite o estado inicial, escolha o algoritmo e visualize a solução no terminal.

### Coleta de métricas

```bash
python3 coletor_metricas.py
```

Executa todos os algoritmos em três níveis de dificuldade e salva os resultados em `resultados_8puzzle.csv`.

## Estado objetivo

```
 1  2  3
 4  5  6
 7  8  _
```

O espaço vazio é representado pelo número `0`.
