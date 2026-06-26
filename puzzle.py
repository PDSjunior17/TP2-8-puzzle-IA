import time
import heapq
import math
from collections import deque


ESTADO_OBJETIVO = (1, 2, 3, 4, 5, 6, 7, 8, 0)

POSICOES_ALVO = {
    1: (0, 0), 2: (0, 1), 3: (0, 2),
    4: (1, 0), 5: (1, 1), 6: (1, 2),
    7: (2, 0), 8: (2, 1), 0: (2, 2)
}

#verificando se o tabuleiro tem solução
def tem_solucao(estado):
    inversoes = 0
    estado_sem_zero = [peca for peca in estado if peca != 0]
    
    for i in range(len(estado_sem_zero)):
        for j in range(i + 1, len(estado_sem_zero)):
            if estado_sem_zero[i] > estado_sem_zero[j]:
                inversoes += 1
                
    return inversoes % 2 == 0

#gera os movimentos válidos
def gerar_sucessores(estado):
    sucessores = []
    idx_vazio = estado.index(0)
    linha, coluna = idx_vazio // 3, idx_vazio % 3
    
    movimentos = [
        ("CIMA", -1, 0),
        ("BAIXO", 1, 0),
        ("ESQUERDA", 0, -1),
        ("DIREITA", 0, 1)
    ]
    
    for acao, d_linha, d_coluna in movimentos:
        nova_linha, nova_coluna = linha + d_linha, coluna + d_coluna
        
        if 0 <= nova_linha <= 2 and 0 <= nova_coluna <= 2:
            novo_idx_vazio = nova_linha * 3 + nova_coluna
            novo_estado = list(estado)
            novo_estado[idx_vazio], novo_estado[novo_idx_vazio] = novo_estado[novo_idx_vazio], novo_estado[idx_vazio]
            sucessores.append((acao, tuple(novo_estado)))
            
    return sucessores

#impimi o estado do tabuleiro
def imprimir_tabuleiro(estado):
    print("+---+---+---+")
    for i in range(0, 9, 3):
        linha = estado[i:i+3]
        linha_fmt = [str(x) if x != 0 else " " for x in linha]
        print(f"| {linha_fmt[0]} | {linha_fmt[1]} | {linha_fmt[2]} |")
        print("+---+---+---+")

#classe do nó e rastreamento
class No:
    def __init__(self, estado, pai=None, acao=None, profundidade=0):
        self.estado = estado
        self.pai = pai
        self.acao = acao
        self.profundidade = profundidade

#função que retorna a lista de ações e os estados até a solução
def reconstruir_caminho_completo(no_objetivo):
    caminho = []
    no_atual = no_objetivo
    while no_atual.pai is not None:
        caminho.append((no_atual.acao, no_atual.estado))
        no_atual = no_atual.pai
    caminho.reverse()
    return caminho

#heurísticas
def h1_pecas_fora(estado):
    return sum(1 for i in range(9) if estado[i] != 0 and estado[i] != ESTADO_OBJETIVO[i])

def h2_manhattan(estado):
    distancia = 0
    for i in range(9):
        peca = estado[i]
        if peca != 0:
            linha_atual, coluna_atual = i // 3, i % 3
            linha_alvo, coluna_alvo = POSICOES_ALVO[peca]
            distancia += abs(linha_atual - linha_alvo) + abs(coluna_atual - coluna_alvo)
    return distancia

def h3_euclidiana(estado):
    distancia = 0
    for i in range(9):
        peca = estado[i]
        if peca != 0:
            linha_atual, coluna_atual = i // 3, i % 3
            linha_alvo, coluna_alvo = POSICOES_ALVO[peca]
            distancia += math.sqrt((linha_atual - linha_alvo)**2 + (coluna_atual - coluna_alvo)**2)
    return distancia

