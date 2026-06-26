import tkinter as tk
from tkinter import font as tkfont
import threading
import queue as _queue
import random
import puzzle as _pz

CORES = {
    "peca_texto": "#FFFFFF",
    "vazio": "#D0D0D0",
    "borda": "#2C3E50",
    "vencedor": "#F0C040",
}

# Cor individual para cada peça 1–8
CORES_PECAS = {
    1: "#E74C3C",  # vermelho
    2: "#E67E22",  # laranja
    3: "#F1C40F",  # amarelo
    4: "#2ECC71",  # verde
    5: "#1ABC9C",  # turquesa
    6: "#3498DB",  # azul
    7: "#9B59B6",  # roxo
    8: "#E91E8C",  # rosa
}

ALGORITMOS = [
    "A* — Peças Fora (H1)",
    "A* — Manhattan (H2)",
    "A* — Euclidiana (H3)",
    "BFS (Largura)",
    "DFS (Profundidade)",
    "UCS (Custo Uniforme)",
    "Gulosa (Greedy)",
]


def _resolver(nome_algo: str, estado: tuple) -> tuple:
    mapa = {
        "A* — Peças Fora (H1)":  lambda e: _pz.busca_a_estrela(e, _pz.h1_pecas_fora),
        "A* — Manhattan (H2)":   lambda e: _pz.busca_a_estrela(e, _pz.h2_manhattan),
        "A* — Euclidiana (H3)":  lambda e: _pz.busca_a_estrela(e, _pz.h3_euclidiana),
        "BFS (Largura)":         _pz.busca_bfs,
        "DFS (Profundidade)":    _pz.busca_dfs,
        "UCS (Custo Uniforme)":  _pz.busca_custo_uniforme,
        "Gulosa (Greedy)":       lambda e: _pz.busca_gulosa(e, _pz.h2_manhattan),
    }
    fn = mapa[nome_algo]
    no, nos_visitados, tempo = fn(estado)
    if no is None:
        return None, nos_visitados, 0, tempo
    caminho = _pz.reconstruir_caminho_completo(no)
    return caminho, nos_visitados, no.profundidade, tempo


class TabuleiroCancas(tk.Canvas):
    def __init__(self, parent, tamanho_celula=110, **kwargs):
        tamanho = tamanho_celula * 3 + 8
        super().__init__(parent, width=tamanho, height=tamanho,
                         bg="#1E2A38", highlightthickness=4,
                         highlightbackground=CORES["borda"], **kwargs)
        self.tamanho_celula = tamanho_celula
        self._fonte = None

    def _get_fonte(self):
        if self._fonte is None:
            self._fonte = tkfont.Font(family="Helvetica", size=28, weight="bold")
        return self._fonte

    def renderizar(self, estado: tuple):
        self.delete("all")
        tc = self.tamanho_celula
        for i, peca in enumerate(estado):
            linha, col = divmod(i, 3)
            x0 = col * tc + 4
            y0 = linha * tc + 4
            x1 = x0 + tc - 4
            y1 = y0 + tc - 4
            cor = CORES["vazio"] if peca == 0 else CORES_PECAS[peca]
            self.create_rectangle(x0, y0, x1, y1, fill=cor,
                                  outline=CORES["borda"], width=2)
            if peca != 0:
                cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
                self.create_text(cx, cy, text=str(peca),
                                 font=self._get_fonte(),
                                 fill=CORES["peca_texto"])

    def destacar_vencedor(self):
        self.config(highlightbackground=CORES["vencedor"], highlightthickness=6)


