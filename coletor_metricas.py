import csv
import puzzle as jp

def executar_coleta():
    print("="*50)
    print(" INICIANDO COLETA AUTOMATIZADA DE MÉTRICAS ")
    print("="*50)
    print("Isso pode levar alguns minutos dependendo do algoritmo DFS.\n")

    # Definimos 3 níveis de dificuldade garantidos de terem solução
    tabuleiros_teste = {
        "Fácil (2 movimentos)": (1, 2, 3, 4, 5, 6, 0, 7, 8),
        "Médio (5 movimentos)": (1, 2, 3, 4, 0, 5, 7, 8, 6),
        "Difícil (10 movimentos)": (0, 1, 3, 4, 2, 5, 7, 8, 6)
    }

    # Mapeando os nomes dos algoritmos para as funções importadas do puzzle.py
    algoritmos = [
        ("A* (H1 - Peças Fora)", lambda est: jp.busca_a_estrela(est, jp.h1_pecas_fora)),
        ("A* (H2 - Manhattan)", lambda est: jp.busca_a_estrela(est, jp.h2_manhattan)),
        ("A* (H3 - Euclidiana)", lambda est: jp.busca_a_estrela(est, jp.h3_euclidiana)),
        ("BFS (Busca em Largura)", jp.busca_bfs),
        ("DFS (Busca em Profundidade)", jp.busca_dfs),
        ("UCS (Busca de Custo Uniforme)", jp.busca_custo_uniforme),
        ("Gulosa (Greedy c/ Manhattan)", lambda est: jp.busca_gulosa(est, jp.h2_manhattan))
    ]

    resultados = []

    for nome_dificuldade, estado in tabuleiros_teste.items():
        print(f"Testando Tabuleiro: {nome_dificuldade}")
        
        for nome_algo, funcao_busca in algoritmos:
            # Imprime sem pular linha para mostrar o status dinamicamente
            print(f"  -> Rodando {nome_algo}... ", end="", flush=True)
            
            # Executa a busca
            no_solucao, nos_visitados, tempo_exec = funcao_busca(estado)
            
            if no_solucao:
                profundidade = no_solucao.profundidade
                print(f"OK! ({tempo_exec:.4f}s)")
            else:
                profundidade = "Falha"
                print("FALHA!")

            # Salva a linha de dados no dicionário
            resultados.append({
                "Dificuldade": nome_dificuldade,
                "Algoritmo": nome_algo,
                "Tempo (s)": round(tempo_exec, 6),
                "Nós Visitados": nos_visitados,
                "Profundidade da Solução": profundidade
            })
        print("-" * 40)

    # Exportando tudo para um arquivo CSV
    nome_arquivo_csv = "resultados_8puzzle.csv"
    
    with open(nome_arquivo_csv, mode="w", newline="", encoding="utf-8") as arquivo:
        campos = ["Dificuldade", "Algoritmo", "Tempo (s)", "Nós Visitados", "Profundidade da Solução"]
        escritor = csv.DictWriter(arquivo, fieldnames=campos)
        
        escritor.writeheader()
        escritor.writerows(resultados)

    print(f"\n Coleta concluída! Resultados salvos no arquivo: {nome_arquivo_csv}")
    

if __name__ == "__main__":
    executar_coleta()