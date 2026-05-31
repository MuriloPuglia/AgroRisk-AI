# AgroRisk AI

## 1. Descrição do Problema

  A operação de equipamentos agrícolas pesados (colheitadeiras, tratores, pulverizadores) está sujeita a riscos operacionais que hoje são tratados de forma reativa: o problema acontece, gera prejuízo, e só então há aprendizado. Uma colheitadeira atolada em solo encharcado pode gerar dezenas de milhares de reais em despesas de resgate, atrasar a janela de colheita e, em casos extremos, resultar em perda total do equipamento.

  O cenário escolhido como foco é o de atolamento ou tombamento de colheitadeira em operação próxima a corpos d'água após períodos de chuva. Esse cenário concentra os fatores de risco mais relevantes do desafio: condição climática recente, tipo e umidade do solo, proximidade de água, declividade do terreno e características do equipamento.
Hoje o operador decide se entra ou não na lavoura com base em experiência e observação visual. Isso funciona em condições óbvias (solo claramente alagado), mas falha nos casos limítrofes — solo aparentemente firme na superfície mas instável em profundidade. É nesses casos que mora a maior parte das ocorrências evitáveis.

Impactos:

- Custos de resgate e reparo 
- Atraso na janela operacional, impactando produtividade da safra
- Aumento de sinistralidade para a seguradora, refletindo em prêmios mais altos
- Risco à segurança do operador em tombamentos

---

## 2. Solução Proposta

  Um score de risco operacional de 0 a 100 entregue ao operador antes do início da operação, calculado a partir de variáveis ambientais, características da gleba e perfil do equipamento. O score vem acompanhado de classificação (Baixo / Médio / Alto) e de uma recomendação objetiva (proceder, ajustar rota, adiar).

O que o sistema entrega:

- **Para o operador**: alerta no app antes de iniciar a operação, com score, nível e recomendação
- **Para o gestor**: visão consolidada de todas as glebas e equipamentos, permitindo priorizar áreas de menor risco
- **Para a seguradora**: dados agregados e anonimizados para refinar cálculo de prêmio e identificar padrões de sinistralidade

Tipo de saída:

- Score numérico de 0 a 100
- Classificação categórica (Baixo / Médio / Alto)
- Recomendação textual (ex.: "Risco alto — recomenda-se adiar 48h ou redirecionar para gleba norte")
- Lista dos fatores que mais contribuíram para o score (explicabilidade)

---

## 3. Personas

#### Persona 1 - Operador de Colheitadeira

  Profissional que opera o equipamento em campo. Experiência prática consolidada, decisões de curto prazo sob pressão de janela operacional. Precisa de informação rápida e clara antes de entrar na lavoura, recomendação objetiva (vai / não vai / ajusta rota), e confiança de que o sistema considera as condições reais do dia. A solução entrega um alerta visual simples no app antes de ligar o equipamento, reduzindo a chance de entrar em área de risco que não estava óbvia visualmente.

#### Persona 2 - Gestor da Fazenda

  Responsável pelo planejamento operacional da propriedade. Coordena múltiplos equipamentos, operadores e glebas. Pensa na janela de colheita, custo e cronograma. Precisa de visão consolidada do risco em todas as glebas, capacidade de priorizar quais áreas operar primeiro, e histórico de eventos para aprender padrões da propriedade. A solução entrega um dashboard com mapa de risco da fazenda, filtros por equipamento e gleba, permitindo replanejar a ordem das operações.

#### Persona 3 - Analista de Risco da Seguradora

  Profissional da Sompo, responsável por avaliar exposição ao risco e calcular prêmios. Trabalha com dados agregados. Precisa de dados anonimizados sobre padrões de risco por região, tipo de solo e equipamento, indicadores de sinistralidade preditiva, e evidência de que clientes que usam a solução têm menor sinistralidade. A solução entrega relatórios agregados e um painel analítico para cruzar fatores de risco com sinistralidade real.

---

## 4. Estruturação dos Dados

#### 4.1 - Definição dos Dados

  Foi desenvolvido um conjunto de dados simulado representando condições reais de operação de máquinas agrícolas, com foco na previsão de risco de atolamento em áreas próximas a corpos d'água após períodos de chuva.

  As variáveis foram definidas com base em fatores ambientais e operacionais que influenciam diretamente esse risco, permitindo representar diferentes cenários de operação.

