# Interface Duelo de Algoritmos — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implementar `interface.py` com GUI tkinter que coloca dois algoritmos de busca lado a lado resolvendo o mesmo 8-puzzle simultaneamente, com animação e comparação de métricas.

**Architecture:** Janela única tkinter dividida em três colunas: painel esquerdo (Algoritmo A), painel central (controles e input do tabuleiro), painel direito (Algoritmo B). Cada painel tem seu próprio canvas de tabuleiro animado e placar de métricas. Os algoritmos rodam em threads separadas para não bloquear a UI; ao terminar, a thread envia o resultado de volta via `queue.Queue` e o loop principal atualiza a animação com `after()`.

**Tech Stack:** Python 3, tkinter (stdlib), threading (stdlib), queue (stdlib), puzzle.py (existente)

## Global Constraints

- Apenas stdlib Python — sem matplotlib, numpy, PIL ou qualquer dependência externa
- Importar funções diretamente de `puzzle.py` (não modificar `puzzle.py`)
- Arquivo único: `interface.py` na raiz do projeto
- Compatível com o estado objetivo `(1,2,3,4,5,6,7,8,0)` já definido em `puzzle.py`
- Peça 0 representa o espaço vazio — renderizar como célula cinza sem número

---

## Estrutura de Arquivos

- **Criar:** `interface.py` — toda a lógica de UI, animação e orquestração do duelo

---

### Task 1: Canvas do Tabuleiro

**Files:**
- Create: `interface.py`

**Interfaces:**
- Consumes: nada (task inicial)
- Produces:
  - `class TabuleiroCancas(tk.Canvas)` — widget reutilizável
  - `TabuleiroCancas(parent, tamanho_celula=110)` — construtor
  - `TabuleiroCancas.renderizar(estado: tuple)` — desenha o estado do tabuleiro (9 peças)
  - `TabuleiroCancas.destacar_vencedor()` — pinta a borda do canvas de dourado

- [ ] **Step 1: Criar `interface.py` com a classe `TabuleiroCancas`**

```python
import tkinter as tk
from tkinter import font as tkfont

CORES = {
    "peca": "#4A90D9",
    "peca_texto": "#FFFFFF",
    "vazio": "#D0D0D0",
    "borda": "#2C3E50",
    "vencedor": "#F0C040",
}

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
            cor = CORES["vazio"] if peca == 0 else CORES["peca"]
            self.create_rectangle(x0, y0, x1, y1, fill=cor,
                                  outline=CORES["borda"], width=2)
            if peca != 0:
                cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
                self.create_text(cx, cy, text=str(peca),
                                 font=self._get_fonte(),
                                 fill=CORES["peca_texto"])

    def destacar_vencedor(self):
        self.config(highlightbackground=CORES["vencedor"], highlightthickness=6)
```

- [ ] **Step 2: Testar visualmente o canvas**

```bash
cd /home/felipecastelo/Documentos/TP2-8-puzzle-IA
python3 -c "
import tkinter as tk
from interface import TabuleiroCancas
root = tk.Tk()
root.title('Teste Canvas')
t = TabuleiroCancas(root)
t.pack(padx=20, pady=20)
t.renderizar((1,2,3,4,5,6,7,8,0))
root.mainloop()
"
```
Esperado: janela com tabuleiro 3x3 mostrando peças 1-8 coloridas em azul e célula vazia cinza.

- [ ] **Step 3: Commit**

```bash
git add interface.py
git commit -m "feat: adiciona TabuleiroCancas com renderizacao de estado do puzzle"
```

---

### Task 2: Painel de Algoritmo (seletor + métricas)

**Files:**
- Modify: `interface.py`

