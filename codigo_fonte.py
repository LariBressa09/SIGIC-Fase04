"""
SIGIC — Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia
Base marciana Aurora Siger — Atividade Integradora da Fase 4 (FIAP)

ARQUIVO PRINCIPAL DE EXECUÇÃO:
    python codigo_fonte.py

Requisitos: Python 3.8 ou superior, usando SOMENTE a biblioteca padrão (math e collections).
Nenhuma biblioteca externa ou framework é necessário.

Organização do arquivo:
    1. Estruturas de dados base (módulos e rede da colônia)
    2. Algoritmos de grafos e redes (BFS, DFS, Dijkstra e simulação de falha)
    3. Modelagem matemática e estatística (cálculo, regressão linear múltipla e logística)
    4. Armazenamento/distribuição de energia e sustentabilidade/governança (ESG)
    5. Interface interativa de terminal (menu principal com 11 opções)
"""

from __future__ import (
    annotations,  # permite as anotações de tipo modernas também no Python 3.8/3.9
)

import math
from collections import deque

# ==============================================================================
# 1. ESTRUTURAS DE DADOS BASE (MÓDULOS E REDE DA COLÔNIA AURORA SIGER)
# ==============================================================================

# Dicionário com os módulos habitáveis/operacionais da colônia.
# Usamos dicionário porque cada módulo é consultado diretamente pela sua sigla
# (chave), e os atributos ficam identificados pelo nome (dicionário interno).
# Cada módulo possui:
# - nome: descrição do setor.
# - prioridade: relevância para a sobrevivência (1 = Crítico/Vital, 2 = Moderado, 3 = Não-essencial).
# - demanda_kw: consumo de energia necessário para o pleno funcionamento (módulos consumidores).
# - geracao_disp_kw: capacidade de geração disponível (somente no Armazenamento de Energia, a fonte).
# - status: estado operacional atual ('ativo' ou 'inativo').
MODULOS = {
    "CC": {"nome": "Centro de Controle", "prioridade": 1, "demanda_kw": 18.0, "status": "ativo"},
    "AE": {"nome": "Armazenamento de Energia", "prioridade": 1, "geracao_disp_kw": 85.0, "status": "ativo"},
    "PO": {"nome": "Produção de Oxigênio", "prioridade": 1, "demanda_kw": 26.0, "status": "ativo"},
    "SM": {"nome": "Suporte Médico", "prioridade": 1, "demanda_kw": 20.0, "status": "ativo"},
    "HAB": {"nome": "Habitação", "prioridade": 2, "demanda_kw": 22.0, "status": "ativo"},
    "AGR": {"nome": "Agricultura", "prioridade": 2, "demanda_kw": 16.0, "status": "ativo"},
    "LC": {"nome": "Laboratório Científico", "prioridade": 3, "demanda_kw": 14.0, "status": "ativo"},
    "COM": {"nome": "Comunicação", "prioridade": 2, "demanda_kw": 8.0, "status": "ativo"},
}

