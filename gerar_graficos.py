import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

algoritmos = [
    "A*\nH1", "A*\nH2", "A*\nH3",
    "BFS", "DFS", "UCS", "Gulosa"
]

# --- Gráfico 1: Nós visitados na instância difícil ---
nos_dificil = [5, 5, 5, 29, 24773, 29, 5]
cores = ["#4A90D9", "#4A90D9", "#4A90D9", "#E67E22", "#E74C3C", "#E67E22", "#2ECC71"]

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(algoritmos, nos_dificil, color=cores, edgecolor="white", width=0.6)

ax.set_yscale("log")
ax.set_ylabel("Nós Visitados (escala log)", fontsize=12)
ax.set_title("Nós Visitados por Algoritmo — Instância Difícil", fontsize=13, fontweight="bold")
ax.set_ylim(1, 100000)
ax.yaxis.grid(True, linestyle="--", alpha=0.5)
ax.set_axisbelow(True)

for bar, val in zip(bars, nos_dificil):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() * 1.3,
            f"{val:,}", ha="center", va="bottom", fontsize=9, fontweight="bold")

leg = [
    mpatches.Patch(color="#4A90D9", label="A* (informado)"),
    mpatches.Patch(color="#E67E22", label="BFS / UCS (não informado)"),
    mpatches.Patch(color="#E74C3C", label="DFS (não informado)"),
    mpatches.Patch(color="#2ECC71", label="Gulosa"),
]
ax.legend(handles=leg, fontsize=9)
fig.tight_layout()
fig.savefig("grafico_nos.png", dpi=150)
print("grafico_nos.png gerado")

# --- Gráfico 2: Tempo de execução nas 3 instâncias (excluindo DFS) ---
dificuldades = ["Fácil", "Médio", "Difícil"]
dados = {
    "A* H1":   [0.209, 0.159, 0.211],
    "A* H2":   [0.148, 0.143, 0.201],
    "A* H3":   [0.162, 0.179, 0.258],
    "BFS":     [0.176, 0.229, 0.526],
    "UCS":     [0.186, 0.329, 0.674],
    "Gulosa":  [0.145, 0.165, 0.282],
}
cores2 = ["#4A90D9", "#1ABC9C", "#9B59B6", "#E67E22", "#E74C3C", "#2ECC71"]

x = np.arange(len(dificuldades))
n = len(dados)
width = 0.12
offsets = np.linspace(-(n-1)/2*width, (n-1)/2*width, n)

fig2, ax2 = plt.subplots(figsize=(10, 5))
for (nome, tempos), offset, cor in zip(dados.items(), offsets, cores2):
    ax2.bar(x + offset, tempos, width=width, label=nome, color=cor, edgecolor="white")

ax2.set_ylabel("Tempo de Execução (ms)", fontsize=12)
ax2.set_title("Tempo de Execução por Algoritmo e Dificuldade\n(DFS excluído — 578 ms na instância difícil)",
              fontsize=12, fontweight="bold")
ax2.set_xticks(x)
ax2.set_xticklabels(dificuldades, fontsize=11)
ax2.yaxis.grid(True, linestyle="--", alpha=0.5)
ax2.set_axisbelow(True)
ax2.legend(fontsize=9, ncol=3)
fig2.tight_layout()
fig2.savefig("grafico_tempo.png", dpi=150)
print("grafico_tempo.png gerado")