#algoritmos de busca
def busca_a_estrela(estado_inicial, heuristica):
    inicio_tempo = time.time()
    no_inicial = No(estado_inicial)
    
    if estado_inicial == ESTADO_OBJETIVO:
        return no_inicial, 0, time.time() - inicio_tempo

    fronteira = []
    contador = 0
    heapq.heappush(fronteira, (heuristica(estado_inicial), contador, no_inicial))
    melhor_g = {estado_inicial: 0}
    nos_visitados = 0

    while fronteira:
        _, _, no_atual = heapq.heappop(fronteira)
        nos_visitados += 1

        if no_atual.estado == ESTADO_OBJETIVO:
            return no_atual, nos_visitados, time.time() - inicio_tempo

        for acao, estado_sucessor in gerar_sucessores(no_atual.estado):
            novo_g = no_atual.profundidade + 1
            if estado_sucessor not in melhor_g or novo_g < melhor_g[estado_sucessor]:
                melhor_g[estado_sucessor] = novo_g
                f_sucessor = novo_g + heuristica(estado_sucessor)
                no_filho = No(estado_sucessor, no_atual, acao, novo_g)
                contador += 1
                heapq.heappush(fronteira, (f_sucessor, contador, no_filho))

    return None, nos_visitados, time.time() - inicio_tempo

def busca_bfs(estado_inicial):
    inicio_tempo = time.time()
    no_inicial = No(estado_inicial)
    
    if estado_inicial == ESTADO_OBJETIVO:
        return no_inicial, 0, time.time() - inicio_tempo

    fronteira = deque([no_inicial])
    explorados = set([estado_inicial])
    nos_visitados = 0

    while fronteira:
        no_atual = fronteira.popleft()
        nos_visitados += 1

        if no_atual.estado == ESTADO_OBJETIVO:
            return no_atual, nos_visitados, time.time() - inicio_tempo

        for acao, estado_sucessor in gerar_sucessores(no_atual.estado):
            if estado_sucessor not in explorados:
                explorados.add(estado_sucessor)
                no_filho = No(estado_sucessor, no_atual, acao, no_atual.profundidade + 1)
                fronteira.append(no_filho)

    return None, nos_visitados, time.time() - inicio_tempo

def busca_dfs(estado_inicial):
    inicio_tempo = time.time()
    no_inicial = No(estado_inicial)
    
    fronteira = [no_inicial]
    explorados = set()
    nos_visitados = 0

    while fronteira:
        no_atual = fronteira.pop()
        nos_visitados += 1

        if no_atual.estado == ESTADO_OBJETIVO:
            return no_atual, nos_visitados, time.time() - inicio_tempo

        if no_atual.estado not in explorados:
            explorados.add(no_atual.estado)
            for acao, estado_sucessor in gerar_sucessores(no_atual.estado):
                if estado_sucessor not in explorados:
                    no_filho = No(estado_sucessor, no_atual, acao, no_atual.profundidade + 1)
                    fronteira.append(no_filho)

    return None, nos_visitados, time.time() - inicio_tempo

def busca_custo_uniforme(estado_inicial):
    inicio_tempo = time.time()
    no_inicial = No(estado_inicial)
    
    if estado_inicial == ESTADO_OBJETIVO:
        return no_inicial, 0, time.time() - inicio_tempo

    fronteira = []
    contador = 0
    heapq.heappush(fronteira, (0, contador, no_inicial))
    melhor_g = {estado_inicial: 0}
    nos_visitados = 0

    while fronteira:
        _, _, no_atual = heapq.heappop(fronteira)
        nos_visitados += 1

        if no_atual.estado == ESTADO_OBJETIVO:
            return no_atual, nos_visitados, time.time() - inicio_tempo

        for acao, estado_sucessor in gerar_sucessores(no_atual.estado):
            novo_g = no_atual.profundidade + 1
            if estado_sucessor not in melhor_g or novo_g < melhor_g[estado_sucessor]:
                melhor_g[estado_sucessor] = novo_g
                no_filho = No(estado_sucessor, no_atual, acao, novo_g)
                contador += 1
                heapq.heappush(fronteira, (novo_g, contador, no_filho))

    return None, nos_visitados, time.time() - inicio_tempo

def busca_gulosa(estado_inicial, heuristica):
    inicio_tempo = time.time()
    no_inicial = No(estado_inicial)
    
    if estado_inicial == ESTADO_OBJETIVO:
        return no_inicial, 0, time.time() - inicio_tempo

    fronteira = []
    contador = 0
    heapq.heappush(fronteira, (heuristica(estado_inicial), contador, no_inicial))
    explorados = set([estado_inicial])
    nos_visitados = 0

    while fronteira:
        _, _, no_atual = heapq.heappop(fronteira)
        nos_visitados += 1

        if no_atual.estado == ESTADO_OBJETIVO:
            return no_atual, nos_visitados, time.time() - inicio_tempo

        for acao, estado_sucessor in gerar_sucessores(no_atual.estado):
            if estado_sucessor not in explorados:
                explorados.add(estado_sucessor)
                no_filho = No(estado_sucessor, no_atual, acao, no_atual.profundidade + 1)
                contador += 1
                heapq.heappush(fronteira, (heuristica(estado_sucessor), contador, no_filho))

    return None, nos_visitados, time.time() - inicio_tempo