**Interfaces:**
- Consumes: `TabuleiroCancas.renderizar`, `TabuleiroCancas.destacar_vencedor`
- Produces:
  - `class PainelAlgoritmo(tk.Frame)` — painel completo de um lado do duelo
  - `PainelAlgoritmo(parent, titulo: str)` — construtor
  - `PainelAlgoritmo.canvas` — atributo `TabuleiroCancas`
  - `PainelAlgoritmo.algoritmo_selecionado()` → `str` — nome do algoritmo escolhido no dropdown
  - `PainelAlgoritmo.atualizar_metricas(nos: int, profundidade: int, tempo: float)` — preenche labels
  - `PainelAlgoritmo.limpar_metricas()` — reseta labels para "—"
  - `PainelAlgoritmo.marcar_vencedor()` — destaca visualmente e exibe "🏆 VENCEDOR!"
  - `PainelAlgoritmo.resetar_destaque()` — remove destaque de vencedor

- [ ] **Step 1: Adicionar `PainelAlgoritmo` em `interface.py`**

Adicionar após a classe `TabuleiroCancas`:

```python
ALGORITMOS = [
    "A* — Peças Fora (H1)",
    "A* — Manhattan (H2)",
    "A* — Euclidiana (H3)",
    "BFS (Largura)",
    "DFS (Profundidade)",
    "UCS (Custo Uniforme)",
    "Gulosa (Greedy)",
]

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

        def _par(label_txt):
            tk.Label(frame_metrics, text=label_txt, font=fonte_label,
                     fg="#A0B0C0", bg="#1E2A38").grid(sticky="w",
                     padx=8, pady=2)
            var = tk.StringVar(value="—")
            lbl = tk.Label(frame_metrics, textvariable=var,
                           font=fonte_valor, fg="#FFFFFF", bg="#1E2A38")
            lbl.grid(row=frame_metrics.grid_size()[1]-1, column=1,
                     sticky="w", padx=8, pady=2)
            return var

        self._var_nos = _par("Nós visitados:")
        self._var_prof = _par("Profundidade:")
        self._var_tempo = _par("Tempo (s):")

        self._label_vencedor = tk.Label(self, text="", font=tkfont.Font(
            family="Helvetica", size=16, weight="bold"),
            fg="#F0C040", bg="#1E2A38")
        self._label_vencedor.pack(pady=6)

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
        self.canvas.config(highlightbackground=CORES["borda"],
                           highlightthickness=4)

    def marcar_vencedor(self):
        self.canvas.destacar_vencedor()
        self._label_vencedor.config(text="🏆  VENCEDOR!")

    def resetar_destaque(self):
        self.canvas.config(highlightbackground=CORES["borda"],
                           highlightthickness=4)
        self._label_vencedor.config(text="")
```

- [ ] **Step 2: Testar visualmente o painel**

```bash
python3 -c "
import tkinter as tk
from interface import PainelAlgoritmo
root = tk.Tk()
root.configure(bg='#1E2A38')
root.title('Teste Painel')
p = PainelAlgoritmo(root, 'ALGORITMO A')
p.pack(padx=20, pady=20)
p.canvas.renderizar((1,2,3,4,5,6,7,8,0))
p.atualizar_metricas(42, 5, 0.0013)
root.mainloop()
"
```
Esperado: painel com dropdown de algoritmos, tabuleiro e métricas preenchidas.

- [ ] **Step 3: Commit**

```bash
git add interface.py
git commit -m "feat: adiciona PainelAlgoritmo com dropdown e display de metricas"
```

---

### Task 3: Painel Central de Controle (input + botões)

**Files:**
- Modify: `interface.py`

**Interfaces:**
- Consumes: nada de tasks anteriores (widget independente)
- Produces:
  - `class PainelControle(tk.Frame)`
  - `PainelControle(parent, on_iniciar: Callable, on_resetar: Callable)`
  - `PainelControle.get_estado()` → `tuple[int, ...]` — lê e valida os 9 números do campo de texto; levanta `ValueError` com mensagem amigável se inválido
  - `PainelControle.set_status(msg: str, cor: str)` — atualiza label de status
  - `PainelControle.set_botoes_ativos(ativo: bool)` — habilita/desabilita botão Iniciar

- [ ] **Step 1: Adicionar `PainelControle` em `interface.py`**

Adicionar após `PainelAlgoritmo`:

