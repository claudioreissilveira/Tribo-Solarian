"""
TRIBO SOLARIAN | FIAP ON - Ciência da Computação | Fase 4 |
SIGIC - Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia |

Integrantes:
    Cláudio Roberto Grillo Reis Silveira | RM575353
    Vitor Lima Montiel | RM575458
    Wallace Gabriel Américo Albuquerque | RM575435
    Victor Augusto dos Santos Souza | RM576021
    Thales Martins Oliveira Barros | RM574664

SIGIC - Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia:

Representação computacional da infraestrutura da colônia. Os oito
módulos da base são os vértices de um grafo não direcionado e ponderado. Os
corredores técnicos, com cabo de energia e fibra de dados, são as arestas, e o
peso de cada aresta é a distância do cabo em metros. O sistema consulta os
módulos, explora a rede com BFS e DFS, calcula caminhos mínimos com Dijkstra,
detecta conexões críticas, simula situações operacionais e distribui a energia
do armazenamento central por prioridade, com indicadores de eficiência, modelos
matemáticos e critérios de sustentabilidade e governança.

Dados, parâmetros e critérios: documentacao_complementar.pdf.
Mapa visual da rede: rede_colonia.pdf.

Como executar:

python codigo_fonte.py

Organização do código:
    Parte 0  - Bibliotecas e configuração
    Parte 1  - Parâmetros de energia, comunicação e classificação
    Parte 2  - Módulos, ligações e cenários
    Parte 3  - Estruturas de dados da colônia
    Parte 4  - Entrada de dados validada
    Parte 5  - Exploração da rede com BFS e DFS
    Parte 6  - Caminhos mínimos com Dijkstra e otimização de rotas
    Parte 7  - Conexões e módulos críticos
    Parte 8  - Distribuição de energia e rede inteligente
    Parte 9  - Modelagem matemática e otimização
    Parte 10 - Sustentabilidade, governança e expansão
    Parte 11 - Exibição no terminal
    Parte 12 - Menus
    Parte 13 - Exemplos de execução, conferências e ponto de entrada
"""

# Parte 0 - Bibliotecas e configuração

import math

# Distância infinita do Dijkstra, representada por um número grande (Cap 3).
INFINITO = 10 ** 9

# Valores de energia menores que a tolerância são tratados como zero.
TOLERANCIA = 0.000001

# Largura das linhas no terminal.
LARGURA = 100


# Parte 1 - Parâmetros de energia, comunicação e classificação

# Parâmetros de energia (seção 8.1). P: parâmetro da equipe, M: valor calculado, R: referência.
ENERGIA_PADRAO = {
    "potencia_pico_kw": 120,            # P, potência de pico do campo solar (Fase 3)
    "fator_solar": 1.00,                # P, fração da geração disponível no cenário
    "duracao_dia_h": 12.33,             # M, dia claro, metade do sol
    "capacidade_kwh": 1000,             # P, banco de baterias do ENE-01, dimensionado para a noite
    "carga_inicial_percentual": 55,     # P, nível do banco ao nascer do Sol
    "reserva_minima_percentual": 20,    # P, preserva as baterias e só atende a prioridade 1
    "perda_por_metro": 0.0001,          # P, coeficiente alfa, 1% a cada 100 m de cabo
    "tempo_salto_ms": 5,                # P, tempo de transmissão por ligação
}

DURACAO_SOL_H = 24.66              # R, duração do sol marciano em horas, segundo a NASA
PASSO_SIMULACAO_H = 0.01           # P, passo da simulação do banco, em horas
TAXA_CRESCIMENTO_MENSAL = 0.02     # P, crescimento do consumo por mês (seção 7.1)
MARGEM_COBERTURA = 1.10            # P, margem de 10% da geração sobre a demanda (seção 8.1)

# Faixas de classificação (seções 8.1 e 8.2).
LIMIAR_COBERTURA_VERDE = 1.10
LIMIAR_COBERTURA_AMARELO = 1.00
LIMIAR_BANCO_VERDE = 50            # percentual da capacidade do banco central
LIMIAR_BANCO_AMARELO = 20
LIMIAR_EFICIENCIA_VERDE = 0.97
LIMIAR_EFICIENCIA_AMARELO = 0.95

# Texto exibido junto com cada classificação.
LEITURAS_COBERTURA = {"verde": "margem de geração", "amarelo": "atendimento com margem pequena",
                      "vermelho": "déficit no sol"}
LEITURAS_BANCO = {"verde": "reserva confortável", "amarelo": "reserva em uso",
                  "vermelho": "reserva mínima em uso"}
LEITURAS_EFICIENCIA = {"verde": "perda baixa", "amarelo": "perda moderada", "vermelho": "perda elevada"}

# Comunicação (seção 3.3): atualizações por minuto e limite de saltos até o CTR-01 de cada classe.
COMUNICACAO = {"alta": (60, 2), "média": (12, 3), "baixa": (2, 4)}
CLASSES_COMUNICACAO = ("alta", "média", "baixa")

# Status aceitos (seção 3.4).
STATUS_VALIDOS = ("ativo", "em manutenção", "em alerta")

# Critério de cada prioridade (seção 3.2).
CRITERIOS_PRIORIDADE = {
    1: "suporte imediato à vida e fonte da rede",
    2: "coordenação da rede e comunicação",
    3: "produção, tolera interrupções curtas",
    4: "pesquisa, atividade adiável",
}

# Módulos de referência da rede.
MODULO_FONTE = "ENE-01"       # origem das rotas de energia
MODULO_CONTROLE = "CTR-01"    # referência das rotas de comunicação


# Parte 2 - Módulos, ligações e cenários

# Módulos da base (seção 3): id, nome, função, consumo, prioridade, armazenamento, comunicação e status.
MODULOS_BASE = (
    ("ENE-01", "Armazenamento de energia", "Armazena a energia do campo solar e alimenta a rede",
     15, 1, 1000, "alta", "ativo"),
    ("OXI-01", "Produção de oxigênio", "Gera e distribui oxigênio para a base",
     290, 1, 30, "alta", "ativo"),
    ("HAB-01", "Habitação", "Acomoda a tripulação e mantém o suporte básico à vida",
     130, 1, 40, "alta", "ativo"),
    ("MED-01", "Suporte médico", "Atendimento médico e monitoramento da saúde da tripulação",
     45, 1, 25, "alta", "ativo"),
    ("CTR-01", "Centro de controle", "Monitora e gerencia as operações da colônia",
     40, 2, 10, "alta", "ativo"),
    ("COM-01", "Comunicação", "Troca de dados entre os módulos e comunicação com a Terra",
     30, 2, 10, "alta", "ativo"),
    ("AGR-01", "Agricultura", "Produz alimentos e apoia a sustentabilidade da colônia",
     220, 3, 20, "média", "ativo"),
    ("LAB-01", "Laboratório científico", "Pesquisas e análises de materiais e condições marcianas",
     70, 4, 5, "baixa", "ativo"),
)

# Ligações da rede (seção 4.1): origem, destino e distância do cabo em metros.
LIGACOES_BASE = (
    ("ENE-01", "OXI-01", 185),
    ("ENE-01", "HAB-01", 235),
    ("ENE-01", "AGR-01", 225),
    ("ENE-01", "CTR-01", 360),
    ("OXI-01", "HAB-01", 60),
    ("OXI-01", "AGR-01", 135),
    ("HAB-01", "MED-01", 40),
    ("HAB-01", "CTR-01", 85),
    ("MED-01", "CTR-01", 65),
    ("CTR-01", "COM-01", 120),
    ("COM-01", "AGR-01", 160),
    ("CTR-01", "LAB-01", 110),
)

# Módulo da expansão citada no Cap 1 e suas ligações (seção 8.4).
MODULO_EXPANSAO = ("PRC-01", "Processamento de recursos", "Processa recursos locais para a expansão da colônia",
                   120, 3, 10, "média", "ativo")
LIGACOES_EXPANSAO = (("ENE-01", "PRC-01", 210), ("AGR-01", "PRC-01", 170))

# Cenários (seção 8.4). Guardam só os dados de entrada. Os resultados são calculados pelo sistema.
CENARIOS = {
    "NORMAL": {"descricao": "Operação de referência", "fator_solar": 1.00,
               "status": {}, "consumo": {}, "interrompidas": [], "expansao": False},
    "TEMPESTADE": {"descricao": "Tempestade de poeira, geração solar reduzida a 10%", "fator_solar": 0.10,
                   "status": {}, "consumo": {}, "interrompidas": [], "expansao": False},
    "FALHA_LIGACAO": {"descricao": "Ligação entre HAB-01 e MED-01 interrompida", "fator_solar": 1.00,
                      "status": {}, "consumo": {}, "interrompidas": [("HAB-01", "MED-01")], "expansao": False},
    "MANUTENCAO_CONTROLE": {"descricao": "Centro de controle CTR-01 em manutenção", "fator_solar": 1.00,
                            "status": {"CTR-01": "em manutenção"}, "consumo": {}, "interrompidas": [],
                            "expansao": False},
    "ALERTA_MEDICO": {"descricao": "MED-01 em alerta, consumo elevado para 70 kWh/sol", "fator_solar": 1.00,
                      "status": {"MED-01": "em alerta"}, "consumo": {"MED-01": 70}, "interrompidas": [],
                      "expansao": False},
    "EXPANSAO": {"descricao": "Inclusão do módulo PRC-01, Processamento de recursos", "fator_solar": 1.00,
                 "status": {}, "consumo": {}, "interrompidas": [], "expansao": True},
}

# Ordem dos cenários no menu.
ORDEM_CENARIOS = ["NORMAL", "TEMPESTADE", "FALHA_LIGACAO", "MANUTENCAO_CONTROLE", "ALERTA_MEDICO", "EXPANSAO"]


# Parte 3 - Estruturas de dados da colônia

# Cadastro de um módulo. Id, nome e função ficam em uma tupla, porque não mudam.
def criar_modulo(dados):
    id_modulo = dados[0]
    nome = dados[1]
    funcao = dados[2]
    consumo = dados[3]
    prioridade = dados[4]
    armazenamento = dados[5]
    comunicacao = dados[6]
    status = dados[7]
    return {
        "dados_fixos": (id_modulo, nome, funcao),
        "consumo_kwh_sol": consumo,
        "prioridade": prioridade,
        "armazenamento_kwh": armazenamento,
        "comunicacao": comunicacao,
        "status": status,
    }


# Estado da colônia: módulos, ordem dos vértices, ligações, ligações interrompidas e energia.
def criar_estado():
    estado = {"modulos": {}, "ordem": [], "ligacoes": [], "interrompidas": [], "energia": {},
              "cenario": "NORMAL", "alterado": False}
    for dados in MODULOS_BASE:
        estado["modulos"][dados[0]] = criar_modulo(dados)
        estado["ordem"].append(dados[0])
    for ligacao in LIGACOES_BASE:
        estado["ligacoes"].append(ligacao)
    for campo in ENERGIA_PADRAO:
        estado["energia"][campo] = ENERGIA_PADRAO[campo]
    return estado


# Inclui um módulo novo e as ligações dele.
def incluir_modulo(estado, dados, ligacoes):
    estado["modulos"][dados[0]] = criar_modulo(dados)
    estado["ordem"].append(dados[0])
    for ligacao in ligacoes:
        estado["ligacoes"].append(ligacao)


# Monta o estado de um cenário a partir da base padrão.
def aplicar_cenario(nome):
    estado = criar_estado()
    cenario = CENARIOS[nome]
    estado["cenario"] = nome
    estado["energia"]["fator_solar"] = cenario["fator_solar"]
    for id_modulo in cenario["status"]:
        estado["modulos"][id_modulo]["status"] = cenario["status"][id_modulo]
    for id_modulo in cenario["consumo"]:
        estado["modulos"][id_modulo]["consumo_kwh_sol"] = cenario["consumo"][id_modulo]
    for par in cenario["interrompidas"]:
        estado["interrompidas"].append(par)
    if cenario["expansao"]:
        incluir_modulo(estado, MODULO_EXPANSAO, LIGACOES_EXPANSAO)
    return estado


# Cópia do estado, para testar uma mudança sem alterar a rede em uso.
def copiar_estado(estado):
    copia = {"modulos": {}, "ordem": [], "ligacoes": [], "interrompidas": [], "energia": {},
             "cenario": estado["cenario"], "alterado": estado["alterado"]}
    for id_modulo in estado["ordem"]:
        original = estado["modulos"][id_modulo]
        copia["modulos"][id_modulo] = {
            "dados_fixos": original["dados_fixos"],
            "consumo_kwh_sol": original["consumo_kwh_sol"],
            "prioridade": original["prioridade"],
            "armazenamento_kwh": original["armazenamento_kwh"],
            "comunicacao": original["comunicacao"],
            "status": original["status"],
        }
        copia["ordem"].append(id_modulo)
    for ligacao in estado["ligacoes"]:
        copia["ligacoes"].append(ligacao)
    for par in estado["interrompidas"]:
        copia["interrompidas"].append(par)
    for campo in estado["energia"]:
        copia["energia"][campo] = estado["energia"][campo]
    return copia


def nome_modulo(estado, id_modulo):
    return estado["modulos"][id_modulo]["dados_fixos"][1]


# Módulo em manutenção fica fora das rotas (seção 3.4).
def modulo_disponivel(estado, id_modulo):
    return estado["modulos"][id_modulo]["status"] != "em manutenção"


# Verifica se a ligação entre dois módulos foi interrompida.
def ligacao_interrompida(estado, origem, destino):
    for par in estado["interrompidas"]:
        if par[0] == origem and par[1] == destino:
            return True
        if par[0] == destino and par[1] == origem:
            return True
    return False


# Ligação em uso: não interrompida e com os dois módulos fora de manutenção.
def ligacao_em_uso(estado, ligacao):
    if ligacao_interrompida(estado, ligacao[0], ligacao[1]):
        return False
    return modulo_disponivel(estado, ligacao[0]) and modulo_disponivel(estado, ligacao[1])


# Lista de adjacência: cada módulo guarda os vizinhos e a distância até eles.
def montar_adjacencia(estado):
    adjacencia = {}
    for id_modulo in estado["ordem"]:
        if modulo_disponivel(estado, id_modulo):
            adjacencia[id_modulo] = {}
    for ligacao in estado["ligacoes"]:
        if ligacao_em_uso(estado, ligacao):
            origem = ligacao[0]
            destino = ligacao[1]
            # Grafo não direcionado: a ligação vale nos dois sentidos.
            adjacencia[origem][destino] = ligacao[2]
            adjacencia[destino][origem] = ligacao[2]
    return adjacencia


# Matriz de adjacência: distância em metros, ou 0 sem ligação (Cap 3).
def montar_matriz(estado, adjacencia):
    matriz = []
    for id_linha in estado["ordem"]:
        linha = []
        for id_coluna in estado["ordem"]:
            distancia = 0
            if id_linha in adjacencia:
                if id_coluna in adjacencia[id_linha]:
                    distancia = adjacencia[id_linha][id_coluna]
            linha.append(distancia)
        matriz.append(linha)
    return matriz


# Confere se a matriz é simétrica e tem a diagonal zerada.
def matriz_simetrica(matriz):
    for linha in range(len(matriz)):
        if matriz[linha][linha] != 0:
            return False
        for coluna in range(len(matriz)):
            if matriz[linha][coluna] != matriz[coluna][linha]:
                return False
    return True


# Atende primeiro a prioridade 1. Em caso de empate, segue a ordem do ID.
def vem_antes(estado, primeiro, segundo):
    prioridade_primeiro = estado["modulos"][primeiro]["prioridade"]
    prioridade_segundo = estado["modulos"][segundo]["prioridade"]
    if prioridade_primeiro != prioridade_segundo:
        return prioridade_primeiro < prioridade_segundo
    return primeiro < segundo


# Ordenação por inserção dos módulos na ordem de atendimento.
def ordenar_por_prioridade(estado):
    ordenados = []
    for id_modulo in estado["ordem"]:
        posicao = len(ordenados)
        while posicao > 0 and vem_antes(estado, id_modulo, ordenados[posicao - 1]):
            posicao -= 1
        ordenados.insert(posicao, id_modulo)
    return ordenados