# Grafo DIRECIONADO e PONDERADO que representa a rede física de distribuição de energia,
# implementado como LISTA DE ADJACÊNCIA (dicionário de dicionários): G = (V, E).
# - Chave externa: vértice (módulo) de origem.
# - Chave interna: vértice de destino da aresta orientada.
# A lista de adjacência guarda apenas as ligações existentes, o que evita percorrer
# uma matriz completa em uma rede esparsa (13 arestas entre 8 módulos).
# As arestas são orientadas: existir u -> v não implica v -> u (por exemplo, há COM -> CC
# e CC -> COM, mas as demais ligações têm um único sentido, saindo da fonte AE).
# Propriedades de cada aresta:
# - perda: custo/dissipação resistiva da rota (peso utilizado pelo Dijkstra).
# - capacidade_kw: limite físico de transmissão de potência daquela linha.
# - ativa: flag booleana que indica se a linha está operacional (True) ou com falha (False).
REDE = {
    "AE": {
        "CC": {"perda": 2.5, "capacidade_kw": 60.0, "ativa": True},
        "PO": {"perda": 4.0, "capacidade_kw": 50.0, "ativa": True},
        "HAB": {"perda": 5.5, "capacidade_kw": 45.0, "ativa": True},
    },
    "CC": {
        "SM": {"perda": 3.0, "capacidade_kw": 40.0, "ativa": True},
        "COM": {"perda": 2.0, "capacidade_kw": 30.0, "ativa": True},
        "HAB": {"perda": 3.5, "capacidade_kw": 45.0, "ativa": True},
    },
    "PO": {
        "SM": {"perda": 2.5, "capacidade_kw": 40.0, "ativa": True},
        "AGR": {"perda": 4.5, "capacidade_kw": 35.0, "ativa": True},
    },
    "HAB": {
        "AGR": {"perda": 3.0, "capacidade_kw": 35.0, "ativa": True},
        "LC": {"perda": 4.0, "capacidade_kw": 30.0, "ativa": True},
    },
    "AGR": {
        "LC": {"perda": 3.5, "capacidade_kw": 30.0, "ativa": True},
    },
    "SM": {
        "LC": {"perda": 5.0, "capacidade_kw": 25.0, "ativa": True},
    },
    "COM": {
        "CC": {"perda": 2.0, "capacidade_kw": 30.0, "ativa": True},
    },
    "LC": {},
}


def listar_modulos(modulos: dict) -> None:
    """Exibe todos os módulos da colônia, com status, consumo nominal,
    capacidade de geração e nível de prioridade.
    """
    print("\n=== MÓDULOS DA COLÔNIA AURORA SIGER ===")
    for codigo, dados in modulos.items():
        carga = dados.get("demanda_kw", 0.0)
        geracao = dados.get("geracao_disp_kw", 0.0)
        print(
            f"[{codigo}] {dados['nome']} | Prioridade: {dados['prioridade']} | "
            f"Status: {dados['status']} | Demanda: {carga:.1f} kW | Geração disp.: {geracao:.1f} kW"
        )


def exibir_rede(rede: dict) -> None:
    """Percorre a lista de adjacência e exibe todas as linhas de transmissão,
    com perda, limite de capacidade e estado operacional.
    """
    print("\n=== CONEXÕES DA REDE DE INFRAESTRUTURA ===")
    for origem, vizinhos in rede.items():
        if not vizinhos:
            print(f"{origem} -> (sem saídas diretas)")
            continue
        for destino, info in vizinhos.items():
            estado = "ATIVA" if info["ativa"] else "INATIVA"
            print(
                f"{origem} --(perda: {info['perda']:.1f}, cap: {info['capacidade_kw']:.1f} kW, {estado})--> {destino}"
            )


# ==============================================================================
# 2. ALGORITMOS DE GRAFOS E REDES (BFS, DFS, DIJKSTRA E SIMULAÇÃO DE FALHA)
# ==============================================================================

def bfs_alcance(rede: dict, origem: str) -> dict:
    """Busca em Largura (Breadth-First Search).
    Explora a rede nível a nível a partir da 'origem', usando uma fila FIFO (deque).
    Determina a quantidade mínima de arestas (saltos) até cada módulo alcançável,
    considerando apenas conexões ativas. Não minimiza a perda energética.

    Retorna:
        Dicionário {modulo: distancia_em_saltos}; dicionário vazio se a origem não existir.
    """
    if origem not in rede:
        return {}

    # O dicionário 'visitados' registra a menor quantidade de saltos até cada módulo
    visitados = {origem: 0}
    fila = deque([origem])  # fila FIFO para exploração por camadas

    while fila:
        atual = fila.popleft()
        distancia_atual = visitados[atual]

        for vizinho, info in rede.get(atual, {}).items():
            # Só explora linhas ativas que levam a módulos ainda não visitados
            if info.get("ativa", False) and vizinho not in visitados:
                visitados[vizinho] = distancia_atual + 1
                fila.append(vizinho)

    return visitados


