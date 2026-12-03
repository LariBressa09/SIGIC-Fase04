# 🏙️ SIGIC-Fase04

**Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia**

O SIGIC é uma aplicação de terminal em Python que representa computacionalmente a infraestrutura da base marciana **Aurora Siger** e otimiza a sua rede energética e operacional. Os módulos da colônia são vértices de um **grafo direcionado e ponderado**, e o sistema reúne buscas BFS e DFS, rota de menor perda com Dijkstra, simulação de falhas, alocação de energia por prioridade, modelagem matemática e avaliação de critérios ESG.

---

## 👥 1. Equipe

* **Aldo Roschel** — RM 575601
* **Larissa Bressanini Lehn** — RM 575921
* **Nicole Luiza Mascarenhas Zerbato** — RM 575981
* **Kelven Carlos Luiz de Souza** — RM 575105

---

## 🎯 2. Principais objetivos

* **Modelagem de rede:** representar os módulos da colônia (habitação, centro de controle, armazenamento de energia, agricultura, laboratório, comunicação, suporte médico e produção de oxigênio) como vértices e as conexões como arestas de um grafo.
* **Algoritmos e otimização:** implementar em Python algoritmos de busca e de caminhos mínimos (BFS, DFS e Dijkstra) para explorar a rede, otimizar rotas de distribuição e simular falhas de conexão.
* **Modelagem matemática:** analisar fenômenos operacionais, como o custo e a perda na distribuição de energia, a demanda e o risco de sobrecarga.
* **Sustentabilidade e governança:** aplicar conceitos ESG para usar a energia de forma eficiente, priorizar sistemas vitais e organizar a expansão da base.

---

## ▶️ 3. Como executar

**Requisitos:** Python **3.8 ou superior**. Só a biblioteca padrão é usada (`math` e `collections`), então **não é preciso instalar nada**.

```bash
python codigo_fonte.py
```

---

## 📁 4. Arquivos do projeto

| Arquivo | Descrição |
|---|---|
| `codigo_fonte.py` | **Arquivo principal de execução**, com todo o sistema em Python |
| `rede_colonia.pdf` | Mapa visual da rede (grafo direcionado ponderado) e fluxograma operacional |
| `documentacao_complementar.pdf` | Relatório técnico do projeto |
| `link_video.txt` | Link do vídeo de apresentação no YouTube (não listado) |
| `README.md` | Este guia |

---

## 🧭 5. Menu do sistema (11 opções)

| Opção | Funcionalidade | Conteúdo aplicado |
|---|---|---|
| 1 | Listar módulos da colônia | Dicionários |
| 2 | Exibir conexões da rede | Lista de adjacência |
| 3 | BFS: alcance em saltos | Busca em largura |
| 4 | DFS: busca de rota em profundidade | Busca em profundidade |
| 5 | Dijkstra: menor perda acumulada | Caminhos mínimos |
| 6 | Simular falha/reativação de conexão | Simulação operacional |
| 7 | Otimização de carga/perda | Cálculo diferencial e otimização |
| 8 | Previsão de demanda | Regressão linear múltipla |
| 9 | Avaliação de risco de sobrecarga | Regressão logística |
| 10 | Simular distribuição e armazenamento de energia | Armazenamento e distribuição / smart grid |
| 11 | Avaliar sustentabilidade e governança | ESG |
| 0 | Sair | — |

---

## 🛰️ 6. Infraestrutura modelada

| Sigla | Módulo | Prioridade | Demanda (kW) | Estado |
|---|---|---|---|---|
| CC | Centro de Controle | 1 | 18 | ativo |
| AE | Armazenamento de Energia | 1 | – (85 kW disponíveis) | ativo |
| PO | Produção de Oxigênio | 1 | 26 | ativo |
| SM | Suporte Médico | 1 | 20 | ativo |
| HAB | Habitação | 2 | 22 | ativo |
| AGR | Agricultura | 2 | 16 | ativo |
| LC | Laboratório Científico | 3 | 14 | ativo |
| COM | Comunicação | 2 | 8 | ativo |

* **Prioridade:** 1 = sistemas vitais, 2 = sistemas moderados, 3 = módulos não essenciais.
* **Fonte:** o AE é a fonte modelada (85 kW). A soma das demandas cadastradas é de **124 kW**. A reserva da bateria é informada separadamente, em kWh (260 kWh de 400 kWh).
* **Rede:** grafo `G = (V, E)` **direcionado e ponderado**, com 8 vértices e 13 arestas orientadas. Cada aresta tem **perda** (peso do Dijkstra), **capacidade de transmissão em kW** e estado **ativa/inativa**. Uma aresta de `u` para `v` não implica uma aresta de `v` para `u`.

---

## 🧱 7. Estruturas de dados