# Comprimento total dos cabos em uso. Cada ligação é contada uma vez.
def comprimento_cabos(adjacencia):
    total = 0
    for origem in adjacencia:
        for destino in adjacencia[origem]:
            if origem < destino:
                total += adjacencia[origem][destino]
    return total


def contar_ligacoes_em_uso(estado):
    total = 0
    for ligacao in estado["ligacoes"]:
        if ligacao_em_uso(estado, ligacao):
            total += 1
    return total


# Parte 4 - Entrada de dados validada

# Converte texto em número. Aceita vírgula. Devolve None se o valor for inválido.
def converter_numero(texto):
    texto = texto.strip().replace(",", ".")
    try:
        valor = float(texto)
    except ValueError:
        return None
    if not math.isfinite(valor):
        return None
    return valor


# Lê um número dentro dos limites. Enter mantém o valor atual.
def ler_numero(mensagem, minimo, maximo, atual):
    while True:
        texto = input(mensagem + " [" + str(minimo) + " a " + str(maximo) + ", atual " + str(atual) + "]: ")
        if texto.strip() == "":
            return atual
        valor = converter_numero(texto)
        if valor is None:
            print("  Entrada inválida. Digite um número, com ponto ou vírgula.")
        elif valor < minimo or valor > maximo:
            print("  Valor fora do intervalo permitido.")
        else:
            return valor


# Lê uma opção de menu.
def ler_opcao(mensagem, minimo, maximo):
    while True:
        texto = input(mensagem).strip()
        if texto.isdecimal() and len(texto) <= 3:
            numero = int(texto)
            if numero >= minimo and numero <= maximo:
                return numero
        print("  Opção inválida. Digite um número de " + str(minimo) + " a " + str(maximo) + ".")


# Lê o ID de um módulo cadastrado. Enter usa o valor padrão, quando houver.
def ler_modulo(estado, mensagem, padrao):
    while True:
        texto = input(mensagem).strip().upper()
        if texto == "" and padrao != "":
            return padrao
        if texto in estado["modulos"]:
            return texto
        print("  Módulo não encontrado. Identificadores cadastrados: " + ", ".join(estado["ordem"]) + ".")


# Lê um texto com tamanho mínimo e máximo.
def ler_texto(mensagem, minimo, maximo):
    while True:
        texto = input(mensagem).strip()
        if len(texto) >= minimo and len(texto) <= maximo:
            return texto
        print("  Texto inválido. Use de " + str(minimo) + " a " + str(maximo) + " caracteres.")


# Lê uma confirmação S ou N.
def confirmar(mensagem):
    while True:
        resposta = input(mensagem + " (S/N): ").strip().upper()
        if resposta == "S":
            return True
        if resposta == "N":
            return False
        print("  Responda com S ou N.")


# ID no formato TIPO-NN: três letras, hífen e dois dígitos.
def id_valido(texto):
    if len(texto) != 6:
        return False
    if texto[3] != "-":
        return False
    return texto[0:3].isalpha() and texto[4:6].isdigit()


# Confere uma ligação nova. Devolve o erro, ou texto vazio se a ligação estiver correta.
def validar_ligacao(ligacoes, origem, destino, distancia):
    if origem == destino:
        return "Um módulo não pode ser ligado a ele mesmo."
    for ligacao in ligacoes:
        if ligacao[0] == origem and ligacao[1] == destino:
            return "A ligação entre " + origem + " e " + destino + " já existe."
        if ligacao[0] == destino and ligacao[1] == origem:
            return "A ligação entre " + origem + " e " + destino + " já existe."
    if distancia <= 0:
        return "A distância deve ser maior que zero."
    if distancia != int(distancia):
        return "A distância deve ser um número inteiro de metros."
    return ""


def pausar():
    input("\nPressione Enter para continuar...")


# Parte 5 - Exploração da rede com BFS e DFS

# BFS (Cap 3): visita a rede em camadas a partir da origem, com uma fila.
def busca_largura(adjacencia, origem):
    resultado = {"ordem": [], "saltos": {}, "anterior": {}}
    if origem not in adjacencia:
        return resultado
    # A fila é uma lista. O índice frente indica o próximo módulo a sair.
    fila = [origem]
    frente = 0
    resultado["saltos"][origem] = 0
    resultado["anterior"][origem] = None
    while frente < len(fila):
        atual = fila[frente]
        frente += 1
        resultado["ordem"].append(atual)
        for vizinho in adjacencia[atual]:
            # Cada módulo entra na fila uma única vez.
            if vizinho not in resultado["saltos"]:
                resultado["saltos"][vizinho] = resultado["saltos"][atual] + 1
                resultado["anterior"][vizinho] = atual
                fila.append(vizinho)
    return resultado


# DFS com recursão (Cap 3). O dicionário marca os módulos visitados.
def busca_profundidade(adjacencia, atual, visitados):
    visitados[atual] = True
    for vizinho in adjacencia[atual]:
        if vizinho not in visitados:
            busca_profundidade(adjacencia, vizinho, visitados)
    return visitados


# Componentes conexas: cada DFS iniciada em um módulo não visitado forma um grupo.
def componentes_conexas(adjacencia):
    componentes = []
    visitados = {}
    for id_modulo in adjacencia:
        if id_modulo not in visitados:
            alcancados = busca_profundidade(adjacencia, id_modulo, {})
            grupo = list(alcancados)
            for membro in grupo:
                visitados[membro] = True
            componentes.append(grupo)
    return componentes


# Monta o caminho do destino até a origem, seguindo o anterior de cada módulo.
def montar_caminho(anterior, destino):
    caminho = []
    atual = destino
    while atual is not None:
        caminho.insert(0, atual)
        atual = anterior[atual]
    return caminho


# Módulos que a BFS não alcança a partir da origem.
def modulos_sem_rota(adjacencia, origem):
    largura = busca_largura(adjacencia, origem)
    sem_rota = []
    for id_modulo in adjacencia:
        if id_modulo not in largura["saltos"]:
            sem_rota.append(id_modulo)
    return sem_rota


# Agrupa os módulos da BFS pelo número de saltos.
def camadas_da_busca(largura):
    camadas = []
    for id_modulo in largura["ordem"]:
        saltos = largura["saltos"][id_modulo]
        while len(camadas) <= saltos:
            camadas.append([])
        camadas[saltos].append(id_modulo)
    return camadas


# Parte 6 - Caminhos mínimos com Dijkstra e otimização de rotas

# Dijkstra (Cap 3): menor distância da origem até cada módulo.
def dijkstra(adjacencia, origem):
    distancias = {}
    anterior = {}
    visitados = {}
    for id_modulo in adjacencia:
        distancias[id_modulo] = INFINITO
        anterior[id_modulo] = None
    if origem not in adjacencia:
        return {"distancias": distancias, "anterior": anterior}
    distancias[origem] = 0
    while len(visitados) < len(adjacencia):
        # Escolhe o módulo não visitado com a menor distância.
        atual = None
        for id_modulo in adjacencia:
            if id_modulo not in visitados:
                if atual is None or distancias[id_modulo] < distancias[atual]:
                    atual = id_modulo
        if distancias[atual] == INFINITO:
            break
        visitados[atual] = True
        # Atualiza o vizinho quando o caminho pelo módulo atual é mais curto.
        for vizinho in adjacencia[atual]:
            nova_distancia = distancias[atual] + adjacencia[atual][vizinho]
            if nova_distancia < distancias[vizinho]:
                distancias[vizinho] = nova_distancia
                anterior[vizinho] = atual
    return {"distancias": distancias, "anterior": anterior}


# Distância total de um caminho.
def distancia_do_caminho(adjacencia, caminho):
    total = 0
    for posicao in range(len(caminho) - 1):
        total += adjacencia[caminho[posicao]][caminho[posicao + 1]]
    return total


# Eficiência de uma rota: 1 - alfa × D (seção 7.2).
def eficiencia_da_rota(alfa, distancia):
    return 1 - alfa * distancia


# Rota de menor distância entre dois módulos, com perda, eficiência e a rota da BFS.
def calcular_rota(estado, origem, destino):
    rota = {"origem": origem, "destino": destino, "existe": False, "motivo": "", "caminho": [],
            "distancia": 0, "eficiencia": 0, "demanda": 0, "enviada": 0, "perda": 0, "saltos": 0,
            "tempo_ms": 0, "alertas": [], "caminho_bfs": [], "distancia_bfs": 0, "eficiencia_bfs": 0}
    if not modulo_disponivel(estado, origem):
        rota["motivo"] = "O módulo de origem " + origem + " está em manutenção e fica fora das rotas."
        return rota
    if not modulo_disponivel(estado, destino):
        rota["motivo"] = "O módulo de destino " + destino + " está em manutenção e fica fora das rotas."
        return rota
    adjacencia = montar_adjacencia(estado)
    caminhos = dijkstra(adjacencia, origem)
    if caminhos["distancias"][destino] == INFINITO:
        rota["motivo"] = "Não há ligação em uso que conecte " + origem + " a " + destino + "."
        return rota
    alfa = estado["energia"]["perda_por_metro"]
    rota["caminho"] = montar_caminho(caminhos["anterior"], destino)
    rota["distancia"] = caminhos["distancias"][destino]
    rota["eficiencia"] = eficiencia_da_rota(alfa, rota["distancia"])
    # Com 1 - alfa × D <= 0, o modelo de perda não vale (seção 7.2).
    if rota["eficiencia"] <= 0:
        rota["motivo"] = ("A rota de " + str(rota["distancia"]) + " m fica fora do domínio do modelo de perda "
                          + "(1 - alfa × D <= 0).")
        return rota
    rota["existe"] = True
    rota["demanda"] = estado["modulos"][destino]["consumo_kwh_sol"]
    # Energia que sai da origem para entregar a demanda do destino.
    rota["enviada"] = rota["demanda"] / rota["eficiencia"]
    rota["perda"] = rota["enviada"] - rota["demanda"]
    rota["saltos"] = len(rota["caminho"]) - 1
    rota["tempo_ms"] = rota["saltos"] * estado["energia"]["tempo_salto_ms"]
    # Rota que passa por módulo em alerta recebe aviso (seção 3.4).
    for id_modulo in rota["caminho"]:
        if estado["modulos"][id_modulo]["status"] == "em alerta":
            rota["alertas"].append(id_modulo)
    # Rota com menos ligações, pela BFS, para comparação.
    largura = busca_largura(adjacencia, origem)
    rota["caminho_bfs"] = montar_caminho(largura["anterior"], destino)
    rota["distancia_bfs"] = distancia_do_caminho(adjacencia, rota["caminho_bfs"])
    rota["eficiencia_bfs"] = eficiencia_da_rota(alfa, rota["distancia_bfs"])
    return rota


# Parte 7 - Conexões e módulos críticos

# Cópia da lista de adjacência sem uma ligação.
def adjacencia_sem_ligacao(adjacencia, origem, destino):
    copia = {}
    for id_modulo in adjacencia:
        copia[id_modulo] = {}
        for vizinho in adjacencia[id_modulo]:
            retirada = False
            if id_modulo == origem and vizinho == destino:
                retirada = True
            if id_modulo == destino and vizinho == origem:
                retirada = True
            if not retirada:
                copia[id_modulo][vizinho] = adjacencia[id_modulo][vizinho]
    return copia


# Cópia da lista de adjacência sem um módulo e as ligações dele.
def adjacencia_sem_modulo(adjacencia, retirado):
    copia = {}
    for id_modulo in adjacencia:
        if id_modulo != retirado:
            copia[id_modulo] = {}
            for vizinho in adjacencia[id_modulo]:
                if vizinho != retirado:
                    copia[id_modulo][vizinho] = adjacencia[id_modulo][vizinho]
    return copia


# Conexões críticas: ligações cuja retirada divide a rede em mais partes.
def conexoes_criticas(adjacencia):
    partes_antes = len(componentes_conexas(adjacencia))
    criticas = []
    for origem in adjacencia:
        for destino in adjacencia[origem]:
            # Testa cada ligação uma única vez.
            if origem < destino:
                teste = adjacencia_sem_ligacao(adjacencia, origem, destino)
                if len(componentes_conexas(teste)) > partes_antes:
                    criticas.append((origem, destino))
    return criticas


# Módulos críticos: módulos cuja retirada divide a rede em mais partes.
def modulos_criticos(adjacencia):
    partes_antes = len(componentes_conexas(adjacencia))
    criticos = []
    for id_modulo in adjacencia:
        teste = adjacencia_sem_modulo(adjacencia, id_modulo)
        if len(componentes_conexas(teste)) > partes_antes:
            criticos.append(id_modulo)
    return criticos


# Módulos que perdem a rota até o ENE-01 por causa de uma retirada.
def afetados_pela_retirada(adjacencia, adjacencia_teste):
    sem_rota_antes = modulos_sem_rota(adjacencia, MODULO_FONTE)
    afetados = []
    if MODULO_FONTE not in adjacencia_teste:
        return afetados
    for id_modulo in modulos_sem_rota(adjacencia_teste, MODULO_FONTE):
        if id_modulo not in sem_rota_antes:
            afetados.append(id_modulo)
    return afetados


# Conexões críticas que deixam módulos de prioridade 1 ou 2 sem rota. Cada item: origem, destino e afetado.
def criticas_que_afetam_vitais(estado, adjacencia, criticas):
    vitais = []
    for par in criticas:
        teste = adjacencia_sem_ligacao(adjacencia, par[0], par[1])
        for afetado in afetados_pela_retirada(adjacencia, teste):
            if estado["modulos"][afetado]["prioridade"] <= 2:
                vitais.append((par[0], par[1], afetado))
    return vitais


# Parte 8 - Distribuição de energia e rede inteligente

# Geração do sol, área sob a parábola: G = (2/3) × P_max × f × T (seção 7.3).
def geracao_do_sol(potencia_pico, fator_solar, duracao_dia):
    return (2 / 3) * potencia_pico * fator_solar * duracao_dia


# Classificação da cobertura (seção 8.1).
def classificar_cobertura(cobertura):
    if cobertura is None:
        return "não aplicável"
    if cobertura >= LIMIAR_COBERTURA_VERDE:
        return "verde"
    if cobertura >= LIMIAR_COBERTURA_AMARELO:
        return "amarelo"
    return "vermelho"


# Classificação do nível do banco central, em percentual (seção 8.1).
def classificar_banco(nivel):
    if nivel >= LIMIAR_BANCO_VERDE:
        return "verde"
    if nivel >= LIMIAR_BANCO_AMARELO:
        return "amarelo"
    return "vermelho"


# Classificação da eficiência de uma rota ou da rede (seção 8.2).
def classificar_eficiencia(eficiencia):
    if eficiencia is None:
        return "não aplicável"
    if eficiencia >= LIMIAR_EFICIENCIA_VERDE:
        return "verde"
    if eficiencia >= LIMIAR_EFICIENCIA_AMARELO:
        return "amarelo"
    return "vermelho"


# Linha inicial de um módulo na tabela de distribuição.
def nova_linha_distribuicao(id_modulo, modulo):
    return {"id": id_modulo, "prioridade": modulo["prioridade"], "demanda": 0, "necessaria": 0, "distancia": 0,
            "eficiencia": 0, "enviada": 0, "entregue": 0, "local": 0, "falta": 0, "caminho": [],
            "situacao": "", "motivo": ""}


# Distribui a energia do sol e repete o cálculo até o excedente do banco se estabilizar.
def distribuir_energia(estado):
    excedente = 0
    resultado = alocar_energia(estado, excedente)
    repeticoes = 0
    while repeticoes < 10:
        potencia_consumo = resultado["enviado_total"] / DURACAO_SOL_H
        banco = simular_banco(estado["energia"], potencia_consumo, resultado["banco_inicial"])
        if abs(banco["excedente"] - excedente) < 0.01:
            break
        excedente = banco["excedente"]
        resultado = alocar_energia(estado, excedente)
        repeticoes += 1
    resultado["banco_no_sol"] = banco
    resultado["potencia_consumo"] = potencia_consumo
    if banco["deficit"] > TOLERANCIA:
        cortar_deficit(estado, resultado, banco["deficit"])
    return resultado