#interface
def ler_estado_usuario():
    while True:
        try:
            entrada = input("\nDigite os 9 números do tabuleiro separados por espaço (Use 0 para o espaço vazio):\nExemplo: 1 2 3 4 5 6 0 7 8\n> ")
            numeros = [int(x) for x in entrada.strip().split()]
            if len(numeros) == 9 and set(numeros) == set(range(9)):
                return tuple(numeros)
            else:
                print("Erro: Você deve digitar exatamente os números de 0 a 8, sem repetições.")
        except ValueError:
            print("Erro: Digite apenas números inteiros separados por espaço.")

def main():
    print("="*50)
    print(" RESOLVEDOR DE 8-PUZZLE - INTELIGÊNCIA ARTIFICIAL ")
    print("="*50)
    
    estado_inicial = ler_estado_usuario()
    print("\nEstado Inicial:")
    imprimir_tabuleiro(estado_inicial)
    
    if not tem_solucao(estado_inicial):
        print("\n[!] AVISO: Esta configuração inicial NÃO TEM SOLUÇÃO (inversões ímpares).")
        return

    print("\nEscolha o algoritmo de busca:")
    print("1 - A* com Heurística: Peças Fora do Lugar (H1)")
    print("2 - A* com Heurística: Distância de Manhattan (H2)")
    print("3 - A* com Heurística: Distância Euclidiana (H3)")
    print("4 - Busca em Largura (BFS)")
    print("5 - Busca em Profundidade (DFS) - Aviso: Pode demorar muito")
    print("6 - Busca de Custo Uniforme (UCS)")
    print("7 - Busca Gulosa (Greedy) com Distância de Manhattan")
    
    escolha = input("\n> ")
    
    print("\nProcessando... aguarde.\n")
    
    no_solucao = None
    visitados = 0
    tempo = 0
    
    if escolha == '1':
        no_solucao, visitados, tempo = busca_a_estrela(estado_inicial, h1_pecas_fora)
    elif escolha == '2':
        no_solucao, visitados, tempo = busca_a_estrela(estado_inicial, h2_manhattan)
    elif escolha == '3':
        no_solucao, visitados, tempo = busca_a_estrela(estado_inicial, h3_euclidiana)
    elif escolha == '4':
        no_solucao, visitados, tempo = busca_bfs(estado_inicial)
    elif escolha == '5':
        no_solucao, visitados, tempo = busca_dfs(estado_inicial)
    elif escolha == '6':
        no_solucao, visitados, tempo = busca_custo_uniforme(estado_inicial)
    elif escolha == '7':
        no_solucao, visitados, tempo = busca_gulosa(estado_inicial, h2_manhattan)
    else:
        print("Opção inválida.")
        return

    if no_solucao:
        caminho_completo = reconstruir_caminho_completo(no_solucao)
        acoes_apenas = [acao for acao, _ in caminho_completo]
        
        print("="*40)
        print(" RELATÓRIO DE EXECUÇÃO ")
        print("="*40)
        print(f"Caminho da Solução: {acoes_apenas}")
        print(f"Profundidade da Solução: {no_solucao.profundidade} movimentos")
        print(f"Número de Nós Visitados: {visitados}")
        print(f"Tempo de Execução: {tempo:.6f} segundos")
        print("="*40)
        
        ver_passos = input("\nDeseja visualizar o caminho passo a passo? (s/n): ")
        if ver_passos.lower() == 's':
            print("\nESTADO INICIAL")
            imprimir_tabuleiro(estado_inicial)
            for passo, (acao, estado) in enumerate(caminho_completo, 1):
                print(f"\nPasso {passo}: Mover espaço vazio para {acao}")
                imprimir_tabuleiro(estado)
                time.sleep(0.5)
    else:
        print("Nenhuma solução encontrada.")

if __name__ == "__main__":
    main()