```python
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

        self._btn_resetar = tk.Button(
            self, text="↺  RESETAR", font=fonte_btn,
            bg="#2C3E50", fg="#A0B0C0", activebackground="#34495E",
            relief="flat", cursor="hand2", padx=16, pady=8,
            command=on_resetar)
        self._btn_resetar.pack(pady=4)

        self._status_var = tk.StringVar(value="Escolha os algoritmos e inicie!")
        tk.Label(self, textvariable=self._status_var, fg="#A0B0C0",
                 bg="#1E2A38", font=fonte_label,
                 wraplength=180, justify="center").pack(pady=(20, 4))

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
        # encontra o label de status e atualiza a cor
        for widget in self.winfo_children():
            if isinstance(widget, tk.Label) and widget.cget("textvariable") == str(self._status_var):
                widget.config(fg=cor)
                break

    def set_botoes_ativos(self, ativo: bool):
        estado = tk.NORMAL if ativo else tk.DISABLED
        self._btn_iniciar.config(state=estado)
```

- [ ] **Step 2: Testar visualmente o painel central**

```bash
python3 -c "
import tkinter as tk
from interface import PainelControle
root = tk.Tk()
root.configure(bg='#1E2A38')
p = PainelControle(root, on_iniciar=lambda: print('iniciar'), on_resetar=lambda: print('resetar'))
p.pack(padx=20, pady=20)
root.mainloop()
"
```
Esperado: painel com título "DUELO DE ALGORITMOS", campo de texto preenchido, botões verde e cinza.

- [ ] **Step 3: Commit**

```bash
git add interface.py
git commit -m "feat: adiciona PainelControle com input de tabuleiro e botoes"
```

---

### Task 4: Janela Principal + Layout

**Files:**
- Modify: `interface.py`

**Interfaces:**
- Consumes: `PainelAlgoritmo`, `PainelControle`
- Produces:
  - `class App(tk.Tk)` — janela principal
  - `App()` — construtor que monta o layout e conecta callbacks
  - bloco `if __name__ == "__main__"` que instancia e roda `App()`

- [ ] **Step 1: Adicionar `App` e entrypoint em `interface.py`**

Adicionar ao final do arquivo:

```python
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

        # Separador visual inferior
        sep = tk.Frame(self, bg="#2C3E50", height=2)
        sep.grid(row=1, column=0, columnspan=3, sticky="ew", padx=16)

        estado_padrao = (1, 2, 3, 4, 0, 5, 7, 8, 6)
        self._painel_a.canvas.renderizar(estado_padrao)
        self._painel_b.canvas.renderizar(estado_padrao)

    def _iniciar_duelo(self):
        pass  # implementado na Task 5

    def _resetar(self):
        pass  # implementado na Task 5


if __name__ == "__main__":
    app = App()
    app.mainloop()
```

- [ ] **Step 2: Testar layout completo**

```bash
python3 interface.py
```
Esperado: janela com três colunas — painel A à esquerda, controles no centro, painel B à direita; tabuleiros já renderizados com o estado padrão.

- [ ] **Step 3: Commit**

```bash
git add interface.py
git commit -m "feat: monta layout principal da janela com tres colunas"
```

---

### Task 5: Threading, Animação e Lógica do Duelo

**Files:**
- Modify: `interface.py`

**Interfaces:**
- Consumes:
  - `puzzle.busca_a_estrela(estado, heuristica)` → `(No, int, float)`
  - `puzzle.busca_bfs(estado)` → `(No, int, float)`
  - `puzzle.busca_dfs(estado)` → `(No, int, float)`
  - `puzzle.busca_custo_uniforme(estado)` → `(No, int, float)`
  - `puzzle.busca_gulosa(estado, heuristica)` → `(No, int, float)`
  - `puzzle.reconstruir_caminho_completo(no)` → `list[tuple[str, tuple]]`
  - `puzzle.tem_solucao(estado)` → `bool`
  - `puzzle.h1_pecas_fora`, `puzzle.h2_manhattan`, `puzzle.h3_euclidiana`
  - `PainelAlgoritmo.canvas.renderizar(estado)`
  - `PainelAlgoritmo.atualizar_metricas(nos, profundidade, tempo)`
  - `PainelAlgoritmo.marcar_vencedor()`
  - `PainelAlgoritmo.limpar_metricas()`
  - `PainelAlgoritmo.resetar_destaque()`
  - `PainelControle.get_estado()` → `tuple`
  - `PainelControle.set_status(msg, cor)`
  - `PainelControle.set_botoes_ativos(ativo)`