# Atende os módulos por prioridade com a energia do sol, conforme as regras da seção 8.3.
def alocar_energia(estado, excedente):
    energia = estado["energia"]
    alfa = energia["perda_por_metro"]
    adjacencia = montar_adjacencia(estado)
    rotas = dijkstra(adjacencia, MODULO_FONTE)
    geracao = geracao_do_sol(energia["potencia_pico_kw"], energia["fator_solar"], energia["duracao_dia_h"])
    capacidade = energia["capacidade_kwh"]
    banco_inicial = capacidade * energia["carga_inicial_percentual"] / 100
    reserva_minima = capacidade * energia["reserva_minima_percentual"] / 100

    # Regra 1: energia livre = geração - excedente + banco acima da reserva mínima.
    if banco_inicial > reserva_minima:
        livre = geracao - excedente + banco_inicial - reserva_minima
        reserva = reserva_minima
    else:
        livre = geracao - excedente
        reserva = banco_inicial

    resultado = {"geracao": geracao, "banco_inicial": banco_inicial, "reserva_minima": reserva_minima,
                 "livre_inicial": livre, "excedente": excedente, "deficit": 0, "linhas": []}

    # Regra 2: atendimento por prioridade e, no empate, por ID.
    for id_modulo in ordenar_por_prioridade(estado):
        modulo = estado["modulos"][id_modulo]
        linha = nova_linha_distribuicao(id_modulo, modulo)
        distancia = INFINITO
        if id_modulo in rotas["distancias"]:
            distancia = rotas["distancias"][id_modulo]
        eficiencia = eficiencia_da_rota(alfa, distancia)

        if modulo["status"] == "em manutenção":
            linha["situacao"] = "em manutenção"
            linha["motivo"] = "módulo isolado para reparo, consumo zero no sol"

        elif distancia == INFINITO or eficiencia <= 0:
            # Regra 6: sem rota válida até o ENE-01, o módulo usa somente a reserva local.
            linha["demanda"] = modulo["consumo_kwh_sol"]
            linha["necessaria"] = linha["demanda"]
            linha["local"] = min(linha["demanda"], modulo["armazenamento_kwh"])
            linha["falta"] = linha["demanda"] - linha["local"]
            linha["situacao"] = "sem rota, déficit de " + format(linha["falta"], ".1f") + " kWh"
            if distancia == INFINITO:
                linha["motivo"] = "nenhuma ligação em uso até o ENE-01, somente a reserva local"
            else:
                linha["motivo"] = ("rota de " + str(distancia) + " m fora do domínio do modelo de perda, "
                                   + "somente a reserva local")

        else:
            # Regra 3: a energia segue a rota do Dijkstra, com a perda da seção 7.2.
            linha["demanda"] = modulo["consumo_kwh_sol"]
            linha["distancia"] = distancia
            linha["eficiencia"] = eficiencia
            linha["necessaria"] = linha["demanda"] / eficiencia
            linha["caminho"] = montar_caminho(rotas["anterior"], id_modulo)
            enviada = min(linha["necessaria"], livre)
            livre -= enviada
            usou_reserva = False
            # Regra 5: a reserva mínima do banco completa somente a prioridade 1.
            if linha["necessaria"] - enviada > TOLERANCIA and modulo["prioridade"] == 1 and reserva > 0:
                complemento = min(linha["necessaria"] - enviada, reserva)
                reserva -= complemento
                enviada += complemento
                usou_reserva = True
            linha["enviada"] = enviada
            linha["entregue"] = enviada * eficiencia
            falta = linha["demanda"] - linha["entregue"]
            # Regra 4: o que faltar sai da reserva local do módulo.
            if falta > TOLERANCIA and id_modulo != MODULO_FONTE:
                linha["local"] = min(falta, modulo["armazenamento_kwh"])
                falta -= linha["local"]
            if falta < TOLERANCIA:
                falta = 0
            linha["falta"] = falta
            descrever_atendimento(linha, usou_reserva)

        resultado["linhas"].append(linha)

    # Regra 7: a sobra volta ao banco, até a capacidade.
    banco_final = livre + reserva
    if banco_final > capacidade:
        banco_final = capacidade
    resultado["banco_final"] = banco_final
    calcular_totais(resultado, capacidade)
    return resultado


# Situação e motivo de um módulo atendido pela rede, exibidos ao operador.
def descrever_atendimento(linha, usou_reserva):
    if linha["falta"] > 0:
        linha["situacao"] = "déficit de " + format(linha["falta"], ".1f") + " kWh"
        if linha["prioridade"] == 1:
            linha["motivo"] = "energia livre e reserva mínima esgotadas, reserva local insuficiente"
        else:
            linha["motivo"] = ("corte seletivo da prioridade " + str(linha["prioridade"])
                               + ", a reserva mínima atende só a prioridade 1")
    elif linha["local"] > 0:
        linha["situacao"] = "atendido com reserva local"
        linha["motivo"] = "energia da rede insuficiente, reserva local do módulo usada"
    elif usou_reserva:
        linha["situacao"] = "atendido com reserva mínima"
        linha["motivo"] = "prioridade 1, energia livre esgotada"
    else:
        linha["situacao"] = "atendido pela rede"
        linha["motivo"] = "energia disponível"


# Banco vazio antes da geração: corta a energia que faltou, da prioridade mais baixa para a mais alta.
def cortar_deficit(estado, resultado, deficit):
    restante = deficit
    posicao = len(resultado["linhas"]) - 1
    while posicao >= 0 and restante > TOLERANCIA:
        linha = resultado["linhas"][posicao]
        if linha["enviada"] > 0:
            corte = min(restante, linha["enviada"])
            restante -= corte
            linha["enviada"] -= corte
            linha["entregue"] = linha["enviada"] * linha["eficiencia"]
            falta = corte * linha["eficiencia"]
            # Regra 4: o que faltar sai da reserva local do módulo.
            if linha["id"] != MODULO_FONTE:
                disponivel = estado["modulos"][linha["id"]]["armazenamento_kwh"] - linha["local"]
                local = min(falta, disponivel)
                linha["local"] += local
                falta -= local
            linha["falta"] += falta
            if linha["falta"] > TOLERANCIA:
                linha["situacao"] = "déficit de " + format(linha["falta"], ".1f") + " kWh"
            else:
                linha["situacao"] = "atendido com reserva local"
            linha["motivo"] = ("banco central vazio antes da geração solar, corte da prioridade "
                               + str(linha["prioridade"]))
        posicao -= 1
    resultado["deficit"] = deficit
    resultado["banco_final"] = resultado["banco_no_sol"]["nivel_final"]
    calcular_totais(resultado, estado["energia"]["capacidade_kwh"])


# Soma as linhas da distribuição e calcula os indicadores. Sem denominador, o indicador não se aplica.
def calcular_totais(resultado, capacidade):
    resultado["demanda_total"] = 0
    resultado["demanda_com_perdas"] = 0
    resultado["enviado_total"] = 0
    resultado["entregue_total"] = 0
    resultado["local_total"] = 0
    resultado["falta_total"] = 0
    for linha in resultado["linhas"]:
        resultado["demanda_total"] += linha["demanda"]
        resultado["demanda_com_perdas"] += linha["necessaria"]
        resultado["enviado_total"] += linha["enviada"]
        resultado["entregue_total"] += linha["entregue"]
        resultado["local_total"] += linha["local"]
        resultado["falta_total"] += linha["falta"]
    resultado["perda_total"] = resultado["enviado_total"] - resultado["entregue_total"]
    resultado["nivel_final"] = 0
    if capacidade > 0:
        resultado["nivel_final"] = resultado["banco_final"] / capacidade * 100
    resultado["eficiencia"] = None
    if resultado["enviado_total"] > 0:
        resultado["eficiencia"] = resultado["entregue_total"] / resultado["enviado_total"]
    resultado["cobertura"] = None
    if resultado["demanda_com_perdas"] > 0:
        resultado["cobertura"] = resultado["geracao"] / resultado["demanda_com_perdas"]
    resultado["atendimento"] = atendimento_por_prioridade(resultado["linhas"])


# Percentual da demanda atendida em cada prioridade.
def atendimento_por_prioridade(linhas):
    atendimento = {}
    for prioridade in (1, 2, 3, 4):
        atendimento[prioridade] = {"demanda": 0, "atendida": 0, "percentual": None}
    for linha in linhas:
        prioridade = linha["prioridade"]
        atendimento[prioridade]["demanda"] += linha["demanda"]
        atendida = linha["entregue"] + linha["local"]
        atendimento[prioridade]["atendida"] += atendida
    for prioridade in atendimento:
        if atendimento[prioridade]["demanda"] > 0:
            percentual = atendimento[prioridade]["atendida"] / atendimento[prioridade]["demanda"] * 100
            atendimento[prioridade]["percentual"] = percentual
    return atendimento


# Saltos de cada módulo até o CTR-01, pela BFS, comparados ao limite da classe (seção 3.3).
def avaliar_comunicacao(estado, adjacencia):
    avaliacao = []
    largura = busca_largura(adjacencia, MODULO_CONTROLE)
    for id_modulo in estado["ordem"]:
        modulo = estado["modulos"][id_modulo]
        classe = modulo["comunicacao"]
        item = {"id": id_modulo, "classe": classe, "frequencia": COMUNICACAO[classe][0],
                "limite": COMUNICACAO[classe][1], "saltos": None, "tempo_ms": None, "situacao": "", "aviso": False}
        if not modulo_disponivel(estado, id_modulo):
            item["situacao"] = "em manutenção"
        elif MODULO_CONTROLE not in adjacencia:
            item["situacao"] = "sem monitoramento, CTR-01 em manutenção"
            item["aviso"] = True
        elif id_modulo not in largura["saltos"]:
            item["situacao"] = "sem rota de comunicação até o CTR-01"
            item["aviso"] = True
        else:
            item["saltos"] = largura["saltos"][id_modulo]
            item["tempo_ms"] = item["saltos"] * estado["energia"]["tempo_salto_ms"]
            if item["saltos"] <= item["limite"]:
                item["situacao"] = "dentro do limite"
            else:
                item["situacao"] = "acima do limite de saltos"
                item["aviso"] = True
        avaliacao.append(item)
    return avaliacao


# Reúne os indicadores de eficiência operacional da seção 5.2.
def calcular_indicadores(estado):
    adjacencia = montar_adjacencia(estado)
    largura = busca_largura(adjacencia, MODULO_FONTE)
    return {
        "adjacencia": adjacencia,
        "distribuicao": distribuir_energia(estado),
        "comunicacao": avaliar_comunicacao(estado, adjacencia),
        "alcancados": len(largura["ordem"]),
        "ativos": len(adjacencia),
        "criticas": conexoes_criticas(adjacencia),
        "criticos": modulos_criticos(adjacencia),
        "cabos": comprimento_cabos(adjacencia),
    }


# Parte 9 - Modelagem matemática e otimização

# C(t) = C_0 × (1 + r)^t, consumo depois de t meses (seção 7.1).
def consumo_projetado(consumo_inicial, taxa, meses):
    return consumo_inicial * (1 + taxa) ** meses


# C'(t) = C_0 × (1 + r)^t × ln(1 + r), variação do consumo por mês.
def derivada_consumo(consumo_inicial, taxa, meses):
    return consumo_inicial * (1 + taxa) ** meses * math.log(1 + taxa)


# t* = ln(G ÷ C_0) ÷ ln(1 + r), mês em que o consumo alcança a geração.
def mes_limite(consumo_inicial, geracao, taxa):
    if consumo_inicial <= 0 or geracao <= 0 or taxa <= 0:
        return None
    return math.log(geracao / consumo_inicial) / math.log(1 + taxa)


# P(t) = P_max × f × [1 - ((t - T/2) ÷ (T/2))²], zero fora do dia claro (seção 7.3).
def potencia_solar(energia, hora):
    duracao = energia["duracao_dia_h"]
    if hora < 0 or hora > duracao:
        return 0
    meio = duracao / 2
    pico = energia["potencia_pico_kw"] * energia["fator_solar"]
    return pico * (1 - ((hora - meio) / meio) ** 2)


# P'(t) = -2 × P_max × f × (t - T/2) ÷ (T/2)².
def derivada_potencia(energia, hora):
    meio = energia["duracao_dia_h"] / 2
    pico = energia["potencia_pico_kw"] * energia["fator_solar"]
    return -2 * pico * (hora - meio) / meio ** 2


# P''(t) = -2 × P_max × f ÷ (T/2)². Negativa: o ponto crítico é um máximo.
def segunda_derivada_potencia(energia):
    meio = energia["duracao_dia_h"] / 2
    pico = energia["potencia_pico_kw"] * energia["fator_solar"]
    return -2 * pico / meio ** 2


# Método do gradiente do Cap 4, adaptado à subida: t = t + passo × P'(t).
def pico_por_gradiente(energia, hora_inicial, passo, tolerancia, limite_iteracoes):
    hora = hora_inicial
    iteracoes = 0
    while iteracoes < limite_iteracoes:
        avanco = passo * derivada_potencia(energia, hora)
        # O método para quando o avanço fica menor que a tolerância, em horas.
        if abs(avanco) < tolerancia:
            break
        hora += avanco
        iteracoes += 1
    return {"hora": hora, "iteracoes": iteracoes}


# Passo do gradiente. Com 0,5 ÷ |P''|, cada iteração reduz à metade a distância até o pico.
def passo_gradiente(energia):
    curvatura = abs(segunda_derivada_potencia(energia))
    if curvatura == 0:
        return 0
    return 0.5 / curvatura


# Janela de excedente: instantes em que P(t) = P_c.
def janela_excedente(energia, potencia_consumo):
    pico = energia["potencia_pico_kw"] * energia["fator_solar"]
    if pico <= 0 or potencia_consumo >= pico:
        return None
    meio = energia["duracao_dia_h"] / 2
    metade_largura = meio * math.sqrt(1 - potencia_consumo / pico)
    return (meio - metade_largura, meio + metade_largura)


# Simula o banco central ao longo do sol (seção 7.3): dE/dt = P(t) - P_c, em passos de 0,01 h.
def simular_banco(energia, potencia_consumo, banco_inicial):
    capacidade = energia["capacidade_kwh"]
    passos = int(round(DURACAO_SOL_H / PASSO_SIMULACAO_H))
    nivel = banco_inicial
    simulacao = {"excedente": 0, "deficit": 0, "hora_cheio": None, "niveis": [(0, banco_inicial)],
                 "maximo": banco_inicial, "minimo": banco_inicial}
    for numero_passo in range(passos):
        # Usa a potência no meio do passo.
        hora_meio = (numero_passo + 0.5) * PASSO_SIMULACAO_H
        nivel += (potencia_solar(energia, hora_meio) - potencia_consumo) * PASSO_SIMULACAO_H
        if nivel > capacidade:
            simulacao["excedente"] += nivel - capacidade
            nivel = capacidade
            if simulacao["hora_cheio"] is None:
                simulacao["hora_cheio"] = (numero_passo + 1) * PASSO_SIMULACAO_H
        if nivel < 0:
            # Banco vazio: o consumo sem energia é registrado como déficit.
            simulacao["deficit"] -= nivel
            nivel = 0
        if nivel > simulacao["maximo"]:
            simulacao["maximo"] = nivel
        if nivel < simulacao["minimo"]:
            simulacao["minimo"] = nivel
        # Guarda o nível a cada hora, para a tabela do modelo.
        if (numero_passo + 1) % 100 == 0:
            simulacao["niveis"].append(((numero_passo + 1) * PASSO_SIMULACAO_H, nivel))
    simulacao["niveis"].append((DURACAO_SOL_H, nivel))
    simulacao["nivel_final"] = nivel
    return simulacao