---

#### 4.2 - Organização das Variáveis

As variáveis foram organizadas em cinco categorias principais:

- **Clima**: chuva acumulada e temperatura  
- **Solo**: tipo e umidade do solo  
- **Localização**: distância até corpos d'água  
- **Operação**: peso do equipamento, tipo de pneu e horário da operação  
- **Histórico**: ocorrências anteriores de atolamento
  
---

#### 4.3 - Tabela das Variáveis

| Variável | Tipo | Unidade | Descrição | Faixa Esperada |
|----------|------|--------|----------|----------------|
| equipamento | Categórico | - | Tipo de máquina (Trator, Colheitadeira, Pulverizador) | - |
| chuva_72h | Numérico | mm | Chuva acumulada nas últimas 72 horas | 0 – 120 |
| tipo_solo | Categórico | - | Tipo de solo (argiloso, franco, arenoso) | - |
| umidade_solo | Numérico | % | Umidade estimada do solo | 0 – 100 |
| declividade | Numérico | ° | Inclinação do terreno | 0 – 20 |
| distancia_agua | Numérico | m | Distância até corpo d'água mais próximo | 1 – 1000 |
| peso_equipamento | Numérico | kg | Peso da máquina agrícola | 5000 – 15000 |
| tipo_pneu | Categórico | - | Tipo de pneu (padrao, esteira, alta_flutuacao) | - |
| hora_operacao | Numérico | hora | Hora do dia da operação | 8 – 16 |
| historico_atolamentos | Numérico | contagem | Ocorrências históricas na área | 0 – 10 |
| temperatura | Numérico | °C | Temperatura ambiente | 10 – 40 |
| ocorrencia_atolamento | Binário | - | 0 = não atolou / 1 = atolou (auxiliar) | 0 / 1 |
| nivel_risco | Categórico | - | **Variável alvo**: BAIXO / MEDIO / ALTO | - |

---

#### 4.4 - Dataset Padronizado

O dataset principal utilizado para treinamento do modelo está disponível em: [dataset_agrorisk.csv](data/dataset_agrorisk.csv)

- **300 registros** com distribuição balanceada (≈33% por classe)
- Gerado pelo script [gerador_dataset.py](python/gerador_dataset.py) com sobreposição intencional de classes para acurácia realista

Análise exploratória e treinamento disponíveis no: [Notebook no Google Colab](agrorisk_colab.ipynb)

---

#### 4.5 - Lógica dos Dados

Os dados foram simulados com base em relações plausíveis observadas no contexto agrícola:

- Maior volume de chuva → aumento da umidade do solo → maior risco  
- Solos argilosos → maior retenção de água → maior risco  
- Menor distância de corpos d'água → maior instabilidade do solo  
- Maior declividade do terreno → aumento do risco de instabilidade e atolamento  
- Maior peso da máquina → maior pressão sobre o solo  
- Tipo de pneu influencia diretamente a tração e estabilidade  
- Temperatura influencia indiretamente a umidade do solo  

A variável **nivel_risco** representa o resultado final, sendo utilizada como variável alvo para um problema de **classificação multiclasse em IA supervisionada** (3 classes: BAIXO, MEDIO, ALTO).

---

#### 4.6 - Cenários de Risco

Com base nas relações definidas no dataset, alguns cenários apresentam maior probabilidade de atolamento:

- Se **chuva_72h alta** e **umidade_solo elevada** → maior risco  
- Se **tipo_solo = argiloso** → maior retenção de água  
- Se **distancia_agua baixa** → solo mais saturado  
- Se **declividade elevada** → maior instabilidade do terreno  
- Se **peso_equipamento alto** em solo úmido → maior pressão  

Essas condições não são regras fixas, mas representam padrões que aumentam a probabilidade de ocorrência de atolamento.

---

#### 4.7 - Origem dos Dados Simulados

Os dados são simulados, mas baseados em padrões plausíveis do mundo real.

Foram considerados:

- Volumes de chuva típicos de dados meteorológicos  
- Comportamento de diferentes tipos de solo  
- Características operacionais de máquinas agrícolas  

As faixas foram definidas para representar condições realistas de operação, garantindo coerência para análise e modelagem.

---