- Produces: duelo funcional com animação passo a passo sincronizada

- [ ] **Step 1: Adicionar imports e mapeamento de algoritmos no topo de `interface.py`**

Após os imports existentes (`import tkinter as tk` etc.), adicionar:

```python
import threading
import queue as _queue
import puzzle as _pz
```

Após a constante `ALGORITMOS`, adicionar:

```python
def _resolver(nome_algo: str, estado: tuple) -> tuple:
    """Retorna (caminho_completo, nos_visitados, profundidade, tempo)."""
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
```

- [ ] **Step 2: Substituir `_iniciar_duelo` e `_resetar` em `App`**

Substituir os métodos placeholder na classe `App`:

```python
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
        self._tempo_a = self._resultados["A"]["tempo"]
        self._tempo_b = self._resultados["B"]["tempo"]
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

        if c_a is None and c_b is None:
            self._controle.set_status("Ambos falharam!", "#E74C3C")
        elif c_a is None:
            self._painel_b.marcar_vencedor()
            self._controle.set_status("Algoritmo B venceu!", "#27AE60")
        elif c_b is None:
            self._painel_a.marcar_vencedor()
            self._controle.set_status("Algoritmo A venceu!", "#27AE60")
        elif t_a < t_b:
            self._painel_a.marcar_vencedor()
            self._controle.set_status(
                f"A venceu por {(t_b - t_a)*1000:.2f} ms!", "#27AE60")
        elif t_b < t_a:
            self._painel_b.marcar_vencedor()
            self._controle.set_status(
                f"B venceu por {(t_a - t_b)*1000:.2f} ms!", "#27AE60")
        else:
            self._controle.set_status("Empate perfeito!", "#F39C12")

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
```

- [ ] **Step 3: Testar o duelo completo**

```bash
python3 interface.py
```

Fluxo a testar:
1. Deixar os algoritmos padrão (A* H1 vs A* H1) e clicar "INICIAR DUELO" — animação deve rodar e mostrar "Empate perfeito!" ou margem mínima
2. Mudar Algoritmo B para "BFS (Largura)" e iniciar — A* deve vencer no tempo, borda dourada aparece no vencedor
3. Mudar Algoritmo B para "DFS (Profundidade)" com puzzle difícil — DFS pode demorar visivelmente mais
4. Clicar "RESETAR" — tabuleiros voltam ao estado inicial, labels resetam

- [ ] **Step 4: Commit**

```bash
git add interface.py
git commit -m "feat: implementa threading, animacao passo a passo e logica do duelo"
```

---

## Self-Review

**Cobertura do spec:**
- [x] Dois tabuleiros lado a lado → `PainelAlgoritmo` × 2
- [x] Algoritmos rodam simultaneamente → `threading.Thread` por lado
- [x] Animação passo a passo → `_anim_passo` com `after(350)`
- [x] Placar de métricas → `atualizar_metricas`
- [x] Destaque do vencedor → `marcar_vencedor` (borda dourada + label 🏆)
- [x] Input customizável → `PainelControle.get_estado()`
- [x] Validação do tabuleiro → `tem_solucao` + check de set/tamanho
- [x] Apenas stdlib → `tkinter`, `threading`, `queue`

**Placeholders:** nenhum TBD encontrado.

**Consistência de tipos:** `_resolver` retorna `(caminho, nos, profundidade, tempo)` em ordem — `_thread_resolver` desestrutura na mesma ordem e passa para `_fila.put` como tupla de 5 elementos — `_verificar_fila` desestrutura os mesmos 5 elementos. Consistente.

**Nomes:** `PainelAlgoritmo.limpar_metricas()` e `resetar_destaque()` são chamados separadamente em `_resetar` — ambos existem na classe. `marcar_vencedor()` chama `canvas.destacar_vencedor()` que existe em `TabuleiroCancas`. Consistente.