# Excedente que as cargas adiáveis (prioridade 4) podem aproveitar com o banco cheio.
def aproveitamento_adiavel(distribuicao):
    adiavel = 0
    for linha in distribuicao["linhas"]:
        if linha["prioridade"] == 4:
            adiavel += linha["enviada"]
    return min(adiavel, distribuicao["excedente"])


# Potência de pico mínima para a cobertura verde com fator solar 1,00.
def potencia_pico_minima(demanda_com_perdas, duracao_dia):
    geracao_necessaria = MARGEM_COBERTURA * demanda_com_perdas
    return geracao_necessaria / ((2 / 3) * CENARIOS["NORMAL"]["fator_solar"] * duracao_dia)


# Parte 10 - Sustentabilidade, governança e expansão

# Registra um evento no histórico, com o motivo (governança).
def registrar_evento(historico, tipo, descricao, motivo):
    evento = {"numero": len(historico) + 1, "tipo": tipo, "descricao": descricao, "motivo": motivo}
    historico.append(evento)


# Confere os dados de um módulo proposto (seção 10.1).
def validar_dados_modulo(estado, dados, ligacoes):
    id_modulo = dados[0]
    nome = dados[1]
    funcao = dados[2]
    consumo = dados[3]
    prioridade = dados[4]
    armazenamento = dados[5]
    comunicacao = dados[6]
    if not id_valido(id_modulo):
        return "Identificador fora do formato TIPO-NN."
    if id_modulo in estado["modulos"]:
        return "O identificador " + id_modulo + " já está cadastrado."
    if len(nome) < 3 or len(funcao) < 3:
        return "Nome e função precisam estar preenchidos."
    if consumo < 0 or armazenamento < 0:
        return "Consumo e armazenamento não podem ser negativos."
    if prioridade < 1 or prioridade > 4:
        return "A prioridade deve ser um inteiro de 1 a 4."
    if comunicacao not in CLASSES_COMUNICACAO:
        return "Classe de comunicação inválida."
    if len(ligacoes) == 0:
        return "O módulo precisa de pelo menos uma ligação."
    for ligacao in ligacoes:
        if ligacao[0] not in estado["modulos"]:
            return "O módulo " + ligacao[0] + " da ligação não está cadastrado."
    return ""


# Avalia uma expansão pelos critérios da seção 9.2, sem alterar a rede em uso.
def avaliar_expansao(estado, dados, ligacoes):
    avaliacao = {"criterios": [], "aprovada": False, "indicadores": None, "potencia_minima": None,
                 "mes_limite": None}
    erro = validar_dados_modulo(estado, dados, ligacoes)
    if erro != "":
        avaliacao["criterios"].append(("Identificador único e dados dentro dos domínios", False, erro))
        return avaliacao
    avaliacao["criterios"].append(("Identificador único e dados dentro dos domínios", True, "dados conferidos"))

    # Rede de teste: cópia da rede em uso, com fator solar 1,00 e o módulo proposto.
    teste = copiar_estado(estado)
    teste["energia"]["fator_solar"] = CENARIOS["NORMAL"]["fator_solar"]
    incluir_modulo(teste, dados, ligacoes)
    indicadores = calcular_indicadores(teste)
    distribuicao = indicadores["distribuicao"]
    avaliacao["indicadores"] = indicadores
    avaliacao["criterios"].append(criterio_cobertura(distribuicao))
    avaliacao["criterios"].append(criterio_ligacoes(estado, dados, ligacoes))
    avaliacao["criterios"].append(criterio_eficiencia(distribuicao))
    avaliacao["criterios"].append(criterio_protecao(teste, indicadores))
    avaliacao["criterios"].append(criterio_rota(teste, dados[0]))

    aprovada = True
    for criterio in avaliacao["criterios"]:
        if not criterio[1]:
            aprovada = False
    avaliacao["aprovada"] = aprovada
    duracao = teste["energia"]["duracao_dia_h"]
    avaliacao["potencia_minima"] = potencia_pico_minima(distribuicao["demanda_com_perdas"], duracao)
    geracao_normal = geracao_do_sol(teste["energia"]["potencia_pico_kw"], CENARIOS["NORMAL"]["fator_solar"], duracao)
    avaliacao["mes_limite"] = mes_limite(distribuicao["demanda_com_perdas"], geracao_normal / MARGEM_COBERTURA,
                                         TAXA_CRESCIMENTO_MENSAL)
    return avaliacao


# Critério 2: cobertura verde com fator solar 1,00.
def criterio_cobertura(distribuicao):
    cobertura = distribuicao["cobertura"]
    classe = classificar_cobertura(cobertura)
    if cobertura is None:
        detalhe = "cobertura não aplicável"
    else:
        detalhe = "cobertura " + format(cobertura, ".3f") + ", " + classe
    return ("Cobertura maior ou igual a 1.10 com fator solar 1.00", classe == "verde", detalhe)


# Critério 3: prioridade 1 ou 2 com duas ligações com módulos fora de manutenção.
def criterio_ligacoes(estado, dados, ligacoes):
    prioridade = dados[4]
    if prioridade > 2:
        return ("Prioridade 1 ou 2 com pelo menos duas ligações", True, "não se aplica, prioridade " + str(prioridade))
    em_uso = 0
    for ligacao in ligacoes:
        if modulo_disponivel(estado, ligacao[0]):
            em_uso += 1
    detalhe = str(em_uso) + " ligação(ões) em uso para um módulo de prioridade " + str(prioridade)
    return ("Prioridade 1 ou 2 com pelo menos duas ligações", em_uso >= 2, detalhe)


# Critério 4: eficiência da rede na faixa verde.
def criterio_eficiencia(distribuicao):
    eficiencia = distribuicao["eficiencia"]
    classe = classificar_eficiencia(eficiencia)
    if eficiencia is None:
        detalhe = "eficiência não aplicável"
    else:
        detalhe = "eficiência " + format(eficiencia, ".3f") + ", " + classe
    return ("Eficiência da rede na faixa verde", classe == "verde", detalhe)


# Critério 5: nenhuma conexão crítica deixa módulos de prioridade 1 ou 2 sem rota.
def criterio_protecao(teste, indicadores):
    vitais = criticas_que_afetam_vitais(teste, indicadores["adjacencia"], indicadores["criticas"])
    if len(vitais) == 0:
        return ("Sem conexão crítica para módulos de prioridade 1 ou 2", True,
                "nenhuma conexão crítica afeta as prioridades 1 e 2")
    ultimo = vitais[len(vitais) - 1]
    detalhe = "a ligação " + ultimo[0] + " e " + ultimo[1] + " isola o módulo " + ultimo[2]
    return ("Sem conexão crítica para módulos de prioridade 1 ou 2", False, detalhe)


# Critério 6: o novo módulo tem rota de energia a partir do ENE-01.
def criterio_rota(teste, id_novo):
    rota = calcular_rota(teste, MODULO_FONTE, id_novo)
    if rota["existe"]:
        detalhe = texto_caminho(rota["caminho"]) + ", " + str(rota["distancia"]) + " m"
    else:
        detalhe = rota["motivo"]
    return ("Rota de energia do ENE-01 até o novo módulo", rota["existe"], detalhe)


# Compara os cenários da seção 8.4 e indica o mais eficiente (seção 7.4).
def comparar_cenarios():
    comparacao = {"linhas": [], "melhor": ""}
    melhor_eficiencia = -1
    for nome in ORDEM_CENARIOS:
        estado = aplicar_cenario(nome)
        distribuicao = distribuir_energia(estado)
        integral = distribuicao["falta_total"] < TOLERANCIA and distribuicao["local_total"] < TOLERANCIA
        verde = classificar_cobertura(distribuicao["cobertura"]) == "verde"
        elegivel = integral and verde and distribuicao["eficiencia"] is not None
        comparacao["linhas"].append({"nome": nome, "distribuicao": distribuicao, "elegivel": elegivel})
        if elegivel and distribuicao["eficiencia"] > melhor_eficiencia:
            melhor_eficiencia = distribuicao["eficiencia"]
            comparacao["melhor"] = nome
    return comparacao


# Parte 11 - Exibição no terminal

def linha(caractere):
    print(caractere * LARGURA)


def titulo(texto):
    print()
    linha("=")
    print(texto.upper())
    linha("=")


def subtitulo(texto):
    print()
    print(texto)
    linha("-")


# Imprime uma linha de tabela com colunas de largura fixa.
def imprimir_colunas(valores, larguras):
    texto = ""
    for posicao in range(len(valores)):
        texto += str(valores[posicao]).ljust(larguras[posicao])
    print(texto.rstrip())


def texto_caminho(caminho):
    return " -> ".join(caminho)


# Percentual de atendimento em texto.
def texto_percentual(percentual):
    if percentual is None:
        return "sem demanda"
    return format(percentual, ".1f") + "%"


# Cabeçalho do menu com o cenário em uso.
def mostrar_cabecalho(estado):
    titulo("SIGIC | Aurora Siger | Equipe Tribo Solarian")
    situacao = estado["cenario"]
    if estado["alterado"]:
        situacao += ", com alterações do operador"
    alertas = 0
    manutencao = 0
    for id_modulo in estado["ordem"]:
        if estado["modulos"][id_modulo]["status"] == "em alerta":
            alertas += 1
        if estado["modulos"][id_modulo]["status"] == "em manutenção":
            manutencao += 1
    print("Cenário em uso: " + situacao)
    print("Módulos: " + str(len(estado["ordem"])) + " | Ligações em uso: " + str(contar_ligacoes_em_uso(estado))
          + " | Em alerta: " + str(alertas) + " | Em manutenção: " + str(manutencao))


# Visualização da rede: ligações, lista de adjacência, matriz e camadas da BFS.
def mostrar_rede(estado):
    titulo("Visualizar a rede da colônia")
    adjacencia = montar_adjacencia(estado)
    matriz = montar_matriz(estado, adjacencia)
    print("Grafo não direcionado e ponderado: " + str(len(estado["ordem"])) + " módulos (vértices) e "
          + str(contar_ligacoes_em_uso(estado)) + " ligações em uso (arestas).")
    print("Peso das arestas: distância do cabo em metros. Mapa visual: rede_colonia.pdf.")

    subtitulo("Ligações da rede (lista de tuplas com origem, destino e distância)")
    imprimir_colunas(["Nº", "Ligação", "Distância", "Situação"], [5, 22, 12, 50])
    numero = 1
    for ligacao in estado["ligacoes"]:
        if ligacao_interrompida(estado, ligacao[0], ligacao[1]):
            situacao = "interrompida"
        elif not ligacao_em_uso(estado, ligacao):
            situacao = "fora de uso, módulo em manutenção"
        else:
            situacao = "em uso"
        imprimir_colunas([numero, ligacao[0] + " e " + ligacao[1], str(ligacao[2]) + " m", situacao],
                         [5, 22, 12, 50])
        numero += 1

    subtitulo("Lista de adjacência (dicionário de vizinhos e distâncias)")
    for id_modulo in estado["ordem"]:
        if id_modulo not in adjacencia:
            print(id_modulo + " -> em manutenção, fora da rede")
        elif len(adjacencia[id_modulo]) == 0:
            print(id_modulo + " -> sem ligações em uso")
        else:
            vizinhos = []
            for vizinho in adjacencia[id_modulo]:
                vizinhos.append(vizinho + " (" + str(adjacencia[id_modulo][vizinho]) + " m)")
            print(id_modulo + " -> " + ", ".join(vizinhos))

    subtitulo("Matriz de adjacência (distância em metros, 0 sem ligação)")
    larguras = [9]
    cabecalho = [""]
    for id_modulo in estado["ordem"]:
        cabecalho.append(id_modulo)
        larguras.append(8)
    imprimir_colunas(cabecalho, larguras)
    for posicao in range(len(matriz)):
        valores = [estado["ordem"][posicao]]
        for distancia in matriz[posicao]:
            valores.append(distancia)
        imprimir_colunas(valores, larguras)
    if matriz_simetrica(matriz):
        print("Matriz simétrica, porque as ligações valem nos dois sentidos.")
        print("Diagonal zerada, porque não há ligação de um módulo com ele mesmo.")

    subtitulo("Rede em camadas a partir do ENE-01 (BFS)")
    largura = busca_largura(adjacencia, MODULO_FONTE)
    camadas = camadas_da_busca(largura)
    for numero_camada in range(len(camadas)):
        print("Camada " + str(numero_camada) + ": " + ", ".join(camadas[numero_camada]))
    sem_rota = modulos_sem_rota(adjacencia, MODULO_FONTE)
    if len(sem_rota) > 0:
        print("Fora do alcance do ENE-01: " + ", ".join(sem_rota))
    print("Comprimento total de cabos em uso: " + str(comprimento_cabos(adjacencia)) + " m")


# Módulos que não estão ativos (seção 3.4).
def mostrar_alertas_modulos(estado):
    alertas = []
    for id_modulo in ordenar_por_prioridade(estado):
        status = estado["modulos"][id_modulo]["status"]
        if status != "ativo":
            alertas.append(id_modulo + " " + status)
    if len(alertas) > 0:
        print("ALERTAS: " + ", ".join(alertas))
    else:
        print("Sem alertas: todos os módulos estão ativos.")


# Tabela com os atributos de todos os módulos.
def mostrar_tabela_modulos(estado):
    larguras = [8, 26, 8, 11, 11, 13, 16]
    imprimir_colunas(["ID", "Módulo", "Prior.", "Consumo", "Armazen.", "Comunicação", "Status"], larguras)
    imprimir_colunas(["", "", "", "kWh/sol", "kWh", "", ""], larguras)
    for id_modulo in estado["ordem"]:
        modulo = estado["modulos"][id_modulo]
        imprimir_colunas([id_modulo, nome_modulo(estado, id_modulo), modulo["prioridade"],
                          format(modulo["consumo_kwh_sol"], ".1f"), format(modulo["armazenamento_kwh"], ".1f"),
                          modulo["comunicacao"], modulo["status"]], larguras)


# Resultado de uma rota calculada pelo Dijkstra.
def mostrar_rota(rota):
    if not rota["existe"]:
        print("Rota indisponível. " + rota["motivo"])
        return
    if rota["origem"] == rota["destino"]:
        print("Origem e destino são o mesmo módulo. Distância de 0 m.")
        return
    classe = classificar_eficiencia(rota["eficiencia"])
    print("Rota de menor distância (Dijkstra): " + texto_caminho(rota["caminho"]))
    print("Distância total: " + str(rota["distancia"]) + " m | Ligações: " + str(rota["saltos"])
          + " | Tempo de transmissão: " + str(rota["tempo_ms"]) + " ms")
    print("Eficiência da rota: " + format(rota["eficiencia"], ".4f") + " | " + classe + ", "
          + LEITURAS_EFICIENCIA[classe])
    print("Para entregar " + format(rota["demanda"], ".1f") + " kWh/sol ao " + rota["destino"] + ", saem "
          + format(rota["enviada"], ".2f") + " kWh/sol do " + rota["origem"] + ". Perda de "
          + format(rota["perda"], ".2f") + " kWh/sol.")
    for id_modulo in rota["alertas"]:
        print("AVISO: a rota passa pelo módulo " + id_modulo + ", que está em alerta.")
    # Comparação com a rota da BFS (seção 5.1).
    print("Rota com menos ligações (BFS): " + texto_caminho(rota["caminho_bfs"]) + ", "
          + str(len(rota["caminho_bfs"]) - 1) + " ligação(ões), " + str(rota["distancia_bfs"]) + " m")
    if rota["distancia_bfs"] > rota["distancia"]:
        texto = "Otimização: a rota do Dijkstra é " + str(rota["distancia_bfs"] - rota["distancia"]) + " m mais curta"
        if rota["eficiencia_bfs"] > 0:
            perda_bfs = rota["demanda"] / rota["eficiencia_bfs"] - rota["demanda"]
            texto += " e evita " + format(perda_bfs - rota["perda"], ".2f") + " kWh/sol de perda"
        print(texto + ".")
        saltos_bfs = len(rota["caminho_bfs"]) - 1
        if saltos_bfs < rota["saltos"]:
            print("A rota da BFS usa menos ligações e é usada na comunicação.")
        else:
            print("As duas rotas usam " + str(saltos_bfs) + " ligação(ões). A rota do Dijkstra serve à energia "
                  + "e à comunicação.")
    else:
        print("A rota com menos ligações coincide em distância com a rota do Dijkstra.")