class PainelAlgoritmo(tk.Frame):
    def __init__(self, parent, titulo: str, **kwargs):
        super().__init__(parent, bg="#1E2A38", **kwargs)
        fonte_titulo = tkfont.Font(family="Helvetica", size=14, weight="bold")
        fonte_label = tkfont.Font(family="Helvetica", size=11)
        fonte_valor = tkfont.Font(family="Helvetica", size=13, weight="bold")

        tk.Label(self, text=titulo, font=fonte_titulo,
                 fg="#FFFFFF", bg="#1E2A38").pack(pady=(10, 4))

        self._var_algo = tk.StringVar(value=ALGORITMOS[0])
        self._dropdown = tk.OptionMenu(self, self._var_algo, *ALGORITMOS)
        self._dropdown.config(width=22, bg="#2C3E50", fg="#FFFFFF",
                              activebackground="#4A90D9",
                              font=fonte_label, relief="flat")
        self._dropdown["menu"].config(bg="#2C3E50", fg="#FFFFFF")
        self._dropdown.pack(pady=6)

        self.canvas = TabuleiroCancas(self)
        self.canvas.pack(pady=10)

        frame_metrics = tk.Frame(self, bg="#1E2A38")
        frame_metrics.pack(pady=4)

        row = [0]

        def _par(label_txt):
            tk.Label(frame_metrics, text=label_txt, font=fonte_label,
                     fg="#A0B0C0", bg="#1E2A38").grid(
                row=row[0], column=0, sticky="w", padx=8, pady=2)
            var = tk.StringVar(value="—")
            tk.Label(frame_metrics, textvariable=var,
                     font=fonte_valor, fg="#FFFFFF", bg="#1E2A38").grid(
                row=row[0], column=1, sticky="w", padx=8, pady=2)
            row[0] += 1
            return var

        self._var_nos = _par("Nós visitados:")
        self._var_prof = _par("Profundidade:")
        self._var_tempo = _par("Tempo (s):")

        self._label_vencedor = tk.Label(self, text="", font=tkfont.Font(
            family="Helvetica", size=16, weight="bold"),
            fg="#F0C040", bg="#1E2A38")
        self._label_vencedor.pack(pady=(6, 2))

        self._label_eficiente = tk.Label(self, text="", font=tkfont.Font(
            family="Helvetica", size=12),
            fg="#3498DB", bg="#1E2A38")
        self._label_eficiente.pack(pady=(0, 6))

    def algoritmo_selecionado(self) -> str:
        return self._var_algo.get()

    def atualizar_metricas(self, nos: int, profundidade: int, tempo: float):
        self._var_nos.set(str(nos))
        self._var_prof.set(str(profundidade))
        self._var_tempo.set(f"{tempo:.4f}")

    def limpar_metricas(self):
        for var in (self._var_nos, self._var_prof, self._var_tempo):
            var.set("—")
        self._label_vencedor.config(text="")
        self._label_eficiente.config(text="")
        self.canvas.config(highlightbackground=CORES["borda"],
                           highlightthickness=4)

    def marcar_vencedor(self):
        self.canvas.destacar_vencedor()
        self._label_vencedor.config(text="🏆  Melhor Solução!")

    def marcar_eficiente(self):
        self._label_eficiente.config(text="⚡ Mais Eficiente!")

    def resetar_destaque(self):
        self.canvas.config(highlightbackground=CORES["borda"],
                           highlightthickness=4)
        self._label_vencedor.config(text="")
        self._label_eficiente.config(text="")


ESTADO_INICIAL_PADRAO = "1 2 3 4 0 5 7 8 6"