def dfs_caminho(
    rede: dict,
    atual: str,
    destino: str,
    visitados: set | None = None,
    caminho: list | None = None,
) -> list:
    """Busca em Profundidade (Depth-First Search) recursiva.
    Explora um ramo até não haver novos vizinhos ativos e então retrocede (backtracking).
    Responde se uma rota existe e fornece a primeira rota encontrada, conforme a ordem
    dos vizinhos no dicionário; não garante o menor número de arestas nem a menor perda.

    Retorna:
        Lista com os módulos da rota de 'atual' até 'destino', ou lista vazia se não houver rota.
    """
    if visitados is None:
        # Primeira chamada: valida se os módulos informados existem na rede
        if atual not in rede or destino not in rede:
            return []
        visitados = set()  # conjunto: evita ciclos com verificação rápida de pertinência
    if caminho is None:
        caminho = []

    visitados.add(atual)
    caminho.append(atual)

    if atual == destino:
        return list(caminho)

    for vizinho, info in rede.get(atual, {}).items():
        if info.get("ativa", False) and vizinho not in visitados:
            resultado = dfs_caminho(rede, vizinho, destino, visitados, caminho)
            if resultado:
                return resultado

    # Backtracking: remove o módulo atual do caminho, pois ele não levou ao destino
    caminho.pop()
    return []


def dijkstra_menor_perda(rede: dict, origem: str, destino: str) -> tuple[float, list]:
    """Algoritmo de Dijkstra para caminhos mínimos ponderados.
    Encontra a rota com a menor perda acumulada entre dois módulos. É adequado porque
    todos os pesos (perdas) cadastrados são não negativos.

    Retorna:
        Tupla (menor_perda_acumulada, rota_como_lista); (inf, []) se não houver rota ativa.
    """
    if origem not in rede or destino not in rede:
        return float("inf"), []

    # 'custos' guarda a menor perda conhecida da origem até cada módulo (origem = 0, demais = infinito)
    custos = {no: float("inf") for no in rede}
    # 'anteriores' guarda o módulo anterior na melhor rota, para reconstruí-la no final
    anteriores = {no: None for no in rede}
    custos[origem] = 0.0
    nao_visitados = set(rede.keys())

    while nao_visitados:
        # Seleciona o módulo não visitado de menor custo provisório
        # (percorrido na ordem do dicionário para que empates tenham resultado previsível)
        atual = min((no for no in rede if no in nao_visitados), key=lambda no: custos[no])
        if custos[atual] == float("inf") or atual == destino:
            break

        nao_visitados.remove(atual)

        for vizinho, info in rede.get(atual, {}).items():
            if not info.get("ativa", False) or vizinho not in nao_visitados:
                continue

            # Relaxamento de aresta: passar por 'atual' reduz a perda conhecida até 'vizinho'?
            novo_custo = custos[atual] + float(info["perda"])
            if novo_custo < custos[vizinho]:
                custos[vizinho] = novo_custo
                anteriores[vizinho] = atual

    if custos[destino] == float("inf"):
        return float("inf"), []

    # Reconstrução da rota de trás para frente
    rota = []
    passo = destino
    while passo is not None:
        rota.append(passo)
        passo = anteriores[passo]
    rota.reverse()

    return custos[destino], rota


def alternar_conexao(rede: dict, origem: str, destino: str) -> None:
    """Simula a falha ou a reativação de uma linha de transmissão,
    invertendo o campo booleano 'ativa' de uma aresta cadastrada.
    A alteração vale apenas para a execução atual (fica em memória).
    """
    if origem not in rede or destino not in rede:
        print("Módulo inválido. Siglas válidas:", ", ".join(rede))
    elif destino in rede[origem]:
        rede[origem][destino]["ativa"] = not rede[origem][destino]["ativa"]
        estado = "ATIVA" if rede[origem][destino]["ativa"] else "INATIVA"
        print(f"Conexão {origem} -> {destino} agora está {estado}.")
    else:
        print("Conexão direta não encontrada.")


# ==============================================================================
# 3. MODELAGEM MATEMÁTICA E ESTATÍSTICA (CÁLCULO, LINEAR MÚLTIPLA E LOGÍSTICA)
# ==============================================================================