# Detalhes de um módulo, com ligações, comunicação e rota de energia.
def mostrar_detalhe_modulo(estado, id_modulo):
    modulo = estado["modulos"][id_modulo]
    fixos = modulo["dados_fixos"]
    classe = modulo["comunicacao"]
    subtitulo(id_modulo + " | " + fixos[1])
    print("Dados fixos (tupla): " + str(fixos))
    print("Função: " + fixos[2])
    print("Prioridade operacional: " + str(modulo["prioridade"]) + ", "
          + CRITERIOS_PRIORIDADE[modulo["prioridade"]])
    print("Consumo energético: " + format(modulo["consumo_kwh_sol"], ".1f") + " kWh/sol, potência média de "
          + format(modulo["consumo_kwh_sol"] / DURACAO_SOL_H, ".2f") + " kW")
    if id_modulo == MODULO_FONTE:
        print("Capacidade de armazenamento: " + format(modulo["armazenamento_kwh"], ".1f")
              + " kWh no banco central de baterias")
    else:
        print("Capacidade de armazenamento: " + format(modulo["armazenamento_kwh"], ".1f") + " kWh de reserva local")
    print("Necessidade de comunicação: " + classe + ", " + str(COMUNICACAO[classe][0])
          + " atualizações por minuto, limite de " + str(COMUNICACAO[classe][1]) + " saltos até o CTR-01")
    print("Status operacional: " + modulo["status"])

    adjacencia = montar_adjacencia(estado)
    ligacoes = []
    for ligacao in estado["ligacoes"]:
        if ligacao[0] == id_modulo or ligacao[1] == id_modulo:
            vizinho = ligacao[0]
            if vizinho == id_modulo:
                vizinho = ligacao[1]
            texto = vizinho + " (" + str(ligacao[2]) + " m"
            if not ligacao_em_uso(estado, ligacao):
                texto += ", fora de uso"
            ligacoes.append(texto + ")")
    print("Ligações: " + ", ".join(ligacoes))

    if id_modulo not in adjacencia:
        print("Módulo em manutenção: fora das rotas de energia e de comunicação.")
        return
    for item in avaliar_comunicacao(estado, adjacencia):
        if item["id"] == id_modulo:
            if item["saltos"] is None:
                print("Comunicação até o CTR-01 (BFS): " + item["situacao"])
            else:
                print("Comunicação até o CTR-01 (BFS): " + str(item["saltos"]) + " salto(s), "
                      + str(item["tempo_ms"]) + " ms, " + item["situacao"])
    if id_modulo == MODULO_FONTE:
        print("Rota de energia: o ENE-01 é a origem das rotas de energia da colônia.")
    else:
        print()
        print("Rota de energia a partir do ENE-01, calculada automaticamente:")
        rota = calcular_rota(estado, MODULO_FONTE, id_modulo)
        mostrar_rota(rota)


# Resultado da BFS e da DFS a partir de um módulo.
def mostrar_exploracao(estado, origem):
    adjacencia = montar_adjacencia(estado)
    if origem not in adjacencia:
        print("O módulo " + origem + " está em manutenção e fica fora da rede.")
        return
    largura = busca_largura(adjacencia, origem)
    subtitulo("BFS, busca em largura a partir do " + origem + " (fila)")
    print("Ordem de visita: " + texto_caminho(largura["ordem"]))
    imprimir_colunas(["Módulo", "Saltos", "Tempo", "Alcançado a partir de"], [10, 9, 10, 30])
    for id_modulo in largura["ordem"]:
        anterior = largura["anterior"][id_modulo]
        if anterior is None:
            anterior = "origem"
        tempo = largura["saltos"][id_modulo] * estado["energia"]["tempo_salto_ms"]
        imprimir_colunas([id_modulo, largura["saltos"][id_modulo], str(tempo) + " ms", anterior], [10, 9, 10, 30])
    camadas = camadas_da_busca(largura)
    for numero_camada in range(len(camadas)):
        print("Camada " + str(numero_camada) + ": " + ", ".join(camadas[numero_camada]))

    subtitulo("DFS, busca em profundidade a partir do " + origem + " (recursão)")
    # As chaves do dicionário de visitados ficam na ordem de visita.
    visitados = busca_profundidade(adjacencia, origem, {})
    profundidade = list(visitados)
    print("Ordem de visita: " + texto_caminho(profundidade))
    componentes = componentes_conexas(adjacencia)
    print("Componentes conexas da rede: " + str(len(componentes)))
    for grupo in componentes:
        print("  Grupo: " + ", ".join(grupo))
    nao_alcancados = []
    for id_modulo in adjacencia:
        if id_modulo not in profundidade:
            nao_alcancados.append(id_modulo)
    if len(nao_alcancados) == 0:
        print("Todos os módulos ativos são alcançados a partir do " + origem + ".")
    else:
        print("Sem caminho a partir do " + origem + ": " + ", ".join(nao_alcancados))


# Conexões críticas, módulos críticos e os módulos afetados por cada retirada.
def mostrar_criticos(estado):
    adjacencia = montar_adjacencia(estado)
    print("Método: retirar cada ligação ou módulo e comparar, com DFS, a quantidade de componentes conexas.")
    criticas = conexoes_criticas(adjacencia)
    subtitulo("Conexões críticas (ligações cuja retirada separa a rede)")
    prioridades_protegidas = True
    if len(criticas) == 0:
        print("Nenhuma. Toda ligação em uso tem caminho alternativo.")
    for par in criticas:
        teste = adjacencia_sem_ligacao(adjacencia, par[0], par[1])
        afetados = afetados_pela_retirada(adjacencia, teste)
        texto = "nenhum módulo perde a rota até o ENE-01"
        if len(afetados) > 0:
            texto = "módulos sem rota até o ENE-01: " + ", ".join(afetados)
        print(par[0] + " e " + par[1] + ": " + texto)
        for afetado in afetados:
            if estado["modulos"][afetado]["prioridade"] <= 2:
                prioridades_protegidas = False

    criticos = modulos_criticos(adjacencia)
    subtitulo("Módulos críticos (módulos cuja retirada separa a rede)")
    if len(criticos) == 0:
        print("Nenhum. A retirada de um módulo não divide a rede em mais partes.")
    for id_modulo in criticos:
        teste = adjacencia_sem_modulo(adjacencia, id_modulo)
        afetados = afetados_pela_retirada(adjacencia, teste)
        texto = "a rede se divide"
        if len(afetados) > 0:
            texto = "módulos sem rota até o ENE-01: " + ", ".join(afetados)
        print(id_modulo + ": " + texto)

    # Módulos de prioridade 1 ou 2 que já estão sem rota.
    for id_modulo in modulos_sem_rota(adjacencia, MODULO_FONTE):
        if estado["modulos"][id_modulo]["prioridade"] <= 2:
            prioridades_protegidas = False
            print("AVISO: o " + id_modulo + ", de prioridade " + str(estado["modulos"][id_modulo]["prioridade"])
                  + ", já está sem rota até o ENE-01.")

    subtitulo("Leitura")
    total = contar_ligacoes_em_uso(estado)
    print("Ligações com caminho alternativo: " + str(total - len(criticas)) + " de " + str(total) + ".")
    if prioridades_protegidas:
        print("Os módulos de prioridade 1 e 2 mantêm rota até o ENE-01 na falha de qualquer ligação.")
    else:
        print("AVISO: há módulo de prioridade 1 ou 2 sem rota ou dependente de uma única ligação.")
    if MODULO_FONTE in adjacencia:
        print("O ENE-01 é a única fonte de energia. A sua falha interrompe a distribuição, mesmo com a rede")
        print("de dados conectada. Por isso ele não pode ser colocado em manutenção pelo sistema.")


# Relatório completo da simulação de um sol.
def mostrar_simulacao(estado):
    indicadores = calcular_indicadores(estado)
    distribuicao = indicadores["distribuicao"]
    titulo("Simulação do sol | cenário " + estado["cenario"])
    if estado["cenario"] in CENARIOS and not estado["alterado"]:
        print("Situação: " + CENARIOS[estado["cenario"]]["descricao"])
    else:
        print("Situação: cenário " + estado["cenario"] + " com alterações do operador")
    mostrar_energia_do_sol(estado, distribuicao)
    mostrar_tabela_distribuicao(distribuicao)
    mostrar_indicadores(indicadores)
    mostrar_decisoes(estado, indicadores)


# Geração, banco central e energia livre do sol.
def mostrar_energia_do_sol(estado, distribuicao):
    energia = estado["energia"]
    banco = distribuicao["banco_no_sol"]
    subtitulo("Energia do sol")
    print("Geração solar G: " + format(distribuicao["geracao"], ".1f") + " kWh (potência de pico "
          + format(energia["potencia_pico_kw"], ".1f") + " kW, fator solar " + format(energia["fator_solar"], ".2f")
          + ", dia claro de " + format(energia["duracao_dia_h"], ".2f") + " h)")
    print("Banco central no início: " + format(distribuicao["banco_inicial"], ".1f") + " kWh ("
          + format(energia["carga_inicial_percentual"], ".0f") + "%). Reserva mínima: "
          + format(distribuicao["reserva_minima"], ".1f") + " kWh, só para a prioridade 1")
    if banco["hora_cheio"] is None:
        print("Ao longo do sol, o banco não atinge a capacidade de " + format(energia["capacidade_kwh"], ".0f")
              + " kWh. Excedente não armazenado: 0.0 kWh")
    else:
        print("O banco atinge a capacidade de " + format(energia["capacidade_kwh"], ".0f") + " kWh às "
              + format(banco["hora_cheio"], ".2f") + " h. Excedente não armazenado: "
              + format(distribuicao["excedente"], ".1f") + " kWh")
    print("Energia livre para a distribuição (geração - excedente + banco acima da reserva): "
          + format(distribuicao["livre_inicial"], ".1f") + " kWh")
    if distribuicao["deficit"] > 0:
        print("AVISO: o banco ficou vazio antes da geração solar. " + format(distribuicao["deficit"], ".1f")
              + " kWh de consumo ficaram sem energia e foram cortados por prioridade.")


# Tabela da distribuição de energia por módulo.
def mostrar_tabela_distribuicao(distribuicao):
    subtitulo("Distribuição por prioridade, pelas rotas do Dijkstra a partir do ENE-01 (seção 8.3)")
    larguras = [8, 4, 9, 8, 8, 10, 10, 8, 8, 27]
    imprimir_colunas(["Módulo", "P", "Demanda", "Rota", "Efic.", "Enviada", "Entregue", "Local", "Falta",
                      "Situação"], larguras)
    imprimir_colunas(["", "", "kWh", "m", "", "kWh", "kWh", "kWh", "kWh", ""], larguras)
    for item in distribuicao["linhas"]:
        if len(item["caminho"]) == 0:
            rota = "-"
            eficiencia = "-"
        else:
            rota = item["distancia"]
            eficiencia = format(item["eficiencia"], ".3f")
        imprimir_colunas([item["id"], item["prioridade"], format(item["demanda"], ".1f"), rota, eficiencia,
                          format(item["enviada"], ".1f"), format(item["entregue"], ".1f"),
                          format(item["local"], ".1f"), format(item["falta"], ".1f"), item["situacao"]], larguras)


# Indicadores de eficiência operacional da seção 5.2.
def mostrar_indicadores(indicadores):
    distribuicao = indicadores["distribuicao"]
    subtitulo("Indicadores de eficiência operacional (seção 5.2)")
    cobertura = distribuicao["cobertura"]
    classe = classificar_cobertura(cobertura)
    if cobertura is None:
        print("Cobertura: não aplicável, sem demanda no sol")
    else:
        print("Cobertura (geração ÷ demanda com perdas): " + format(cobertura, ".3f") + " | " + classe + ", "
              + LEITURAS_COBERTURA[classe])
    eficiencia = distribuicao["eficiencia"]
    classe = classificar_eficiencia(eficiencia)
    if eficiencia is None:
        print("Eficiência da rede: não aplicável, nenhuma energia enviada pela rede")
    else:
        print("Eficiência da rede (entregue ÷ enviada): " + format(eficiencia, ".4f") + " | " + classe + ", "
              + LEITURAS_EFICIENCIA[classe])
    print("Perda total nos cabos: " + format(distribuicao["perda_total"], ".2f") + " kWh/sol")
    classe = classificar_banco(distribuicao["nivel_final"])
    print("Banco central ao fim do sol: " + format(distribuicao["banco_final"], ".1f") + " kWh ("
          + format(distribuicao["nivel_final"], ".1f") + "%) | " + classe + ", " + LEITURAS_BANCO[classe])
    print("Excedente não armazenado: " + format(distribuicao["excedente"], ".1f") + " kWh")
    textos = []
    for prioridade in distribuicao["atendimento"]:
        percentual = distribuicao["atendimento"][prioridade]["percentual"]
        textos.append("P" + str(prioridade) + " " + texto_percentual(percentual))
    print("Atendimento por prioridade: " + " | ".join(textos))
    print("Alcance a partir do ENE-01: " + str(indicadores["alcancados"]) + " de " + str(indicadores["ativos"])
          + " módulos fora de manutenção")
    avisos = 0
    for item in indicadores["comunicacao"]:
        if item["aviso"]:
            avisos += 1
    print("Comunicação até o CTR-01: " + str(avisos) + " aviso(s)")
    print("Robustez: " + str(len(indicadores["criticas"])) + " conexão(ões) crítica(s) e "
          + str(len(indicadores["criticos"])) + " módulo(s) crítico(s)")
    print("Cabos em uso: " + str(indicadores["cabos"]) + " m")


# Alertas e decisões da rede inteligente, cada um com o motivo.
def mostrar_decisoes(estado, indicadores):
    distribuicao = indicadores["distribuicao"]
    subtitulo("Alertas e decisões da rede inteligente, com o motivo")
    for item in distribuicao["linhas"]:
        if item["situacao"] != "atendido pela rede":
            print(item["id"] + ": " + item["situacao"] + ". Motivo: " + item["motivo"] + ".")
    for id_modulo in ordenar_por_prioridade(estado):
        if estado["modulos"][id_modulo]["status"] == "em alerta":
            print(id_modulo + ": em alerta. As rotas que passam por ele recebem aviso.")
    for item in distribuicao["linhas"]:
        caminho = item["caminho"]
        for posicao in range(1, len(caminho) - 1):
            if estado["modulos"][caminho[posicao]]["status"] == "em alerta":
                print("Rota até o " + item["id"] + " passa pelo " + caminho[posicao] + ", em alerta.")
    for item in indicadores["comunicacao"]:
        if item["aviso"]:
            print(item["id"] + ": comunicação, " + item["situacao"] + ".")
    for item in distribuicao["linhas"]:
        if len(item["caminho"]) > 0:
            classe = classificar_eficiencia(item["eficiencia"])
            if classe != "verde":
                print("Rota até o " + item["id"] + ", " + str(item["distancia"]) + " m: eficiência "
                      + format(item["eficiencia"], ".4f") + ", classe " + classe + ".")
    if distribuicao["excedente"] > 0:
        aproveitamento = aproveitamento_adiavel(distribuicao)
        texto = "Excedente de " + format(distribuicao["excedente"], ".1f") + " kWh com o banco cheio."
        if aproveitamento > 0:
            texto += (" As cargas adiáveis podem operar nesse período e aproveitar até "
                      + format(aproveitamento, ".1f") + " kWh (seção 7.3).")
        print(texto)