## 5. Arquitetura da Solução

  A solução segue um fluxo dividido em quatro etapas: coleta dos dados de entrada, processamento e preparação, execução do modelo preditivo e entrega da saída ao usuário.

  Os dados climáticos são obtidos automaticamente via API Open-Meteo. Os dados da gleba e do equipamento são inseridos pelo gestor no cadastro. Após a coleta, os dados passam por limpeza, validação e transformação das variáveis categóricas. O modelo recebe essas variáveis processadas, gera uma probabilidade de atolamento e a converte em score de 0 a 100, classificado em nível de risco e traduzido em uma recomendação objetiva para o operador.

```mermaid
flowchart TD
    subgraph ENTRADA["Coleta de Dados"]
        CLI["API Open-Meteo"]
        TER["Cadastro da Gleba"]
        EQP["Cadastro do Equipamento"]
    end

    subgraph PROC["Processamento"]
        CLEAN["Limpeza e Validação"]
        ENC["Encoding de Variáveis Categóricas"]
    end

    subgraph MODELO["Modelo Preditivo"]
        RF["Random Forest"]
        PROB["Probabilidade de Atolamento"]
    end

    subgraph SAIDA["Saída"]
        SCORE["Score de Risco 0 a 100"]
        NIVEL["Classificação: Baixo, Médio ou Alto"]
        REC["Recomendação ao Operador"]
    end

    CLI --> CLEAN
    TER --> CLEAN
    EQP --> CLEAN
    CLEAN --> ENC
    ENC --> RF
    RF --> PROB
    PROB --> SCORE
    SCORE --> NIVEL
    NIVEL --> REC
```

### Descrição dos componentes

**Coleta de Dados**
- **API Open-Meteo** — fornece dados climáticos automaticamente: chuva acumulada nas últimas 72h, umidade do solo e temperatura.
- **Cadastro da Gleba** — inserido pelo gestor: tipo de solo, declividade e distância até corpos d'água.
- **Cadastro do Equipamento** — inserido pelo gestor: peso e tipo de pneu.

**Processamento**
- **Limpeza e Validação** — verificação de valores ausentes e consistência dos dados antes da entrada no modelo.
- **Encoding de Variáveis Categóricas** — conversão de `tipo_solo` e `tipo_pneu` em variáveis numéricas via one-hot encoding, necessário para o funcionamento do modelo.

**Modelo Preditivo**
- **Random Forest** — algoritmo de classificação baseado em conjunto de árvores de decisão. Escolhido por lidar bem com a mistura de variáveis numéricas e categóricas do dataset, ser robusto a outliers e não exigir tuning agressivo para um baseline.
- **Probabilidade de Atolamento** — saída direta do modelo, valor entre 0 e 1 convertido em escala de 0 a 100.

**Saída**
- **Score de Risco 0 a 100** — probabilidade convertida em escala legível.
- **Classificação** — Baixo (0–30), Médio (31–70), Alto (71–100).
- **Recomendação ao Operador** — texto direto baseado no nível de risco: proceder, ajustar rota ou adiar a operação.

---

## 6. Modelo Preditivo — Random Forest

  O problema é tratado como uma **classificação multiclasse**: prever o nível de risco de atolamento em três categorias (`nivel_risco`: BAIXO / MEDIO / ALTO).

**Algoritmo: Random Forest**

  O Random Forest foi escolhido por ser a opção mais defensável para este dataset. Ele lida bem com a mistura de variáveis numéricas e categóricas, é robusto a outliers e oferece feature importance nativa — o que permite identificar quais variáveis mais contribuíram para cada score, entregando explicabilidade direta ao operador.

**Entradas do modelo**

11 variáveis após pré-processamento: `chuva_72h`, `umidade_solo`, `temperatura`, `declividade`, `distancia_agua`, `peso_equipamento`, `hora_operacao`, `historico_atolamentos`, `equipamento`, `tipo_solo` e `tipo_pneu` (últimas três com Label Encoding).

**Saída do modelo**

- Classificação: BAIXO / MEDIO / ALTO
- Score de risco de 0 a 100 (ponderação das probabilidades por classe)
- Recomendação textual para o operador

**Resultados obtidos**

| Métrica | Valor |
|---|---|
| Acurácia no teste (80/20) | ~95% |
| Média validação cruzada (5-fold) | ~89,6% |
| Desvio padrão CV | ~3,5% |