class PainelControle(tk.Frame):
    def __init__(self, parent, on_iniciar, on_resetar, **kwargs):
        super().__init__(parent, bg="#1E2A38", **kwargs)
        fonte_label = tkfont.Font(family="Helvetica", size=11)
        fonte_btn = tkfont.Font(family="Helvetica", size=13, weight="bold")

        tk.Label(self, text="DUELO DE\nALGORITMOS", fg="#F0C040",
                 bg="#1E2A38", font=tkfont.Font(
                     family="Helvetica", size=20, weight="bold"),
                 justify="center").pack(pady=(20, 16))

        tk.Label(self, text="Estado inicial do puzzle:", fg="#A0B0C0",
                 bg="#1E2A38", font=fonte_label).pack()

        self._entrada = tk.Entry(self, width=20, font=tkfont.Font(
            family="Courier", size=13), justify="center",
            bg="#2C3E50", fg="#FFFFFF", insertbackground="#FFFFFF",
            relief="flat")
        self._entrada.insert(0, ESTADO_INICIAL_PADRAO)
        self._entrada.pack(pady=6, ipady=4)

        tk.Label(self, text="(use 0 para o espaço vazio)", fg="#607080",
                 bg="#1E2A38", font=tkfont.Font(
                     family="Helvetica", size=9)).pack()

        self._btn_iniciar = tk.Button(
            self, text="▶  INICIAR DUELO", font=fonte_btn,
            bg="#27AE60", fg="#FFFFFF", activebackground="#1E8449",
            relief="flat", cursor="hand2", padx=16, pady=10,
            command=on_iniciar)
        self._btn_iniciar.pack(pady=(20, 8))

        self._btn_aleatorizar = tk.Button(
            self, text="🎲  ALEATORIZAR", font=fonte_btn,
            bg="#8E44AD", fg="#FFFFFF", activebackground="#6C3483",
            relief="flat", cursor="hand2", padx=16, pady=8,
            command=self._aleatorizar)
        self._btn_aleatorizar.pack(pady=4)

        self._btn_resetar = tk.Button(
            self, text="↺  RESETAR", font=fonte_btn,
            bg="#2C3E50", fg="#A0B0C0", activebackground="#34495E",
            relief="flat", cursor="hand2", padx=16, pady=8,
            command=on_resetar)
        self._btn_resetar.pack(pady=4)

        self._status_var = tk.StringVar(value="Escolha os algoritmos e inicie!")
        self._status_label = tk.Label(
            self, textvariable=self._status_var, fg="#A0B0C0",
            bg="#1E2A38", font=fonte_label, wraplength=180, justify="center")
        self._status_label.pack(pady=(20, 4))

    def _aleatorizar(self):
        pecas = list(range(9))
        while True:
            random.shuffle(pecas)
            if _pz.tem_solucao(tuple(pecas)):
                break
        self._entrada.delete(0, tk.END)
        self._entrada.insert(0, " ".join(map(str, pecas)))

    def get_estado(self) -> tuple:
        texto = self._entrada.get().strip()
        try:
            nums = [int(x) for x in texto.split()]
        except ValueError:
            raise ValueError("Digite apenas números inteiros separados por espaço.")
        if len(nums) != 9:
            raise ValueError("Digite exatamente 9 números.")
        if set(nums) != set(range(9)):
            raise ValueError("Use os números de 0 a 8 sem repetição.")
        return tuple(nums)

    def set_status(self, msg: str, cor: str = "#A0B0C0"):
        self._status_var.set(msg)
        self._status_label.config(fg=cor)

    def set_botoes_ativos(self, ativo: bool):
        estado = tk.NORMAL if ativo else tk.DISABLED
        self._btn_iniciar.config(state=estado)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("8-Puzzle — Duelo de Algoritmos")
        self.configure(bg="#1E2A38")
        self.resizable(False, False)

        self._painel_a = PainelAlgoritmo(self, "ALGORITMO  A")
        self._painel_a.grid(row=0, column=0, padx=16, pady=16, sticky="n")

        self._controle = PainelControle(
            self, on_iniciar=self._iniciar_duelo, on_resetar=self._resetar)
        self._controle.grid(row=0, column=1, padx=8, pady=16, sticky="n")

        self._painel_b = PainelAlgoritmo(self, "ALGORITMO  B")
        self._painel_b.grid(row=0, column=2, padx=16, pady=16, sticky="n")

        sep = tk.Frame(self, bg="#2C3E50", height=2)
        sep.grid(row=1, column=0, columnspan=3, sticky="ew", padx=16)

        estado_padrao = (1, 2, 3, 4, 0, 5, 7, 8, 6)
        self._painel_a.canvas.renderizar(estado_padrao)
        self._painel_b.canvas.renderizar(estado_padrao)

        # Algoritmos padrão diferentes para o duelo inicial ser interessante
        self._painel_b._var_algo.set(ALGORITMOS[1])  # A* Manhattan no lado B

    def _iniciar_duelo(self):
        try:
            estado = self._controle.get_estado()
        except ValueError as e:
            self._controle.set_status(str(e), "#E74C3C")
            return

        if not _pz.tem_solucao(estado):
            self._controle.set_status(
                "Sem solução! (inversões ímpares)", "#E74C3C")
            return

        self._controle.set_botoes_ativos(False)
        self._controle.set_status("Calculando...", "#F39C12")
        self._painel_a.limpar_metricas()
        self._painel_b.limpar_metricas()
        self._estado_inicial = estado
        self._painel_a.canvas.renderizar(estado)
        self._painel_b.canvas.renderizar(estado)
        self._resultados = {}
        self._fila = _queue.Queue()

        nome_a = self._painel_a.algoritmo_selecionado()
        nome_b = self._painel_b.algoritmo_selecionado()

        for lado, nome in [("A", nome_a), ("B", nome_b)]:
            t = threading.Thread(
                target=self._thread_resolver,
                args=(lado, nome, estado),
                daemon=True)
            t.start()

        self.after(100, self._verificar_fila)

    def _thread_resolver(self, lado: str, nome: str, estado: tuple):
        caminho, nos, prof, tempo = _resolver(nome, estado)
        self._fila.put((lado, caminho, nos, prof, tempo))

    def _verificar_fila(self):
        while not self._fila.empty():
            lado, caminho, nos, prof, tempo = self._fila.get()
            self._resultados[lado] = {
                "caminho": caminho, "nos": nos,
                "profundidade": prof, "tempo": tempo}
            painel = self._painel_a if lado == "A" else self._painel_b
            painel.atualizar_metricas(nos, prof, tempo)

        if len(self._resultados) < 2:
            self.after(100, self._verificar_fila)
        else:
            self._controle.set_status("Animando solução...", "#3498DB")
            self._iniciar_animacao()

    def _iniciar_animacao(self):
        caminho_a = self._resultados["A"]["caminho"] or []
        caminho_b = self._resultados["B"]["caminho"] or []
        estados_a = [self._estado_inicial] + [e for _, e in caminho_a]
        estados_b = [self._estado_inicial] + [e for _, e in caminho_b]
        self._anim_a = iter(estados_a)
        self._anim_b = iter(estados_b)
        self._anim_fim_a = False
        self._anim_fim_b = False
        self._anim_passo()

    def _anim_passo(self):
        try:
            estado_a = next(self._anim_a)
            self._painel_a.canvas.renderizar(estado_a)
        except StopIteration:
            self._anim_fim_a = True

        try:
            estado_b = next(self._anim_b)
            self._painel_b.canvas.renderizar(estado_b)
        except StopIteration:
            self._anim_fim_b = True

        if not (self._anim_fim_a and self._anim_fim_b):
            self.after(350, self._anim_passo)
        else:
            self._finalizar_duelo()

    def _finalizar_duelo(self):
        t_a = self._resultados["A"]["tempo"]
        t_b = self._resultados["B"]["tempo"]
        c_a = self._resultados["A"]["caminho"]
        c_b = self._resultados["B"]["caminho"]
        p_a = self._resultados["A"]["profundidade"]
        p_b = self._resultados["B"]["profundidade"]

        # Casos de falha
        if c_a is None and c_b is None:
            self._controle.set_status("Ambos falharam!", "#E74C3C")
            self._controle.set_botoes_ativos(True)
            return
        if c_a is None:
            self._painel_b.marcar_vencedor()
            self._painel_b.marcar_eficiente()
            self._controle.set_status("B resolveu, A falhou!", "#27AE60")
            self._controle.set_botoes_ativos(True)
            return
        if c_b is None:
            self._painel_a.marcar_vencedor()
            self._painel_a.marcar_eficiente()
            self._controle.set_status("A resolveu, B falhou!", "#27AE60")
            self._controle.set_botoes_ativos(True)
            return

        # ⚡ Mais Eficiente — menor tempo de execução (calculado sempre)
        if t_a < t_b:
            self._painel_a.marcar_eficiente()
            status_ef = f"Mais eficiente: A ({t_a*1000:.2f} vs {t_b*1000:.2f} ms)"
        elif t_b < t_a:
            self._painel_b.marcar_eficiente()
            status_ef = f"Mais eficiente: B ({t_b*1000:.2f} vs {t_a*1000:.2f} ms)"
        else:
            self._painel_a.marcar_eficiente()
            self._painel_b.marcar_eficiente()
            status_ef = "Tempo idêntico!"

        # 🏆 Melhor Solução — menor profundidade; empate → vence o mais eficiente
        if p_a < p_b:
            self._painel_a.marcar_vencedor()
            status_sol = f"Melhor solução: A ({p_a} vs {p_b} passos)"
        elif p_b < p_a:
            self._painel_b.marcar_vencedor()
            status_sol = f"Melhor solução: B ({p_b} vs {p_a} passos)"
        elif t_a < t_b:
            self._painel_a.marcar_vencedor()
            status_sol = f"Soluções iguais ({p_a} passos) — A mais eficiente"
        elif t_b < t_a:
            self._painel_b.marcar_vencedor()
            status_sol = f"Soluções iguais ({p_a} passos) — B mais eficiente"
        else:
            self._painel_a.marcar_vencedor()
            self._painel_b.marcar_vencedor()
            status_sol = f"Empate total ({p_a} passos, tempo idêntico)"

        self._controle.set_status(f"{status_sol}\n{status_ef}", "#27AE60")
        self._controle.set_botoes_ativos(True)

    def _resetar(self):
        self._painel_a.limpar_metricas()
        self._painel_b.limpar_metricas()
        self._painel_a.resetar_destaque()
        self._painel_b.resetar_destaque()
        try:
            estado = self._controle.get_estado()
        except ValueError:
            estado = (1, 2, 3, 4, 0, 5, 7, 8, 6)
        self._painel_a.canvas.renderizar(estado)
        self._painel_b.canvas.renderizar(estado)
        self._controle.set_status("Escolha os algoritmos e inicie!", "#A0B0C0")
        self._controle.set_botoes_ativos(True)


if __name__ == "__main__":
    app = App()
    app.mainloop()