# Tabela comparativa dos cenários (seção 7.4).
def mostrar_comparacao_cenarios():
    titulo("Comparação dos cenários e cenário mais eficiente")
    comparacao = comparar_cenarios()
    larguras = [21, 10, 9, 10, 9, 9, 9, 9, 9]
    imprimir_colunas(["Cenário", "Cobertura", "Efic.", "Perda", "P1", "P2", "P3", "P4", "Banco"], larguras)
    imprimir_colunas(["", "", "", "kWh/sol", "", "", "", "", "fim"], larguras)
    for item in comparacao["linhas"]:
        distribuicao = item["distribuicao"]
        cobertura = "-"
        if distribuicao["cobertura"] is not None:
            cobertura = format(distribuicao["cobertura"], ".3f")
        eficiencia = "-"
        if distribuicao["eficiencia"] is not None:
            eficiencia = format(distribuicao["eficiencia"], ".4f")
        valores = [item["nome"], cobertura, eficiencia, format(distribuicao["perda_total"], ".2f")]
        for prioridade in (1, 2, 3, 4):
            percentual = distribuicao["atendimento"][prioridade]["percentual"]
            if percentual is None:
                valores.append("-")
            else:
                valores.append(format(percentual, ".0f") + "%")
        valores.append(format(distribuicao["nivel_final"], ".0f") + "%")
        imprimir_colunas(valores, larguras)
    print()
    print("Critério: maior eficiência entre os cenários que atendem toda a demanda com cobertura verde.")
    if comparacao["melhor"] == "":
        print("Nenhum cenário cumpre o critério.")
    else:
        print("Cenário mais eficiente: " + comparacao["melhor"] + ".")
    for item in comparacao["linhas"]:
        if not item["elegivel"]:
            distribuicao = item["distribuicao"]
            if distribuicao["falta_total"] >= TOLERANCIA or distribuicao["local_total"] >= TOLERANCIA:
                motivo = "não atende toda a demanda pela rede"
            else:
                motivo = "cobertura fora da faixa verde"
            print("  " + item["nome"] + ": fora da escolha, " + motivo + ".")


# Modelo 7.1: crescimento do consumo e mês limite da geração.
def mostrar_modelo_consumo(estado):
    titulo("Modelo 7.1 | Crescimento do consumo energético")
    distribuicao = distribuir_energia(estado)
    energia = estado["energia"]
    consumo_inicial = distribuicao["demanda_com_perdas"]
    geracao = geracao_do_sol(energia["potencia_pico_kw"], CENARIOS["NORMAL"]["fator_solar"],
                             energia["duracao_dia_h"])
    taxa = TAXA_CRESCIMENTO_MENSAL
    print("C(t) = C_0 × (1 + r)^t       C'(t) = C_0 × (1 + r)^t × ln(1 + r)")
    print("C_0 = " + format(consumo_inicial, ".1f") + " kWh/sol (demanda com perdas da rede em uso), r = "
          + format(taxa, ".2f") + " por mês, G = " + format(geracao, ".1f") + " kWh/sol (fator solar 1.00)")
    print()
    larguras = [8, 16, 20, 30]
    imprimir_colunas(["Mês t", "C(t) kWh/sol", "C'(t) kWh/sol/mês", "Situação"], larguras)
    for meses in (0, 1, 2, 3, 6, 9, 12):
        consumo = consumo_projetado(consumo_inicial, taxa, meses)
        derivada = derivada_consumo(consumo_inicial, taxa, meses)
        if consumo * MARGEM_COBERTURA <= geracao:
            situacao = "geração com margem de 10%"
        elif consumo <= geracao:
            situacao = "geração sem a margem de 10%"
        else:
            situacao = "consumo acima da geração"
        imprimir_colunas([meses, format(consumo, ".1f"), format(derivada, ".2f"), situacao], larguras)
    print()
    print("Análise: C'(t) é positiva e cresce com t, então o consumo aumenta cada vez mais rápido,")
    print("como nos juros compostos do Cap 4.")
    limite = mes_limite(consumo_inicial, geracao, taxa)
    limite_margem = mes_limite(consumo_inicial, geracao / MARGEM_COBERTURA, taxa)
    if limite is None:
        print("t* não se aplica com os valores atuais.")
    elif limite < 0:
        print("t* = ln(G ÷ C_0) ÷ ln(1 + r): o consumo atual já supera a geração.")
    else:
        print("t* = ln(G ÷ C_0) ÷ ln(1 + r) = " + format(limite, ".2f") + " meses até o consumo alcançar a geração.")
    if limite_margem is not None:
        if limite_margem < 0:
            print("Com a margem de 10% (G ÷ 1.10), o consumo atual já está acima do limite.")
        else:
            print("Com a margem de 10% (G ÷ 1.10): t* = " + format(limite_margem, ".2f") + " meses.")
    print("Relação com a colônia: depois de t*, novos módulos exigem geração adicional ou redução de consumo")
    print("(critérios de expansão da seção 9.2).")


# Modelo 7.2: perda e eficiência em cada rota de energia.
def mostrar_modelo_perda(estado):
    titulo("Modelo 7.2 | Perda energética e eficiência da distribuição")
    alfa = estado["energia"]["perda_por_metro"]
    print("E_entregue = E_enviada × (1 - alfa × D)      E_enviada = demanda ÷ (1 - alfa × D)")
    print("alfa = " + str(alfa) + " por metro, D = distância da rota do Dijkstra a partir do ENE-01")
    print("Derivada em relação a D: dE_entregue/dD = -alfa × E_enviada, constante e negativa.")
    print()
    distribuicao = distribuir_energia(estado)
    larguras = [8, 9, 12, 11, 10, 10, 10, 16]
    imprimir_colunas(["Módulo", "D (m)", "1 - alfa D", "Classe", "Demanda", "Enviada", "Perda", "dE/dD (kWh/m)"],
                     larguras)
    for item in distribuicao["linhas"]:
        if item["caminho"] != [] and item["id"] != MODULO_FONTE:
            # Perda da linha: energia enviada menos a entregue.
            imprimir_colunas([item["id"], item["distancia"], format(item["eficiencia"], ".4f"),
                              classificar_eficiencia(item["eficiencia"]), format(item["demanda"], ".1f"),
                              format(item["enviada"], ".1f"), format(item["enviada"] - item["entregue"], ".2f"),
                              format(0 - alfa * item["enviada"], ".5f")], larguras)
    print()
    if distribuicao["eficiencia"] is not None:
        classe = classificar_eficiencia(distribuicao["eficiencia"])
        print("Eficiência da rede: soma entregue ÷ soma enviada = " + format(distribuicao["eficiencia"], ".4f")
              + " | " + classe + ", " + LEITURAS_EFICIENCIA[classe])
    print("Perda total: " + format(distribuicao["perda_total"], ".2f") + " kWh/sol")
    print("Otimização: a perda cresce com D, então a rota de menor distância do Dijkstra é a de menor perda.")


# Modelo 7.3: potência solar ao longo do sol, derivadas e janela de excedente.
def mostrar_modelo_solar(estado):
    titulo("Modelo 7.3 | Comportamento operacional ao longo do sol")
    energia = estado["energia"]
    distribuicao = distribuir_energia(estado)
    banco = distribuicao["banco_no_sol"]
    potencia_consumo = distribuicao["potencia_consumo"]
    duracao = energia["duracao_dia_h"]
    print("P(t) = P_max × f × [1 - ((t - T/2) ÷ (T/2))²]      dE/dt = P(t) - P_c, com 0 <= E <= capacidade")
    print("P_max = " + format(energia["potencia_pico_kw"], ".1f") + " kW, f = " + format(energia["fator_solar"], ".2f")
          + ", T = " + format(duracao, ".2f") + " h, P_c = energia enviada ÷ 24.66 = "
          + format(potencia_consumo, ".2f") + " kW")
    if distribuicao["deficit"] > 0:
        print("Com o banco vazio, P_c é a potência solicitada antes do corte. Depois do corte, a média enviada é "
              + format(distribuicao["enviado_total"] / DURACAO_SOL_H, ".2f") + " kW.")
    print("O sol começa ao nascer do Sol, com o banco em " + format(energia["carga_inicial_percentual"], ".0f")
          + "% de " + format(energia["capacidade_kwh"], ".0f") + " kWh. Passo da simulação: 0.01 h.")
    print()
    larguras = [9, 10, 14, 14, 16, 16]
    imprimir_colunas(["t (h)", "P(t) kW", "P'(t) kW/h", "P(t) - P_c", "Banco kWh", "Banco"], larguras)
    for registro in banco["niveis"]:
        hora = registro[0]
        potencia = potencia_solar(energia, hora)
        saldo = potencia - potencia_consumo
        derivada = "-"
        if hora <= duracao:
            derivada = format(derivada_potencia(energia, hora), ".2f")
        if registro[1] >= energia["capacidade_kwh"] - TOLERANCIA:
            situacao = "cheio"
        elif saldo > TOLERANCIA:
            situacao = "carrega"
        elif registro[1] <= TOLERANCIA:
            situacao = "vazio"
        else:
            situacao = "descarrega"
        imprimir_colunas([format(hora, ".2f"), format(potencia, ".2f"), derivada, format(saldo, ".2f"),
                          format(registro[1], ".1f"), situacao], larguras)
    print("Depois de T = " + format(duracao, ".2f") + " h é noite: P(t) = 0 e a base depende do banco e das reservas.")
    if distribuicao["deficit"] > 0:
        print("O banco ficou vazio antes da geração: " + format(distribuicao["deficit"], ".1f")
              + " kWh de consumo sem energia, cortados por prioridade.")
    print()
    if energia["fator_solar"] <= 0 or energia["potencia_pico_kw"] <= 0:
        print("Sem geração solar neste cenário. Não há pico nem janela de excedente.")
        return
    print("Pico: P'(t) = 0 em t = T/2 = " + format(duracao / 2, ".3f") + " h, com P = "
          + format(potencia_solar(energia, duracao / 2), ".1f") + " kW.")
    print("Teste da segunda derivada: P''(t) = " + format(segunda_derivada_potencia(energia), ".3f")
          + " kW/h², negativa, então o ponto é de máximo (Cap 4).")
    passo = passo_gradiente(energia)
    gradiente = pico_por_gradiente(energia, 1.0, passo, 0.0001, 1000)
    if gradiente["iteracoes"] >= 1000:
        print("Gradiente do Cap 4: o método não convergiu em 1000 iterações.")
    else:
        print("Gradiente do Cap 4 adaptado à subida: t = t + passo × P'(t), com passo = 0.5 ÷ |P''| = "
              + format(passo, ".4f") + ".")
        print("A partir de t = 1 h, o método chega ao pico em t = " + format(gradiente["hora"], ".3f") + " h, com "
              + str(gradiente["iteracoes"]) + " iteração(ões).")
        print("Critério de parada: avanço menor que 0.0001 h.")
    janela = janela_excedente(energia, potencia_consumo)
    if janela is None:
        print("Sem janela de excedente: a potência máxima de " + format(potencia_solar(energia, duracao / 2), ".1f")
              + " kW não supera o consumo médio de " + format(potencia_consumo, ".1f") + " kW.")
        print("O banco central e as reservas sustentam a base, com corte de cargas por prioridade.")
        return
    print("Janela de excedente, P(t) > P_c: de " + format(janela[0], ".2f") + " h a " + format(janela[1], ".2f")
          + " h depois do nascer do Sol. Esses instantes são os pontos críticos de E(t).")
    if banco["hora_cheio"] is None:
        print("O banco não fica cheio durante a janela. Nível máximo no sol: " + format(banco["maximo"], ".1f")
              + " kWh.")
    else:
        print("O banco atinge a capacidade às " + format(banco["hora_cheio"], ".2f") + " h, antes do fim da janela.")
        print("Desse horário até " + format(janela[1], ".2f") + " h, a sobra é excedente não armazenado: "
              + format(distribuicao["excedente"], ".1f") + " kWh.")
        print("Otimização: as cargas adiáveis (prioridade 4) podem operar nesse período com energia solar direta")
        print("e aproveitar até " + format(aproveitamento_adiavel(distribuicao), ".1f")
              + " kWh que seriam desperdiçados, sem passar pelas baterias (Cap 7).")
    print("Banco ao fim do sol: " + format(banco["nivel_final"], ".1f") + " kWh. Mínimo no sol: "
          + format(banco["minimo"], ".1f") + " kWh.")


# Painel de sustentabilidade e governança (seção 9.1).
def mostrar_sustentabilidade(estado, historico):
    titulo("Sustentabilidade e governança da infraestrutura")
    indicadores = calcular_indicadores(estado)
    distribuicao = indicadores["distribuicao"]
    energia = estado["energia"]
    potencia_consumo = distribuicao["potencia_consumo"]

    subtitulo("Uso sustentável de energia")
    print("Energia solar renovável gerada no sol: " + format(distribuicao["geracao"], ".1f") + " kWh")
    print("Excedente não armazenado, com o banco cheio: " + format(distribuicao["excedente"], ".1f") + " kWh")
    janela = janela_excedente(energia, potencia_consumo)
    if janela is None:
        print("Sem janela de excedente no cenário em uso.")
    else:
        print("Janela de excedente: de " + format(janela[0], ".2f") + " h a " + format(janela[1], ".2f") + " h.")
    if distribuicao["excedente"] > 0:
        print("Cargas adiáveis no período de banco cheio podem aproveitar até "
              + format(aproveitamento_adiavel(distribuicao), ".1f") + " kWh do excedente.")
    print("Reserva mínima de " + format(energia["reserva_minima_percentual"], ".0f")
          + "% do banco preservada para a prioridade 1 e para a vida útil das baterias.")

    subtitulo("Expansão organizada")
    geracao_normal = geracao_do_sol(energia["potencia_pico_kw"], CENARIOS["NORMAL"]["fator_solar"],
                                    energia["duracao_dia_h"])
    cobertura_normal = None
    if distribuicao["demanda_com_perdas"] > 0:
        cobertura_normal = geracao_normal / distribuicao["demanda_com_perdas"]
    classe = classificar_cobertura(cobertura_normal)
    if cobertura_normal is not None:
        print("Cobertura com fator solar 1.00: " + format(cobertura_normal, ".3f") + " | " + classe)
    limite = mes_limite(distribuicao["demanda_com_perdas"], geracao_normal / MARGEM_COBERTURA,
                        TAXA_CRESCIMENTO_MENSAL)
    if limite is not None:
        if limite < 0:
            print("Com crescimento de 2% ao mês, a margem de 10% já foi ultrapassada.")
        else:
            print("Com crescimento de 2% ao mês, a margem de 10% se mantém por " + format(limite, ".1f") + " meses.")
    print("Novos módulos passam pelos critérios da seção 9.2 (opção de avaliação de expansão).")

    subtitulo("Priorização de sistemas críticos")
    for prioridade in distribuicao["atendimento"]:
        percentual = distribuicao["atendimento"][prioridade]["percentual"]
        print("Prioridade " + str(prioridade) + " (" + CRITERIOS_PRIORIDADE[prioridade] + "): atendimento "
              + texto_percentual(percentual))
    afetam = []
    for item in criticas_que_afetam_vitais(estado, indicadores["adjacencia"], indicadores["criticas"]):
        afetam.append(item[0] + " e " + item[1])
    if len(afetam) == 0:
        print("Conexões críticas que afetam as prioridades 1 e 2: nenhuma")
    else:
        print("Conexões críticas que afetam as prioridades 1 e 2: " + ", ".join(afetam))

    subtitulo("Governança tecnológica")
    print("Regras de distribuição explícitas e iguais para todos os módulos (seção 8.3).")
    print("Cada decisão de corte ou uso de reserva é exibida com o motivo na simulação.")
    print("Eventos registrados no histórico desta execução: " + str(len(historico)))

    subtitulo("Redução de desperdícios")
    print("Perda total nos cabos: " + format(distribuicao["perda_total"], ".2f") + " kWh/sol")
    if distribuicao["eficiencia"] is not None:
        print("Eficiência da rede: " + format(distribuicao["eficiencia"], ".4f") + " | "
              + classificar_eficiencia(distribuicao["eficiencia"]))
    maior = None
    for item in distribuicao["linhas"]:
        if item["caminho"] != []:
            if maior is None or item["distancia"] > maior["distancia"]:
                maior = item
    if maior is not None:
        print("Rota mais longa: até o " + maior["id"] + ", " + str(maior["distancia"]) + " m, eficiência "
              + format(maior["eficiencia"], ".4f"))
    print("Rotas de menor distância, comparação com a BFS e isolamento dos módulos em manutenção reduzem perdas.")

    subtitulo("Leitura ESG")
    print("Ambiental: geração renovável, menos perda nos cabos e menos excedente desperdiçado.")
    print("Social: proteção da tripulação pela prioridade ao suporte à vida e ao suporte médico.")
    print("Governança: critérios transparentes e rastreáveis, aplicados da mesma forma em todas as situações.")
    print("ODS 7 (energia limpa), ODS 9 (infraestrutura) e ODS 12 (consumo e produção responsáveis).")