def custo_distribuicao(
    carga_kw: float,
    perda_linear: float = 0.04,
    perda_quadratica: float = 0.0025,
    custo_fixo: float = 12.0,
) -> float:
    """Função não linear do custo de transmissão em função da carga x (kW).
    Equação: C(x) = 12 + 0,04x + 0,0025x^2
    - custo_fixo (12): custo fixo da linha;
    - perda_linear (0,04): coeficiente linear;
    - perda_quadratica (0,0025): aumento acelerado das perdas (efeito Joule,
      proporcional ao quadrado da corrente).
    """
    return custo_fixo + perda_linear * carga_kw + perda_quadratica * (carga_kw ** 2)


def derivada_custo_distribuicao(
    carga_kw: float,
    perda_linear: float = 0.04,
    perda_quadratica: float = 0.0025,
) -> float:
    """Derivada de primeira ordem da função de custo em relação à carga.
    Equação: C'(x) = 0,04 + 0,005x
    Representa a taxa instantânea de variação do custo conforme a carga aumenta.
    """
    return perda_linear + 2.0 * perda_quadratica * carga_kw


def otimizar_carga_minima(
    carga_min: float = 5.0,
    carga_max: float = 120.0,
    passo: float = 0.5,
) -> tuple[float, float, float]:
    """Busca numérica exaustiva, em passos de 0,5 kW, no intervalo [carga_min, carga_max]
    para encontrar a carga de menor custo. Como C'(x) > 0 em todo o intervalo, C cresce
    em todo o domínio e o mínimo fica na extremidade inferior (x = 5 kW).

    Retorna:
        Tupla (melhor_carga, menor_custo, derivada_no_ponto).
    """
    melhor_carga = carga_min
    menor_custo = custo_distribuicao(carga_min)

    x = carga_min
    while x <= carga_max + 1e-9:
        c = custo_distribuicao(x)
        if c < menor_custo:
            menor_custo = c
            melhor_carga = x
        x += passo

    derivada = derivada_custo_distribuicao(melhor_carga)
    return melhor_carga, menor_custo, derivada


def ajustar_regressao_linear_multipla(
    X: list[list[float]],
    y: list[float],
    lr: float = 1e-5,
    epocas: int = 4000,
) -> list[float]:
    """Regressão Linear Múltipla ajustada por descida do gradiente em lote.
    Estima a demanda (y) a partir de três variáveis:
    y ≈ b0 + b1*x1 + b2*x2 + b3*x3

    Parâmetros:
        X: matriz (lista de listas) [tripulantes_ativos, modulos_criticos, carga_termica]
        y: demanda de energia observada
        lr: taxa de aprendizado (learning rate)
        epocas: número de iterações do ajuste

    Retorna:
        Lista de pesos [b0, b1, b2, b3].
    """
    n_amostras = len(y)
    n_features = len(X[0]) if n_amostras > 0 else 0
    # Inicializa b0 e os pesos como zero
    pesos = [0.0] * (n_features + 1)

    for _ in range(epocas):
        grad_b0 = 0.0
        grad_w = [0.0] * n_features

        # Gradiente do Erro Quadrático Médio (MSE)
        for i in range(n_amostras):
            pred = pesos[0] + sum(pesos[j + 1] * X[i][j] for j in range(n_features))
            erro = pred - y[i]
            grad_b0 += erro
            for j in range(n_features):
                grad_w[j] += erro * X[i][j]

        # Atualização dos coeficientes na direção oposta ao gradiente
        pesos[0] -= lr * (2.0 / n_amostras) * grad_b0
        for j in range(n_features):
            pesos[j + 1] -= lr * (2.0 / n_amostras) * grad_w[j]

    return pesos


def prever_linear_multipla(pesos: list[float], features: list[float]) -> float:
    """Aplica a equação b0 + b1*x1 + ... para obter a previsão."""
    return pesos[0] + sum(pesos[j + 1] * features[j] for j in range(len(features)))


def metricas_regressao(y_real: list[float], y_pred: list[float]) -> tuple[float, float]:
    """Calcula o Erro Quadrático Médio (MSE) e o Coeficiente de Determinação (R²).
    R² = 1,0 representa ajuste perfeito aos dados usados no ajuste.
    """
    n = len(y_real)
    mse = sum((y_real[i] - y_pred[i]) ** 2 for i in range(n)) / n
    media_y = sum(y_real) / n
    ss_tot = sum((y_real[i] - media_y) ** 2 for i in range(n))
    ss_res = sum((y_real[i] - y_pred[i]) ** 2 for i in range(n))
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 0.0
    return mse, r2