**Métricas de avaliação**

Precision, Recall e F1-Score por classe. O Recall para ALTO recebe ênfase especial: um falso negativo — modelo indicar baixo risco quando o risco é real — representa o custo mais alto do sistema.

**Explicabilidade**

Feature importance do Random Forest indica `distancia_agua`, `umidade_solo` e `chuva_72h` como as variáveis de maior impacto na classificação.

**Evidências do treinamento**

📂 [Gráficos gerados](./prints/evidencias.md) — matriz de confusão, importância das variáveis, mapa de correlação e distribuição de risco.

**Alternativas para sprints futuras**

Gradient Boosting / XGBoost como evolução do baseline, e Regressão Logística como modelo interpretável de comparação.

---

## 7. Dashboard — Interface da Solução

O dashboard foi desenvolvido com **Streamlit** e possui três páginas:

| Página | Público-alvo | Funcionalidade |
|---|---|---|
| **Previsão de Risco** | Operador | Entrada de dados + predição em tempo real com score, nível e recomendação |
| **Visão Geral** | Gestor | Análise exploratória do dataset: distribuição de risco, correlações, filtros |
| **Métricas do Modelo** | Analista | Matriz de confusão, importância de variáveis, acurácia, validação cruzada |

**Funcionalidades:**
- Simulação de sensores IoT (umidade, temperatura, declividade, distância da água, chuva)
- Preenchimento automático do formulário a partir dos dados do sensor
- Score de risco de 0 a 100 com visualização colorida por nível
- Recomendação textual para o operador

**Executar localmente:**
```bash
python -m streamlit run dashboard/app.py
```

---

## 8. Segurança

- Controle de acesso por perfil de usuário
- Proteção de dados em ambiente seguro
- Registro de logs de operação
- Garantia de integridade dos dados

---

## 9. Planejamento das Etapas

#### Sprint 1 ✅ Concluída

- Definição do problema e personas
- Proposta de arquitetura da solução
- Estrutura inicial do repositório

#### Sprint 2 ✅ Concluída

- Criação do dataset padronizado (`data/dataset_agrorisk.csv`, 300 registros, 3 classes)
- Treinamento do modelo Random Forest (acurácia ~95%, CV ~89,6%)
- Integração com banco Oracle (200 registros simulados via `gerador_dados.py`)
- Dashboard Streamlit com previsão em tempo real e simulação de sensores IoT
- Scripts SQL para criação de tabelas e validação de dados

#### Sprint 3 (planejada)

- Integração real com API climática (Open-Meteo)
- Persistência das predições no banco Oracle
- Autenticação por perfil de usuário (operador / gestor / analista)

#### Sprint Final (planejada)

- Testes de campo com dados reais
- Apresentação do protótipo funcional
- Vídeo de demonstração

---

## 10. Divisão de Tarefas

- Pessoa 1: Documentação e personas
- Pessoa 2: Dados e dataset
- Pessoa 3: Modelo preditivo
- Pessoa 4: Arquitetura e segurança
- Pessoa 5: Repositório, README, vídeo e gestão

---

## 11. Estrutura do Projeto

```
AgroRisk-AI/
│
├── README.md
├── agrorisk_colab.ipynb          ← Notebook para Google Colab
│
├── data/
│   ├── dataset_agrorisk.csv      ← Dataset principal (300 registros, 3 classes)
│   └── risco_operacional_200_dados.csv  ← Dados históricos Oracle (Sprint 2)
│
├── models/                        ← Artefatos do modelo treinado
│   ├── random_forest_agrorisk.pkl
│   ├── label_encoders.pkl
│   └── scaler.pkl
│
├── dashboard/
│   └── app.py                    ← Dashboard Streamlit
│
├── python/
│   ├── gerador_dataset.py        ← Geração do dataset padronizado
│   ├── modelo_ml.py              ← Treinamento e avaliação do Random Forest
│   └── gerador_dados.py          ← Inserção de dados no Oracle (Sprint 2)
│
├── sql/
│   ├── create_tables.sql         ← Criação das tabelas Oracle
│   └── consultas_validacao.sql   ← Queries de validação
│
└── prints/
    ├── evidencias.md             ← Registro de evidências da Sprint
    ├── matriz_confusao.png
    ├── importancia_variaveis.png
    ├── mapa_correlacao.png
    └── distribuicao_risco.png
```