# Resultado da avaliação de uma expansão.
def mostrar_avaliacao_expansao(estado, dados, avaliacao):
    subtitulo("Avaliação da expansão com o módulo " + dados[0] + " | " + dados[1])
    for criterio in avaliacao["criterios"]:
        marca = "não atendido"
        if criterio[1]:
            marca = "atendido"
        print("[" + marca + "] " + criterio[0] + ": " + criterio[2])
    if avaliacao["indicadores"] is None:
        print("Os demais critérios dependem de dados válidos.")
        return
    distribuicao = avaliacao["indicadores"]["distribuicao"]
    for item in distribuicao["linhas"]:
        if item["id"] == dados[0] and item["caminho"] != []:
            print("Rota de energia do novo módulo: " + texto_caminho(item["caminho"]) + ", " + str(item["distancia"])
                  + " m, eficiência " + format(item["eficiencia"], ".4f"))
    print("Potência de pico mínima para a cobertura verde: " + format(avaliacao["potencia_minima"], ".1f")
          + " kW (atual " + format(estado["energia"]["potencia_pico_kw"], ".1f") + " kW)")
    if avaliacao["mes_limite"] is not None:
        if avaliacao["mes_limite"] < 0:
            print("Com o novo módulo, a demanda já fica acima de G ÷ 1.10.")
        else:
            print("Com o novo módulo, a margem de 10% se mantém por " + format(avaliacao["mes_limite"], ".1f")
                  + " meses de crescimento.")
    if avaliacao["aprovada"]:
        print("Decisão: expansão aprovada. Todos os critérios da seção 9.2 foram atendidos.")
    else:
        print("Decisão: expansão não aprovada. Critérios não atendidos:")
        for criterio in avaliacao["criterios"]:
            if not criterio[1]:
                print("  " + criterio[0] + ".")
                if criterio[0].startswith("Cobertura"):
                    print("  Para a cobertura, a inclusão exige geração adicional ou redução da demanda ou das perdas.")


# Histórico de eventos desta execução (governança).
def mostrar_historico(historico):
    titulo("Histórico de eventos")
    if len(historico) == 0:
        print("Nenhum evento registrado.")
        return
    for evento in historico:
        print(str(evento["numero"]) + ". [" + evento["tipo"] + "] " + evento["descricao"])
        print("   Motivo: " + evento["motivo"])


# Parte 12 - Menus

def mostrar_menu(estado):
    mostrar_cabecalho(estado)
    print(" 1. Visualizar a rede da colônia")
    print(" 2. Consultar módulos")
    print(" 3. Caminho mínimo entre módulos (Dijkstra)")
    print(" 4. Explorar a rede (BFS e DFS)")
    print(" 5. Conexões e módulos críticos")
    print(" 6. Simular situações operacionais")
    print(" 7. Alterar status, ligações ou parâmetros de energia")
    print(" 8. Modelagem matemática e otimização")
    print(" 9. Sustentabilidade, governança e expansão")
    print("10. Histórico de eventos")
    print("11. Exemplos de execução")
    print("12. Conferências do sistema")
    print(" 0. Sair")


# Consulta de módulos: alertas, tabela e detalhes pelo ID.
def menu_consultar_modulos(estado):
    titulo("Consultar módulos")
    mostrar_alertas_modulos(estado)
    print()
    mostrar_tabela_modulos(estado)
    texto = input("\nDigite o ID de um módulo para ver os detalhes, ou Enter para voltar: ").strip().upper()
    while texto != "":
        if texto in estado["modulos"]:
            mostrar_detalhe_modulo(estado, texto)
            texto = input("\nDigite outro ID para ver os detalhes, ou Enter para voltar: ").strip().upper()
        else:
            texto = input("Módulo não encontrado. Digite um ID da tabela, ou Enter para voltar: ").strip().upper()


# Caminho mínimo entre dois módulos escolhidos pelo operador.
def menu_caminho_minimo(estado):
    titulo("Caminho mínimo entre módulos (Dijkstra)")
    print("Peso das ligações: distância do cabo em metros.")
    print("Módulos: " + ", ".join(estado["ordem"]))
    origem = ler_modulo(estado, "Módulo de origem (Enter para ENE-01): ", MODULO_FONTE)
    destino = ler_modulo(estado, "Módulo de destino: ", "")
    print()
    rota = calcular_rota(estado, origem, destino)
    mostrar_rota(rota)


# Exploração da rede a partir de um módulo.
def menu_explorar(estado):
    titulo("Explorar a rede (BFS e DFS)")
    print("Módulos: " + ", ".join(estado["ordem"]))
    origem = ler_modulo(estado, "Módulo de partida (Enter para ENE-01): ", MODULO_FONTE)
    mostrar_exploracao(estado, origem)


# Menu de simulação. Devolve o estado em uso, que muda quando um cenário é aplicado.
def menu_simulacao(estado, historico):
    titulo("Simular situações operacionais")
    for posicao in range(len(ORDEM_CENARIOS)):
        nome = ORDEM_CENARIOS[posicao]
        print(" " + str(posicao + 1) + ". " + nome.ljust(21) + CENARIOS[nome]["descricao"])
    print(" 7. Recalcular o sol com o estado em uso, incluindo as alterações do operador")
    print(" 8. Comparar todos os cenários e indicar o mais eficiente")
    print(" 0. Voltar")
    opcao = ler_opcao("Escolha uma opção: ", 0, 8)
    if opcao == 0:
        return estado
    if opcao <= 6:
        nome = ORDEM_CENARIOS[opcao - 1]
        estado = aplicar_cenario(nome)
        registrar_evento(historico, "Simulação", "Cenário " + nome + " aplicado à rede",
                         CENARIOS[nome]["descricao"])
        mostrar_simulacao(estado)
    elif opcao == 7:
        registrar_evento(historico, "Simulação", "Sol recalculado com o estado em uso", "solicitação do operador")
        mostrar_simulacao(estado)
    else:
        registrar_evento(historico, "Simulação", "Comparação dos seis cenários", "busca do cenário mais eficiente")
        mostrar_comparacao_cenarios()
    return estado


# Efeito de uma alteração feita pelo operador.
def mostrar_impacto(estado):
    adjacencia = montar_adjacencia(estado)
    sem_rota = modulos_sem_rota(adjacencia, MODULO_FONTE)
    if len(sem_rota) == 0:
        print("Todos os módulos ativos continuam com rota até o ENE-01.")
    else:
        print("AVISO: sem rota até o ENE-01: " + ", ".join(sem_rota))
    print("Conexões críticas na rede em uso: " + str(len(conexoes_criticas(adjacencia))))
    print("Use a opção 6 para recalcular o sol com o estado em uso.")


# Menu de alterações feitas pelo operador.
def menu_alteracoes(estado, historico):
    titulo("Alterar status, ligações ou parâmetros de energia")
    print(" 1. Alterar o status de um módulo")
    print(" 2. Interromper uma ligação")
    print(" 3. Restabelecer uma ligação interrompida")
    print(" 4. Ajustar potência de pico, fator solar ou carga inicial do banco")
    print(" 0. Voltar")
    opcao = ler_opcao("Escolha uma opção: ", 0, 4)
    if opcao == 1:
        alterar_status(estado, historico)
    elif opcao == 2:
        interromper_ligacao(estado, historico)
    elif opcao == 3:
        restabelecer_ligacao(estado, historico)
    elif opcao == 4:
        ajustar_energia(estado, historico)


# Altera o status de um módulo. O ENE-01 não pode entrar em manutenção.
def alterar_status(estado, historico):
    print("Módulos: " + ", ".join(estado["ordem"]))
    id_modulo = ler_modulo(estado, "Identificador do módulo: ", "")
    print("Status atual: " + estado["modulos"][id_modulo]["status"])
    for posicao in range(len(STATUS_VALIDOS)):
        print(" " + str(posicao + 1) + ". " + STATUS_VALIDOS[posicao])
    numero = ler_opcao("Novo status: ", 1, 3)
    novo_status = STATUS_VALIDOS[numero - 1]
    if id_modulo == MODULO_FONTE and novo_status == "em manutenção":
        print("O ENE-01 é a única fonte de energia e não pode ser isolado. Para simular falhas na")
        print("distribuição, interrompa as ligações dele.")
        return
    motivo = ler_texto("Motivo da alteração: ", 3, 80)
    anterior = estado["modulos"][id_modulo]["status"]
    estado["modulos"][id_modulo]["status"] = novo_status
    estado["alterado"] = True
    registrar_evento(historico, "Status", id_modulo + " passou de " + anterior + " para " + novo_status, motivo)
    print("Status alterado.")
    mostrar_impacto(estado)


# Interrompe uma ligação escolhida pelo operador.
def interromper_ligacao(estado, historico):
    disponiveis = []
    for ligacao in estado["ligacoes"]:
        if not ligacao_interrompida(estado, ligacao[0], ligacao[1]):
            disponiveis.append(ligacao)
    if len(disponiveis) == 0:
        print("Não há ligação para interromper.")
        return
    for posicao in range(len(disponiveis)):
        ligacao = disponiveis[posicao]
        print(" " + str(posicao + 1) + ". " + ligacao[0] + " e " + ligacao[1] + " (" + str(ligacao[2]) + " m)")
    numero = ler_opcao("Ligação a interromper: ", 1, len(disponiveis))
    escolhida = disponiveis[numero - 1]
    motivo = ler_texto("Motivo da interrupção: ", 3, 80)
    estado["interrompidas"].append((escolhida[0], escolhida[1]))
    estado["alterado"] = True
    registrar_evento(historico, "Ligação", "Ligação " + escolhida[0] + " e " + escolhida[1] + " interrompida",
                     motivo)
    print("Ligação interrompida.")
    mostrar_impacto(estado)


# Restabelece uma ligação interrompida.
def restabelecer_ligacao(estado, historico):
    interrompidas = estado["interrompidas"]
    if len(interrompidas) == 0:
        print("Não há ligação interrompida.")
        return
    for posicao in range(len(interrompidas)):
        par = interrompidas[posicao]
        print(" " + str(posicao + 1) + ". " + par[0] + " e " + par[1])
    numero = ler_opcao("Ligação a restabelecer: ", 1, len(interrompidas))
    escolhida = interrompidas[numero - 1]
    motivo = ler_texto("Motivo do restabelecimento: ", 3, 80)
    interrompidas.remove(escolhida)
    estado["alterado"] = True
    registrar_evento(historico, "Ligação", "Ligação " + escolhida[0] + " e " + escolhida[1] + " restabelecida",
                     motivo)
    print("Ligação restabelecida.")
    mostrar_impacto(estado)


# Ajusta a potência de pico, o fator solar e a carga inicial do banco.
def ajustar_energia(estado, historico):
    energia = estado["energia"]
    print("Enter mantém o valor atual.")
    energia["potencia_pico_kw"] = ler_numero("Potência de pico do campo solar (kW)", 0, 1000,
                                             energia["potencia_pico_kw"])
    energia["fator_solar"] = ler_numero("Fator solar", 0, 1, energia["fator_solar"])
    energia["carga_inicial_percentual"] = ler_numero("Carga inicial do banco central (%)", 0, 100,
                                                     energia["carga_inicial_percentual"])
    estado["alterado"] = True
    descricao = ("Parâmetros ajustados: pico " + format(energia["potencia_pico_kw"], ".1f") + " kW, fator solar "
                 + format(energia["fator_solar"], ".2f") + ", carga inicial "
                 + format(energia["carga_inicial_percentual"], ".0f") + "%")
    registrar_evento(historico, "Energia", descricao, "ajuste do operador")
    print("Parâmetros atualizados. Use a opção 6 para recalcular o sol.")


# Modelos matemáticos das seções 7.1 a 7.3.
def menu_modelagem(estado):
    titulo("Modelagem matemática e otimização")
    print(" 1. Crescimento do consumo energético (7.1)")
    print(" 2. Perda energética e eficiência da distribuição (7.2)")
    print(" 3. Comportamento operacional ao longo do sol (7.3)")
    print(" 0. Voltar")
    opcao = ler_opcao("Escolha uma opção: ", 0, 3)
    if opcao == 1:
        mostrar_modelo_consumo(estado)
    elif opcao == 2:
        mostrar_modelo_perda(estado)
    elif opcao == 3:
        mostrar_modelo_solar(estado)


# Lê os dados de um módulo proposto para a expansão.
def ler_proposta_modulo(estado):
    while True:
        id_novo = input("Identificador no formato TIPO-NN (ex.: MIN-01): ").strip().upper()
        if not id_valido(id_novo):
            print("  Use três letras, hífen e dois dígitos.")
        elif id_novo in estado["modulos"]:
            print("  Identificador já cadastrado.")
        else:
            break
    nome = ler_texto("Nome do módulo: ", 3, 30)
    funcao = ler_texto("Função na colônia: ", 3, 70)
    consumo = ler_numero("Consumo (kWh/sol)", 0, 1000, 0)
    prioridade = ler_opcao("Prioridade operacional (1 a 4): ", 1, 4)
    armazenamento = ler_numero("Armazenamento local (kWh)", 0, 1000, 0)
    for posicao in range(len(CLASSES_COMUNICACAO)):
        print(" " + str(posicao + 1) + ". " + CLASSES_COMUNICACAO[posicao])
    numero = ler_opcao("Necessidade de comunicação: ", 1, 3)
    comunicacao = CLASSES_COMUNICACAO[numero - 1]
    dados = (id_novo, nome, funcao, consumo, prioridade, armazenamento, comunicacao, "ativo")

    ligacoes = []
    quantidade = ler_opcao("Quantidade de ligações do novo módulo (1 a 3): ", 1, 3)
    print("Módulos: " + ", ".join(estado["ordem"]))
    while len(ligacoes) < quantidade:
        vizinho = ler_modulo(estado, "Ligação " + str(len(ligacoes) + 1) + ", módulo vizinho: ", "")
        distancia = ler_numero("Distância do cabo (m)", 1, 2000, 100)
        erro = validar_ligacao(ligacoes, vizinho, id_novo, distancia)
        if erro != "":
            print("  " + erro)
        else:
            # Distância em metros inteiros, como na base.
            ligacoes.append((vizinho, id_novo, int(distancia)))
    return dados, ligacoes


# Painel ESG e avaliação de expansões.
def menu_sustentabilidade(estado, historico):
    titulo("Sustentabilidade, governança e expansão")
    print(" 1. Painel de sustentabilidade e governança")
    print(" 2. Avaliar a expansão com o módulo PRC-01, Processamento de recursos (Cap 1)")
    print(" 3. Propor a inclusão de outro módulo")
    print(" 0. Voltar")
    opcao = ler_opcao("Escolha uma opção: ", 0, 3)
    if opcao == 0:
        return
    if opcao == 1:
        mostrar_sustentabilidade(estado, historico)
        return
    if opcao == 2:
        dados = MODULO_EXPANSAO
        ligacoes = LIGACOES_EXPANSAO
    else:
        proposta = ler_proposta_modulo(estado)
        dados = proposta[0]
        ligacoes = proposta[1]
    avaliacao = avaliar_expansao(estado, dados, ligacoes)
    mostrar_avaliacao_expansao(estado, dados, avaliacao)
    if avaliacao["aprovada"]:
        if confirmar("Incluir o módulo " + dados[0] + " na rede em uso?"):
            incluir_modulo(estado, dados, ligacoes)
            estado["alterado"] = True
            registrar_evento(historico, "Expansão", "Módulo " + dados[0] + " incluído na rede",
                             "todos os critérios da seção 9.2 atendidos")
            print("Módulo incluído.")
        else:
            registrar_evento(historico, "Expansão", "Módulo " + dados[0] + " aprovado e não incluído",
                             "decisão do operador")
    else:
        pendentes = []
        for criterio in avaliacao["criterios"]:
            if not criterio[1]:
                pendentes.append(criterio[0])
        registrar_evento(historico, "Expansão", "Módulo " + dados[0] + " não aprovado",
                         "critérios não atendidos: " + ", ".join(pendentes))