def sigmoide(z: float) -> float:
    """Função logística (sigmoide): p = 1 / (1 + e^(-z)), que transforma qualquer
    número real em uma probabilidade entre 0 e 1. Protegida contra estouro numérico.
    """
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    exp_z = math.exp(z)
    return exp_z / (1.0 + exp_z)


def ajustar_regressao_logistica(
    X: list[list[float]],
    y_bin: list[int],
    lr: float = 0.01,
    epocas: int = 3000,
) -> list[float]:
    """Regressão Logística para estimar o risco de sobrecarga:
    classe 1 = risco de sobrecarga; classe 0 = operação estável.
    Os pesos são ajustados por descida do gradiente (entropia cruzada binária).
    """
    n_amostras = len(y_bin)
    n_features = len(X[0]) if n_amostras > 0 else 0
    pesos = [0.0] * (n_features + 1)

    for _ in range(epocas):
        grad_b0 = 0.0
        grad_w = [0.0] * n_features

        for i in range(n_amostras):
            z = pesos[0] + sum(pesos[j + 1] * X[i][j] for j in range(n_features))
            p = sigmoide(z)
            erro = p - y_bin[i]
            grad_b0 += erro
            for j in range(n_features):
                grad_w[j] += erro * X[i][j]

        pesos[0] -= lr * (1.0 / n_amostras) * grad_b0
        for j in range(n_features):
            pesos[j + 1] -= lr * (1.0 / n_amostras) * grad_w[j]

    return pesos


def prever_probabilidade_risco(pesos: list[float], features: list[float]) -> float:
    """Calcula z = b0 + b1*x1 + b2*x2 e aplica a sigmoide para obter a probabilidade [0, 1]."""
    z = pesos[0] + sum(pesos[j + 1] * features[j] for j in range(len(features)))
    return sigmoide(z)


def avaliar_classificacao_binaria(y_real: list[int], y_pred: list[int]) -> dict:
    """Calcula acurácia, precisão, recall e os componentes da matriz de confusão
    para avaliar as previsões de risco.
    """
    tp = sum(1 for r, p in zip(y_real, y_pred) if r == 1 and p == 1)
    tn = sum(1 for r, p in zip(y_real, y_pred) if r == 0 and p == 0)
    fp = sum(1 for r, p in zip(y_real, y_pred) if r == 0 and p == 1)
    fn = sum(1 for r, p in zip(y_real, y_pred) if r == 1 and p == 0)

    total = len(y_real)
    acuracia = (tp + tn) / total if total else 0.0
    precisao = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0

    return {
        "acuracia": acuracia,
        "precisao": precisao,
        "recall": recall,
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn,
    }


# --- Dados sintéticos do histórico da colônia (listas de listas) ---
# Variáveis da demanda: [tripulantes_ativos, modulos_criticos_ativos, carga_termica_kw]
X_DEMANDA = [
    [4.0, 3.0, 20.0],
    [6.0, 3.0, 25.0],
    [8.0, 4.0, 30.0],
    [10.0, 4.0, 35.0],
    [12.0, 4.0, 42.0],
    [14.0, 5.0, 48.0],
]
Y_DEMANDA = [72.0, 84.0, 98.0, 112.0, 128.0, 145.0]

# Variáveis de risco: [razao_uso_capacidade, reserva_bateria_fracao]
X_RISCO = [
    [0.45, 0.85],
    [0.55, 0.75],
    [0.65, 0.65],
    [0.72, 0.55],
    [0.82, 0.40],
    [0.90, 0.30],
    [0.95, 0.20],
    [0.50, 0.80],
]
Y_RISCO = [0, 0, 0, 0, 1, 1, 1, 0]


# ==============================================================================
# 4. ARMAZENAMENTO/DISTRIBUIÇÃO DE ENERGIA E SUSTENTABILIDADE / GOVERNANÇA (ESG)
# ==============================================================================