---

## 12. Como Rodar o Projeto

### Pré-requisitos

- **Python 3.9+** instalado — [download](https://www.python.org/downloads/)
- **Git** para clonar o repositório — [download](https://git-scm.com/)

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/AgroRisk-AI.git
cd AgroRisk-AI
```

### 2. Instale as dependências

```bash
pip install streamlit scikit-learn pandas numpy matplotlib seaborn
```

### 3. Gere o dataset (opcional — já existe em `data/dataset_agrorisk.csv`)

Se quiser regenerar o dataset do zero:

```bash
python python/gerador_dataset.py
```

Isso cria `data/dataset_agrorisk.csv` com 300 registros balanceados entre as 3 classes.

### 4. Treine o modelo (opcional — artefatos já estão em `models/`)

Se quiser retreinar o modelo do zero:

```bash
python python/modelo_ml.py
```

Isso executa o pipeline completo e gera:
- `models/random_forest_agrorisk.pkl` — modelo treinado
- `models/label_encoders.pkl` — encoders das variáveis categóricas
- `models/scaler.pkl` — normalizador das features
- `prints/matriz_confusao.png` — matriz de confusão
- `prints/importancia_variaveis.png` — importância das variáveis
- `prints/mapa_correlacao.png` — correlação entre variáveis
- `prints/distribuicao_risco.png` — distribuição do risco no dataset

### 5. Inicie o dashboard

```bash
python -m streamlit run dashboard/app.py
```

Acesse em: **http://localhost:8501**

### 6. (Alternativa) Abrir no Google Colab

Faça upload do arquivo `agrorisk_colab.ipynb` no [Google Colab](https://colab.research.google.com/) e execute célula por célula. Não é necessário instalar nada localmente.

---

### Fluxo resumido

```
git clone → pip install → python modelo_ml.py → streamlit run dashboard/app.py
```

| Etapa | O que faz | Obrigatório? |
|---|---|---|
| `gerador_dataset.py` | Gera o CSV com 300 registros | Não (CSV já existe) |
| `modelo_ml.py` | Treina o Random Forest e salva os artefatos | Não (modelos já existem) |
| `streamlit run dashboard/app.py` | Sobe o dashboard na porta 8501 | Sim |

---

## 13. Vídeo de Apresentação

Link do vídeo: https://youtu.be/g8HmcF3Iu34?si=ojcyaJTjPhzfP3SI

---

## Conclusão

O AgroRisk AI propõe uma abordagem inovadora para o setor agrícola, utilizando dados e Inteligência Artificial para antecipar riscos e melhorar a tomada de decisão.

A solução contribui para a redução de prejuízos, aumento da eficiência operacional e maior segurança no uso de equipamentos agrícolas.

----------


# 14. Sprint 2

## 14.1 Integração e Persistência de Dados

Nesta etapa foi implementada a camada de persistência de dados do projeto AgroRisk AI utilizando Oracle SQL Developer e Python.

O objetivo desta etapa foi estruturar o armazenamento das informações operacionais agrícolas para permitir a futura integração com dashboards, alertas operacionais e modelos preditivos.

A integração foi organizada no fluxo:

Sensores/Simulação → Python → Oracle SQL → Persistência dos Dados → Futuras análises e alertas

---

## 14.2 Estrutura do Banco de Dados

Foram criadas tabelas responsáveis pela organização das informações operacionais e armazenamento dos registros simulados.

### Tabelas desenvolvidas

| Tabela | Finalidade |
|---|---|
| `RISCO_OPERACIONAL` | Armazenamento principal dos dados operacionais e classificação de risco |
| `SENSORES_OPERACAO` | Estrutura preparada para futuras integrações com sensores |
| `ALERTAS` | Estrutura preparada para futuras notificações e alertas automáticos |

---

## 14.3 Modelagem das Informações

A tabela principal foi estruturada para armazenar variáveis relacionadas às condições operacionais agrícolas.

### Variáveis utilizadas

| Campo | Descrição |
|---|---|
| `EQUIPAMENTO` | Máquina agrícola utilizada |
| `CHUVA_72H` | Volume de chuva acumulada |
| `UMIDADE_SOLO` | Percentual de umidade do solo |
| `DECLIVIDADE` | Inclinação do terreno |
| `DISTANCIA_AGUA` | Distância de corpos d’água |
| `TEMPERATURA` | Temperatura ambiente |
| `TIPO_SOLO` | Classificação do solo |
| `TIPO_PNEU` | Tipo de pneu do equipamento |
| `DATA_COLETA` | Data de registro |
| `NIVEL_RISCO` | Classificação do risco operacional |

---

## 14.4 Simulação e Inserção dos Dados

Foi desenvolvido um processo de geração de dados simulados utilizando Python.

Os dados foram criados com comportamento coerente para representar cenários agrícolas reais envolvendo:

- Solo seco
- Solo úmido
- Áreas próximas à água
- Terrenos inclinados
- Condições de alto risco operacional

Ao final da simulação, foram inseridos mais de 200 registros no banco de dados Oracle.

---

## 14.5 Validação dos Dados

Após a inserção dos registros, os dados foram validados para garantir coerência entre as variáveis e o nível de risco atribuído.

### Exemplos de validação realizada

| Condição | Resultado esperado |
|---|---|
| Alta chuva + solo úmido + proximidade da água | Risco ALTO |
| Condições moderadas | Risco MÉDIO |
| Baixa chuva + solo seco + distância da água | Risco BAIXO |

A validação confirmou consistência entre os dados simulados e os cenários operacionais representados.

---

## 14.6 Scripts SQL

Os scripts SQL utilizados na criação das tabelas e inserção dos dados estão disponíveis na pasta abaixo:

📂 [Scripts SQL](./sql)

### Arquivos disponíveis

| Arquivo | Finalidade |
|---|---|
| `create_tables.sql` | Criação das tabelas Oracle |
| `consultas_validacao.sql` | Queries de validação e análise dos dados |

---

## 14.7 Scripts Python

Os scripts Python do projeto estão disponíveis na pasta:

📂 [Scripts Python](./python)

### Arquivos disponíveis

| Arquivo | Finalidade |
|---|---|
| `gerador_dados.py` | Geração e inserção de dados simulados no Oracle (Sprint 2) |
| `gerador_dataset.py` | Geração do dataset padronizado para treinamento do modelo ML |
| `modelo_ml.py` | Treinamento, avaliação e persistência do modelo Random Forest |


---

## 14.8 Datasets CSV

Os datasets do projeto estão disponíveis em formato CSV.

📂 [Datasets](./data)

### Arquivos disponíveis

| Arquivo | Descrição |
|---|---|
| `dataset_agrorisk.csv` | Dataset principal: 300 registros, 3 classes (BAIXO/MEDIO/ALTO), usado para treinar o modelo ML |
| `risco_operacional_200_dados.csv` | Base simulada com 200 registros operacionais inseridos no Oracle durante a Sprint 2 |

---

## 14.9 Evidências da Sprint

As evidências da Sprint 2 foram organizadas na pasta:

📂 [Evidências](./prints/evidencias.md)

### Evidências do Banco de Dados Oracle

| # | Evidência |
|---|---|
| 1 | Criação das tabelas `SENSORES_OPERACAO`, `RISCO_OPERACIONAL` e `ALERTAS` no Oracle SQL Developer |
| 2 | Execução dos inserts SQL com 200 registros simulados |
| 3 | Consultas `SELECT` na tabela `SENSORES_OPERACAO` — visualização dos dados armazenados |
| 4 | Validação dos níveis de risco (BAIXO, MEDIO, ALTO) nos dados persistidos |

### Evidências do Modelo de Machine Learning

| # | Evidência |
|---|---|
| 5 | Matriz de confusão — acurácia de ~95% no conjunto de teste |
| 6 | Importância das variáveis — `distancia_agua`, `umidade_solo` e `chuva_72h` são as mais relevantes |
| 7 | Mapa de correlação entre variáveis numéricas do dataset |
| 8 | Distribuição do risco por classe e por tipo de solo |

---

## 14.10 Consultas SQL Realizadas

Foram executadas consultas para validação da persistência e organização dos dados.

### Exemplos

- Quantidade total de registros
- Consulta por nível de risco
- Ordenação por maior risco
- Visualização dos equipamentos cadastrados