# Laço principal do sistema.
def principal():
    estado = aplicar_cenario("NORMAL")
    historico = []
    registrar_evento(historico, "Início", "SIGIC iniciado no cenário NORMAL", "operação de referência")
    print("SIGIC | Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia | Aurora Siger")
    while True:
        mostrar_menu(estado)
        opcao = ler_opcao("Escolha uma opção: ", 0, 12)
        if opcao == 0:
            print("Encerrando o SIGIC.")
            break
        if opcao == 1:
            mostrar_rede(estado)
        elif opcao == 2:
            menu_consultar_modulos(estado)
        elif opcao == 3:
            menu_caminho_minimo(estado)
        elif opcao == 4:
            menu_explorar(estado)
        elif opcao == 5:
            titulo("Conexões e módulos críticos")
            mostrar_criticos(estado)
        elif opcao == 6:
            estado = menu_simulacao(estado, historico)
        elif opcao == 7:
            menu_alteracoes(estado, historico)
        elif opcao == 8:
            menu_modelagem(estado)
        elif opcao == 9:
            menu_sustentabilidade(estado, historico)
        elif opcao == 10:
            mostrar_historico(historico)
        elif opcao == 11:
            exemplos_de_execucao()
        elif opcao == 12:
            executar_conferencias()
        pausar()


# Parte 13 - Exemplos de execução, conferências e ponto de entrada

# Exemplos fixos com a base padrão. A rede em uso não muda.
def exemplos_de_execucao():
    titulo("Exemplos de execução")
    print("Cada exemplo usa uma rede nova, montada a partir dos dados padrão.")

    titulo("Exemplo 1 | Consulta do MED-01 e rota de energia a partir do ENE-01 (item 6.2)")
    estado = aplicar_cenario("NORMAL")
    mostrar_detalhe_modulo(estado, "MED-01")
    pausar()

    titulo("Exemplo 2 | Otimização de rota do ENE-01 até o CTR-01")
    rota = calcular_rota(estado, "ENE-01", "CTR-01")
    mostrar_rota(rota)
    pausar()

    titulo("Exemplo 3 | Exploração a partir do CTR-01")
    mostrar_exploracao(estado, "CTR-01")
    pausar()

    titulo("Exemplo 4 | Conexões e módulos críticos da rede padrão")
    mostrar_criticos(estado)
    pausar()

    titulo("Exemplo 5 | Tempestade de poeira: distribuição por prioridade")
    print("A simulação completa do cenário TEMPESTADE aparece a seguir.")
    tempestade = aplicar_cenario("TEMPESTADE")
    mostrar_simulacao(tempestade)
    pausar()

    titulo("Exemplo 6 | Falha da ligação HAB-01 e MED-01: nova rota até o suporte médico")
    falha = aplicar_cenario("FALHA_LIGACAO")
    rota = calcular_rota(falha, "ENE-01", "MED-01")
    mostrar_rota(rota)
    pausar()

    titulo("Exemplo 7 | Avaliação da expansão com o PRC-01")
    avaliacao = avaliar_expansao(estado, MODULO_EXPANSAO, LIGACOES_EXPANSAO)
    mostrar_avaliacao_expansao(estado, MODULO_EXPANSAO, avaliacao)
    pausar()

    titulo("Exemplo 8 | Modelagem do comportamento ao longo do sol e otimização")
    print("O modelo da seção 7.3 aparece a seguir.")
    mostrar_modelo_solar(estado)


# Compara o valor obtido com o esperado e mostra o resultado.
def conferir(descricao, obtido, esperado, resultados):
    correto = obtido == esperado
    resultados.append(correto)
    if correto:
        print("[OK]     " + descricao + " | obtido: " + str(obtido))
    else:
        print("[FALHOU] " + descricao + " | obtido: " + str(obtido) + " | esperado: " + str(esperado))


# Conferências internas: comparam os resultados do sistema com os valores esperados.
def executar_conferencias():
    titulo("Conferências do sistema")
    resultados = []
    estado = aplicar_cenario("NORMAL")
    adjacencia = montar_adjacencia(estado)
    matriz = montar_matriz(estado, adjacencia)

    subtitulo("Estruturas de dados")
    conferir("Módulos cadastrados", len(estado["ordem"]), 8, resultados)
    conferir("Ligações em uso", contar_ligacoes_em_uso(estado), 12, resultados)
    conferir("Armazenamento do ENE-01 igual à capacidade do banco central (kWh)",
             estado["modulos"]["ENE-01"]["armazenamento_kwh"], estado["energia"]["capacidade_kwh"], resultados)
    conferir("Dados fixos do MED-01 em tupla", estado["modulos"]["MED-01"]["dados_fixos"][1], "Suporte médico",
             resultados)
    conferir("Matriz 8 × 8 simétrica e com diagonal zerada", matriz_simetrica(matriz), True, resultados)
    conferir("Matriz: distância HAB-01 e MED-01", matriz[2][3], 40, resultados)
    conferir("Cabos em uso (m)", comprimento_cabos(adjacencia), 1780, resultados)
    conferir("Ordem de atendimento", ordenar_por_prioridade(estado),
             ["ENE-01", "HAB-01", "MED-01", "OXI-01", "COM-01", "CTR-01", "AGR-01", "LAB-01"], resultados)

    subtitulo("Algoritmos de rede")
    rota = calcular_rota(estado, "ENE-01", "MED-01")
    conferir("Dijkstra ENE-01 até MED-01 (m)", rota["distancia"], 275, resultados)
    conferir("Caminho ENE-01 até MED-01", rota["caminho"], ["ENE-01", "HAB-01", "MED-01"], resultados)
    rota = calcular_rota(estado, "ENE-01", "CTR-01")
    conferir("Dijkstra ENE-01 até CTR-01 (m)", rota["distancia"], 320, resultados)
    conferir("BFS ENE-01 até CTR-01 (m)", rota["distancia_bfs"], 360, resultados)
    largura = busca_largura(adjacencia, "CTR-01")
    conferir("BFS a partir do CTR-01 alcança os 8 módulos", len(largura["ordem"]), 8, resultados)
    conferir("Saltos do CTR-01 até o OXI-01", largura["saltos"]["OXI-01"], 2, resultados)
    conferir("DFS a partir do ENE-01 visita os 8 módulos", len(busca_profundidade(adjacencia, "ENE-01", {})), 8,
             resultados)
    conferir("Componentes conexas", len(componentes_conexas(adjacencia)), 1, resultados)
    conferir("Conexões críticas", conexoes_criticas(adjacencia), [("CTR-01", "LAB-01")], resultados)
    conferir("Módulos críticos", modulos_criticos(adjacencia), ["CTR-01"], resultados)
    rota = calcular_rota(estado, "OXI-01", "CTR-01")
    conferir("OXI-01 até CTR-01: ligações no Dijkstra e na BFS", [rota["saltos"], len(rota["caminho_bfs"]) - 1],
             [2, 2], resultados)

    subtitulo("Distribuição de energia e cenários")
    normal = distribuir_energia(estado)
    conferir("Geração G do cenário NORMAL (kWh)", round(normal["geracao"], 1), 986.4, resultados)
    conferir("Demanda com perdas NORMAL (kWh)", round(normal["demanda_com_perdas"], 1), 860.6, resultados)
    conferir("Cobertura NORMAL", round(normal["cobertura"], 3), 1.146, resultados)
    conferir("Classe da cobertura NORMAL", classificar_cobertura(normal["cobertura"]), "verde", resultados)
    conferir("Eficiência da rede NORMAL", round(normal["eficiencia"], 3), 0.976, resultados)
    conferir("NORMAL: hora em que o banco fica cheio (h)", round(normal["banco_no_sol"]["hora_cheio"], 2), 8.31,
             resultados)
    conferir("NORMAL: excedente não armazenado (kWh)", round(normal["excedente"], 1), 122.6, resultados)
    conferir("NORMAL: banco ao fim do sol (kWh)", round(normal["banco_final"], 1), 553.2, resultados)
    conferir("NORMAL: classe do banco ao fim do sol", classificar_banco(normal["nivel_final"]), "verde", resultados)
    cenario = aplicar_cenario("TEMPESTADE")
    tempestade = distribuir_energia(cenario)
    conferir("TEMPESTADE: banco ao fim do sol (kWh)", round(tempestade["banco_final"], 1), 158.8, resultados)
    conferir("TEMPESTADE: atendimento da prioridade 1 (%)", round(tempestade["atendimento"][1]["percentual"], 1),
             100.0, resultados)
    conferir("TEMPESTADE: atendimento da prioridade 2 (%)", round(tempestade["atendimento"][2]["percentual"], 1),
             28.6, resultados)
    conferir("TEMPESTADE: classe do banco ao fim do sol", classificar_banco(tempestade["nivel_final"]), "vermelho",
             resultados)
    cenario = aplicar_cenario("FALHA_LIGACAO")
    falha = calcular_rota(cenario, "ENE-01", "MED-01")
    conferir("FALHA_LIGACAO: nova rota até o MED-01 (m)", falha["distancia"], 385, resultados)
    cenario = aplicar_cenario("MANUTENCAO_CONTROLE")
    adjacencia_manutencao = montar_adjacencia(cenario)
    conferir("MANUTENCAO_CONTROLE: módulos sem rota", modulos_sem_rota(adjacencia_manutencao, "ENE-01"),
             ["LAB-01"], resultados)
    cenario = aplicar_cenario("ALERTA_MEDICO")
    alerta = distribuir_energia(cenario)
    conferir("ALERTA_MEDICO: cobertura", round(alerta["cobertura"], 3), 1.113, resultados)
    cenario = aplicar_cenario("EXPANSAO")
    expansao = distribuir_energia(cenario)
    conferir("EXPANSAO: cobertura", round(expansao["cobertura"], 3), 1.003, resultados)
    conferir("EXPANSAO: classe da cobertura", classificar_cobertura(expansao["cobertura"]), "amarelo", resultados)
    conferir("EXPANSAO: banco ao fim do sol (kWh)", round(expansao["banco_final"], 1), 486.7, resultados)
    avaliacao = avaliar_expansao(estado, MODULO_EXPANSAO, LIGACOES_EXPANSAO)
    conferir("PRC-01 com a geração atual: expansão aprovada", avaliacao["aprovada"], False, resultados)
    conferir("Potência de pico mínima para o PRC-01 (kW)", round(avaliacao["potencia_minima"], 1), 131.6, resultados)
    conferir("Cenário mais eficiente", comparar_cenarios()["melhor"], "NORMAL", resultados)

    subtitulo("Situações limite")
    vazio = criar_estado()
    vazio["energia"]["carga_inicial_percentual"] = 0
    sem_carga = distribuir_energia(vazio)
    conferir("Banco a 0%: déficit antes da geração (kWh)", round(sem_carga["deficit"], 1), 16.5, resultados)
    conferir("Banco a 0%: saldo ao fim do sol (kWh)", round(sem_carga["banco_final"], 1), 142.3, resultados)
    conferir("Banco a 0%: atendimento da prioridade 4 (%)", round(sem_carga["atendimento"][4]["percentual"], 1),
             84.6, resultados)
    longa = criar_estado()
    incluir_modulo(longa, ("TST-01", "Teste de rota longa", "Rota acima do domínio do modelo", 1, 4, 0, "baixa",
                           "ativo"), [("ENE-01", "TST-01", 12000)])
    rota_longa = calcular_rota(longa, "ENE-01", "TST-01")
    conferir("Rota de 12000 m fora do domínio do modelo de perda", rota_longa["existe"], False, resultados)
    distribuicao_longa = distribuir_energia(longa)
    conferir("Distribuição com rota fora do domínio: perda total (kWh)",
             round(distribuicao_longa["perda_total"], 2), 20.6, resultados)
    protecao = criar_estado()
    protecao["modulos"]["HAB-01"]["status"] = "em manutenção"
    protecao["modulos"]["MED-01"]["status"] = "em manutenção"
    proposta = ("SUP-01", "Suporte de teste", "Ligado só a módulos em manutenção", 1, 1, 0, "alta", "ativo")
    avaliacao = avaliar_expansao(protecao, proposta, [("HAB-01", "SUP-01", 50), ("MED-01", "SUP-01", 50)])
    conferir("Módulo P1 ligado só a módulos em manutenção: expansão aprovada", avaliacao["aprovada"], False,
             resultados)

    subtitulo("Modelos matemáticos")
    limite = mes_limite(normal["demanda_com_perdas"], normal["geracao"], TAXA_CRESCIMENTO_MENSAL)
    conferir("t* do cenário NORMAL (meses)", round(limite, 2), 6.89, resultados)
    passo = passo_gradiente(estado["energia"])
    gradiente = pico_por_gradiente(estado["energia"], 1.0, passo, 0.0001, 1000)
    conferir("Pico pelo método do gradiente (h)", round(gradiente["hora"], 3), 6.165, resultados)
    forte = criar_estado()
    forte["energia"]["potencia_pico_kw"] = 1000
    passo = passo_gradiente(forte["energia"])
    gradiente = pico_por_gradiente(forte["energia"], 1.0, passo, 0.0001, 1000)
    conferir("Pico pelo gradiente com 1000 kW de pico (h)", round(gradiente["hora"], 3), 6.165, resultados)
    fraco = criar_estado()
    fraco["energia"]["fator_solar"] = 0.00001
    passo = passo_gradiente(fraco["energia"])
    gradiente = pico_por_gradiente(fraco["energia"], 1.0, passo, 0.0001, 1000)
    conferir("Pico pelo gradiente com fator solar 0.00001 (h)", round(gradiente["hora"], 3), 6.165, resultados)
    potencia_consumo = normal["demanda_com_perdas"] / DURACAO_SOL_H
    janela = janela_excedente(estado["energia"], potencia_consumo)
    conferir("Início da janela de excedente (h)", round(janela[0], 2), 0.97, resultados)
    conferir("Fim da janela de excedente (h)", round(janela[1], 2), 11.36, resultados)

    subtitulo("Validação de entradas")
    conferir("Número com vírgula", converter_numero("1,5"), 1.5, resultados)
    conferir("Texto rejeitado", converter_numero("abc"), None, resultados)
    conferir("Valor indefinido rejeitado", converter_numero("nan"), None, resultados)
    conferir("Infinito rejeitado", converter_numero("inf"), None, resultados)
    conferir("Identificador PRC-02 aceito", id_valido("PRC-02"), True, resultados)
    conferir("Identificador PRC2 rejeitado", id_valido("PRC2"), False, resultados)
    conferir("Ligação de um módulo com ele mesmo rejeitada",
             validar_ligacao(estado["ligacoes"], "HAB-01", "HAB-01", 10) != "", True, resultados)
    conferir("Ligação repetida rejeitada", validar_ligacao(estado["ligacoes"], "MED-01", "HAB-01", 40) != "", True,
             resultados)

    aprovadas = 0
    for resultado in resultados:
        if resultado:
            aprovadas += 1
    print()
    print("Conferências aprovadas: " + str(aprovadas) + " de " + str(len(resultados)))


if __name__ == "__main__":
    try:
        principal()
    except (EOFError, KeyboardInterrupt):
        # Fim da entrada ou Ctrl+C: encerra sem mensagem de erro.
        print("\nEntrada encerrada. SIGIC finalizado.")