def simular_distribuicao_energia(
    modulos: dict,
    reserva_bateria_kwh: float = 240.0,
    capacidade_bateria_kwh: float = 400.0,
) -> dict:
    """Alocação de energia por prioridade (algoritmo guloso).
    Potência disponível = geração ativa + metade do excedente da bateria acima da
    margem de segurança (25% da capacidade). Os consumidores ativos são ordenados por
    prioridade crescente e, em empate, por demanda crescente; cada módulo é atendido
    integralmente quando ainda resta potência suficiente.
    """
    # Soma da geração dos módulos ativos que produzem energia
    geracao_base = sum(d.get("geracao_disp_kw", 0.0) for d in modulos.values() if d.get("status") == "ativo")
    reserva_segura_kwh = capacidade_bateria_kwh * 0.25  # margem de segurança obrigatória (25%)
    # Apenas o excedente acima da margem de segurança pode ser usado
    energia_extra_disponivel = max(0.0, reserva_bateria_kwh - reserva_segura_kwh)
    potencia_total_disp = geracao_base + energia_extra_disponivel * 0.5

    # Ordena por: 1º prioridade (mais crítico primeiro), 2º menor consumo primeiro
    itens_ordenados = sorted(
        [(cod, d) for cod, d in modulos.items() if d.get("status") == "ativo" and d.get("demanda_kw", 0.0) > 0],
        key=lambda item: (item[1].get("prioridade", 9), item[1].get("demanda_kw", 0.0)),
    )

    # Listas de tuplas (codigo, nome, prioridade, demanda): registros fixos de cada decisão
    atendidos = []
    cortados = []
    restante = potencia_total_disp

    # Algoritmo guloso de alocação de potência
    for codigo, dados in itens_ordenados:
        demanda = float(dados["demanda_kw"])
        if restante >= demanda:
            restante -= demanda
            atendidos.append((codigo, dados["nome"], dados["prioridade"], demanda))
        else:
            cortados.append((codigo, dados["nome"], dados["prioridade"], demanda))

    return {
        "geracao_base_kw": geracao_base,
        "reserva_bateria_kwh": reserva_bateria_kwh,
        "potencia_total_disp_kw": potencia_total_disp,
        "potencia_restante_kw": restante,
        "atendidos": atendidos,
        "cortados": cortados,
    }


def avaliar_sustentabilidade_governanca(
    modulos: dict,
    reserva_bateria_kwh: float,
    capacidade_bateria_kwh: float,
    taxa_reaproveitamento_pct: float = 78.0,
    nova_carga_expansao_kw: float = 15.0,
) -> dict:
    """Avaliação de critérios ESG (sustentabilidade e governança) para uma expansão.
    Calcula o percentual de bateria, a demanda atual, a geração cadastrada e a margem
    de potência após a expansão proposta.

    Regra de aprovação (todas as condições): reserva >= 35%, reaproveitamento >= 70%
    e margem de potência após a nova carga não negativa.
    Índice ESG (0 a 100) = 0,40 * reserva + 0,35 * reaproveitamento + 0,25 * margem.
    O índice e a regra de aprovação devem ser lidos em conjunto.
    """
    pct_bateria = (reserva_bateria_kwh / capacidade_bateria_kwh) * 100.0 if capacidade_bateria_kwh > 0 else 0.0
    demanda_atual = sum(d.get("demanda_kw", 0.0) for d in modulos.values() if d.get("status") == "ativo")
    geracao_base = sum(d.get("geracao_disp_kw", 0.0) for d in modulos.values() if d.get("status") == "ativo")

    margem_com_expansao = geracao_base - (demanda_atual + nova_carga_expansao_kw)
    # Aprovação baseada nas metas combinadas de bateria, reaproveitamento e margem de potência
    expansao_aprovada = (pct_bateria >= 35.0) and (taxa_reaproveitamento_pct >= 70.0) and (margem_com_expansao >= 0.0)

    # Pontuações parciais e índice ESG ponderado
    score_reserva = min(100.0, (pct_bateria / 80.0) * 100.0)
    score_reuso = min(100.0, taxa_reaproveitamento_pct)
    score_margem = 100.0 if margem_com_expansao >= 0 else max(0.0, 100.0 + margem_com_expansao * 2.0)
    indice_esg = 0.4 * score_reserva + 0.35 * score_reuso + 0.25 * score_margem

    return {
        "pct_bateria": pct_bateria,
        "demanda_atual_kw": demanda_atual,
        "geracao_base_kw": geracao_base,
        "margem_com_expansao_kw": margem_com_expansao,
        "expansao_aprovada": expansao_aprovada,
        "indice_esg": indice_esg,
    }