| Estrutura | Onde é usada |
|---|---|
| **Dicionários** | `MODULOS` (sigla → dados do módulo) e `REDE` (origem → vizinhos, como lista de adjacência), além dos dicionários internos com as propriedades de vértices e arestas |
| **Tuplas** | Registros `(sigla, nome, prioridade, demanda)` dos módulos atendidos ou cortados na distribuição |
| **Listas** | Rotas, dados de treinamento (`X_DEMANDA`, `X_RISCO`), módulos atendidos e pesos dos modelos |
| **Conjuntos** | Módulos visitados (DFS) e módulos ainda não processados (Dijkstra) |
| **Fila (`deque`)** | Exploração por camadas no BFS |

A lista de adjacência evita percorrer uma matriz completa em uma rede esparsa.

---

## 📐 8. Modelagem matemática

**Custo não linear de transmissão (opção 7):**

$$C(x) = 12 + 0{,}04x + 0{,}0025x^2 \qquad C'(x) = 0{,}04 + 0{,}005x$$

* `x` = carga (kW); `12` = custo fixo; `0,04` = coeficiente linear; `0,0025x²` = aumento acelerado das perdas (efeito Joule).
* No intervalo de 5 a 120 kW, `C'(x) > 0`, então o custo cresce em todo o domínio. A busca em passos de 0,5 kW retorna o mínimo em `x = 5 kW`, com `C(5) = 12,2625` e `C'(5) = 0,065`.

**Regressão linear múltipla (opção 8):** `ŷ = b0 + b1·x1 + b2·x2 + b3·x3`, onde `x1` = tripulantes ativos, `x2` = módulos críticos ativos e `x3` = carga térmica. O modelo é ajustado por descida do gradiente (5.000 épocas, taxa 10⁻⁴). Nos dados de treinamento, `MSE = 6,94` e `R² ≈ 0,989`.

**Regressão logística (opção 9):** `z = b0 + b1·x1 + b2·x2` e `p = 1 / (1 + e^(−z))`, onde `x1` = razão de uso da capacidade e `x2` = fração de reserva da bateria. O limiar de decisão é `p ≥ 0,5` (classe 1 = risco de sobrecarga).

---

## 🌱 9. Distribuição de energia e ESG

* **Distribuição (opção 10):** a margem de segurança é de 25% × 400 = 100 kWh. Do excedente de 160 kWh, o modelo converte metade (80 kW), que somada aos 85 kW de geração dá **165 kW disponíveis**. Os consumidores são atendidos por prioridade crescente e, em empate, por demanda crescente. No cenário padrão, os sete consumidores são atendidos e sobram **41 kW**.
* **ESG (opção 11):** a expansão é aprovada somente se a reserva for de pelo menos 35%, o reaproveitamento de pelo menos 70% **e** a margem de potência após a nova carga não for negativa. Índice = 0,40 × reserva + 0,35 × reaproveitamento + 0,25 × margem.
* **Governança:** decisões de corte ou expansão devem preservar primeiro os sistemas vitais, explicitar unidades e limites, registrar as premissas e permitir revisão humana.

---

## 🧪 10. Exemplos de execução

**Dijkstra: do Armazenamento de Energia ao Suporte Médico (opção 5)**
```text
Origem (ex.: AE): AE
Destino (ex.: SM): SM
Menor perda: 5.50 | Rota (Dijkstra): AE -> CC -> SM
```

**Simulação de falha na linha AE → CC (opção 6) e nova rota (opção 5)**
```text
Conexão AE -> CC agora está INATIVA.
Menor perda: 6.50 | Rota (Dijkstra): AE -> PO -> SM
```

**BFS a partir de AE (opção 3)**
```text
Alcance em saltos a partir de AE: {'AE': 0, 'CC': 1, 'PO': 1, 'HAB': 1, 'SM': 2, 'COM': 2, 'AGR': 2, 'LC': 2}
```

**DFS de AE até LC (opção 4)**
```text
Rota (DFS): AE -> CC -> SM -> LC
```

**Otimização (opção 7)**
```text
Carga ótima: 5.0 kW | Custo mín.: 12.26 | dC/dx: 0.0650 | Modelo linear R²: 0.989 (MSE: 6.94)
```

**Previsão de demanda e risco (opções 8 e 9)**
```text
Demanda estimada: 109.85 kW                                   (10 tripulantes, 4 críticos, 35 kW)
Probabilidade de sobrecarga: 78.10% -> RISCO ELEVADO (1)      (uso 0.85, bateria 0.35)
```

**Distribuição de energia (opção 10)**
```text
Geração base: 85.0 kW | Potência total disp.: 165.0 kW | Restante: 41.0 kW
Módulos atendidos: ['CC', 'SM', 'PO', 'COM', 'AGR', 'HAB', 'LC']
Módulos cortados/em espera: []
```

**ESG: reaproveitamento de 78% e expansão de 15 kW (opção 11)**
```text
Bateria: 65.0% | Margem pós-expansão: -54.0 kW | Índice ESG: 59.8/100 | Expansão: ADIADA / REVISAR
```

---

## 🎬 11. Vídeo de apresentação

O link do vídeo (YouTube, não listado) está no arquivo `link_video.txt`.