# ==============================================================================
# 5. INTERFACE INTERATIVA DE TERMINAL (MENU PRINCIPAL)
# ==============================================================================

def ler_modulo(rede: dict, mensagem: str) -> str | None:
    """Lê a sigla de um módulo e confirma se ela existe na rede.
    Retorna a sigla em maiúsculas ou None (com mensagem ao usuário) se for inválida.
    """
    codigo = input(mensagem).strip().upper()
    if codigo not in rede:
        print("Módulo inválido. Siglas válidas:", ", ".join(rede))
        return None
    return codigo


def ler_numero(mensagem: str, minimo: float | None = None, maximo: float | None = None) -> float:
    """Lê um número (aceita vírgula ou ponto decimal).
    Lança ValueError se o texto não for numérico ou estiver fora do intervalo.
    """
    valor = float(input(mensagem).strip().replace(",", "."))
    if (minimo is not None and valor < minimo) or (maximo is not None and valor > maximo):
        raise ValueError("valor fora do intervalo")
    return valor


def menu_principal(modulos: dict, rede: dict) -> None:
    """Menu interativo do terminal com onze opções.
    Ajusta os modelos de regressão em memória e oferece consulta e controle
    da infraestrutura da Colônia Aurora Siger.
    """
    pesos_linear = ajustar_regressao_linear_multipla(X_DEMANDA, Y_DEMANDA, lr=1e-4, epocas=5000)
    pesos_logistica = ajustar_regressao_logistica(X_RISCO, Y_RISCO, lr=0.05, epocas=4000)
    reserva_kwh = 260.0      # reserva inicial da bateria (kWh)
    capacidade_kwh = 400.0   # capacidade total da bateria (kWh)

    while True:
        print("\n=== SIGIC — COLÔNIA AURORA SIGER ===")
        print("1. Listar módulos da colônia")
        print("2. Exibir conexões da rede")
        print("3. Executar BFS (alcance em saltos)")
        print("4. Executar DFS (busca de rota em profundidade)")
        print("5. Executar Dijkstra (menor perda acumulada)")
        print("6. Simular falha/reativação de conexão")
        print("7. Otimização de carga/perda (Cálculo Diferencial)")
        print("8. Previsão de demanda (Regressão Linear Múltipla)")
        print("9. Avaliação de risco de sobrecarga (Regressão Logística)")
        print("10. Simular distribuição e armazenamento de energia")
        print("11. Avaliar sustentabilidade e governança (ESG)")
        print("0. Sair")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            listar_modulos(modulos)
        elif opcao == "2":
            exibir_rede(rede)
        elif opcao == "3":
            origem = ler_modulo(rede, "Módulo de origem (ex.: AE): ")
            if origem:
                alcance = bfs_alcance(rede, origem)
                print(f"Alcance em saltos a partir de {origem}: {alcance}")
        elif opcao == "4":
            origem = ler_modulo(rede, "Origem (ex.: AE): ")
            destino = ler_modulo(rede, "Destino (ex.: LC): ") if origem else None
            if origem and destino:
                rota = dfs_caminho(rede, origem, destino)
                print("Rota (DFS):", " -> ".join(rota) if rota else "Sem rota disponível.")
        elif opcao == "5":
            origem = ler_modulo(rede, "Origem (ex.: AE): ")
            destino = ler_modulo(rede, "Destino (ex.: SM): ") if origem else None
            if origem and destino:
                custo, rota = dijkstra_menor_perda(rede, origem, destino)
                if not rota:
                    print("Não há rota ativa entre os módulos.")
                else:
                    print(f"Menor perda: {custo:.2f} | Rota (Dijkstra): {' -> '.join(rota)}")
        elif opcao == "6":
            origem = ler_modulo(rede, "Origem da conexão (ex.: AE): ")
            destino = ler_modulo(rede, "Destino da conexão (ex.: CC): ") if origem else None
            if origem and destino:
                alternar_conexao(rede, origem, destino)
        elif opcao == "7":
            carga_otima, custo_min, deriv = otimizar_carga_minima()
            # Métricas do modelo linear calculadas sobre os próprios dados de ajuste (treinamento)
            y_hat_treino = [prever_linear_multipla(pesos_linear, x) for x in X_DEMANDA]
            mse, r2 = metricas_regressao(Y_DEMANDA, y_hat_treino)
            print(
                f"Carga ótima: {carga_otima:.1f} kW | Custo mín.: {custo_min:.2f} | dC/dx: {deriv:.4f} | "
                f"Modelo linear R²: {r2:.3f} (MSE: {mse:.2f})"
            )
        elif opcao == "8":
            try:
                trip = ler_numero("Tripulantes ativos (ex.: 10): ", minimo=0)
                crit = ler_numero("Módulos críticos ativos (ex.: 4): ", minimo=0)
                term = ler_numero("Carga térmica em kW (ex.: 35): ", minimo=0)
                prev = prever_linear_multipla(pesos_linear, [trip, crit, term])
                print(f"Demanda estimada: {prev:.2f} kW")
            except ValueError:
                print("Entrada numérica inválida.")
        elif opcao == "9":
            try:
                uso = ler_numero("Razão de uso da capacidade (0.0 a 1.2, ex.: 0.85): ", 0.0, 1.2)
                bat = ler_numero("Reserva de bateria em fração (0.0 a 1.0, ex.: 0.35): ", 0.0, 1.0)
                prob = prever_probabilidade_risco(pesos_logistica, [uso, bat])
                # Limiar de decisão: p >= 0,5 -> classe 1 (risco)
                classe = "RISCO ELEVADO (1)" if prob >= 0.5 else "OPERAÇÃO ESTÁVEL (0)"
                print(f"Probabilidade de sobrecarga: {prob:.2%} -> {classe}")
            except ValueError:
                print("Entrada numérica inválida.")
        elif opcao == "10":
            res = simular_distribuicao_energia(modulos, reserva_kwh, capacidade_kwh)
            print(
                f"Geração base: {res['geracao_base_kw']:.1f} kW | Potência total disp.: {res['potencia_total_disp_kw']:.1f} kW | "
                f"Restante: {res['potencia_restante_kw']:.1f} kW"
            )
            print("Módulos atendidos:", [a[0] for a in res["atendidos"]])
            print("Módulos cortados/em espera:", [c[0] for c in res["cortados"]])
        elif opcao == "11":
            try:
                reuso = ler_numero("Taxa de reaproveitamento/eficiência % (ex.: 80): ", 0.0, 100.0)
                exp_kw = ler_numero("Demanda do módulo de expansão kW (ex.: 15): ", minimo=0)
                esg = avaliar_sustentabilidade_governanca(modulos, reserva_kwh, capacidade_kwh, reuso, exp_kw)
                status_exp = "APROVADA" if esg["expansao_aprovada"] else "ADIADA / REVISAR"
                print(
                    f"Bateria: {esg['pct_bateria']:.1f}% | Margem pós-expansão: {esg['margem_com_expansao_kw']:.1f} kW | "
                    f"Índice ESG: {esg['indice_esg']:.1f}/100 | Expansão: {status_exp}"
                )
            except ValueError:
                print("Entrada numérica inválida.")
        elif opcao == "0":
            print("Encerrando SIGIC...")
            break
        else:
            print("Opção inválida. Tente novamente.")


if __name__ == "__main__":
    try:
        menu_principal(MODULOS, REDE)
    except (KeyboardInterrupt, EOFError):
        # Encerramento limpo com Ctrl+C ou fim da entrada, sem exibir erro técnico
        print("\nEncerrando SIGIC...")
