# FIAP - Faculdade de Informática e Administração Paulista

<p align="center">
<a href="https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="FIAP - Faculdade de Informática e Administração Paulista" border="0" width=40% height=40%></a>
</p>

<br>

# AgroRisk AI — Previsão de Risco de Atolamento em Operações Agrícolas

## Grupo AgroRisk

## 👨‍🎓 Integrantes:
- Danilo Lopes Almeida — RM573041
- Ana Beatriz Grião Mariano — RM570058
- Murilo Puglia Nunes — RM568778
- Rodnei Reis — RM57287
- Miryam Marcele Defanti Araújo — RM573988

## 👩‍🏫 Professores:
### Tutor(a)
- Nicolly de Souza
### Coordenador(a)
- Nome do Coordenador

---

## 📜 Descrição

A operação de equipamentos agrícolas pesados (colheitadeiras, tratores, pulverizadores) está sujeita a riscos operacionais que hoje são tratados de forma reativa: o problema acontece, gera prejuízo, e só então há aprendizado. Uma colheitadeira atolada em solo encharcado pode gerar dezenas de milhares de reais em despesas de resgate, atrasar a janela de colheita e, em casos extremos, resultar em perda total do equipamento.

O cenário escolhido como foco é o de atolamento de equipamento em operação próxima a corpos d'água após períodos de chuva. Esse cenário concentra os fatores de risco mais relevantes do desafio: condição climática recente, tipo e umidade do solo, proximidade de água, declividade do terreno e características do equipamento.

Hoje o operador decide se entra ou não na lavoura com base em experiência e observação visual. Isso funciona em condições óbvias (solo claramente alagado), mas falha nos casos limítrofes — solo aparentemente firme na superfície mas instável em profundidade. É nesses casos que mora a maior parte das ocorrências evitáveis.

**A solução proposta** é um score de risco operacional de 0 a 100 entregue ao operador antes do início da operação, calculado a partir de variáveis ambientais, características da gleba e perfil do equipamento. O score vem acompanhado de classificação (BAIXO / MÉDIO / ALTO) e de uma recomendação objetiva (proceder, ajustar rota, adiar).

O sistema entrega:
- **Para o operador**: alerta antes de iniciar a operação, com score, nível e recomendação
- **Para o gestor**: visão consolidada de todas as glebas e equipamentos, permitindo priorizar áreas de menor risco
- **Para a seguradora**: dados agregados para refinar cálculo de prêmio e identificar padrões de sinistralidade

O modelo preditivo utiliza **Random Forest** com classificação multiclasse (BAIXO / MÉDIO / ALTO), treinado com 300 registros simulados baseados em relações reais de solo, clima e operação agrícola. Os resultados obtidos foram: **~95% de acurácia no conjunto de teste** e **~89,6% na validação cruzada (5-fold)**. Os dados climáticos em campo virão de integração com a API Open-Meteo; os dados de solo e equipamento são inseridos pelo operador via dashboard Streamlit, que também simula leituras de sensores IoT para demonstração.

---

## 📁 Estrutura de pastas

```
AgroRisk-AI/
│
├── README.md                         ← Este arquivo
├── agrorisk_colab.ipynb              ← Notebook completo para Google Colab
│
├── assets/                           ← Imagens e recursos estáticos
│
├── data/
│   ├── dataset_agrorisk.csv          ← Dataset principal (300 registros, 3 classes)
│   └── risco_operacional_200_dados.csv  ← Dados históricos Oracle (Sprint 2)
│
├── models/                           ← Artefatos do modelo treinado (pickle)
│   ├── random_forest_agrorisk.pkl
│   ├── label_encoders.pkl
│   └── scaler.pkl
│
├── dashboard/
│   └── app.py                        ← Dashboard Streamlit (3 páginas)
│
├── python/
│   ├── gerador_dataset.py            ← Geração do dataset padronizado
│   ├── modelo_ml.py                  ← Treinamento e avaliação do Random Forest
│   └── gerador_dados.py              ← Inserção de dados no Oracle (Sprint 2)
│
├── sql/
│   ├── create_tables.sql             ← Criação das tabelas Oracle
│   ├── inserts_dados.sql             ← 300 INSERTs para popular a base no SQL Developer
│   └── consultas_validacao.sql       ← Queries de validação
│
└── prints/
    ├── evidencias.md                 ← Registro de evidências da Sprint
    ├── matriz_confusao.png
    ├── importancia_variaveis.png
    ├── mapa_correlacao.png
    └── distribuicao_risco.png
```

---

## 🔧 Como executar o código

### Pré-requisitos

- **Python 3.9 ou superior** — [download](https://www.python.org/downloads/)
- **Git** — [download](https://git-scm.com/)

### Passo 1 — Clone o repositório

```bash
git clone https://github.com/seu-usuario/AgroRisk-AI.git
cd AgroRisk-AI
```

### Passo 2 — Instale as dependências

O jeito mais rápido é o setup guiado, que instala tudo e já cria seu usuário de acesso:

```bash
python setup_projeto.py
```

Se preferir só as dependências:

```bash
pip install -r requirements.txt
```

### Passo 3 — Popular o banco de dados Oracle (opcional)

Existem duas formas de inserir dados no Oracle — escolha a que preferir:

**Opção A — SQL Developer (recomendado)**

Abra o arquivo `sql/inserts_dados.sql` no SQL Developer e execute. Popula as 3 tabelas de uma vez:
- `SENSORES_OPERACAO` — 300 registros de operações
- `ALERTAS` — 300 alertas gerados pelo modelo (score, probabilidades, recomendação)
- `RISCO_OPERACIONAL` — 3 resumos consolidados por equipamento

**Opção B — Python via oracledb**

Insere 200 registros dinamicamente em `SENSORES_OPERACAO`. Requer credenciais Oracle configuradas no script e acesso à rede da FIAP:

```bash
python python/gerador_dados.py
```

---

### Passo 4 — Configure seu usuário de acesso

O dashboard é protegido por login. As credenciais ficam em
`dashboard/config_auth.yaml`, que **não vai para o repositório** — cada pessoa
cria o seu.

```bash
python setup_projeto.py --usuario
```

O script pergunta usuário, nome, e-mail, papel (`admin` ou `operador`) e senha.
A senha é gravada como hash bcrypt; o texto puro não fica em lugar nenhum. Para
adicionar mais gente depois, é só rodar o mesmo comando.

> Se você clonou o repositório e o dashboard reclamar de "Configuração de acesso
> inválida", é porque este passo ainda não foi feito.

### Passo 5 — (Opcional) Regenere o dataset

O arquivo `data/dataset_agrorisk.csv` já está no repositório. Rode este passo apenas se quiser gerar um dataset novo do zero:

```bash
python python/gerador_dataset.py
```

Gera `data/dataset_agrorisk.csv` com 300 registros balanceados entre as 3 classes (BAIXO / MEDIO / ALTO).

### Passo 6 — (Opcional) Retreine o modelo

Os artefatos do modelo já estão na pasta `models/`. Rode este passo apenas se quiser retreinar:

```bash
python python/modelo_ml.py
```

Gera os arquivos em `models/` e os gráficos de avaliação em `prints/`.

### Passo 7 — Inicie o dashboard

```bash
python -m streamlit run dashboard/app.py
```

Acesse em: **http://localhost:8501**

Entre com o usuário criado no **Passo 4**. A sessão fica num cookie, então um F5
não desloga; use o botão **Sair** na barra lateral para encerrar.

O dashboard possui três páginas:
| Página | O que faz |
|---|---|
| **Previsão de Risco** | Insira os dados da operação e receba o score, nível e recomendação |
| **Visão Geral** | Explore o dataset: distribuição de risco, correlações, filtros |
| **Métricas do Modelo** | Veja a matriz de confusão, importância das variáveis e acurácia |

### Alternativa — Google Colab

Faça upload do arquivo `agrorisk_colab.ipynb` em [colab.research.google.com](https://colab.research.google.com/) e execute célula por célula. Nenhuma instalação local é necessária — o notebook inclui todo o pipeline: geração de dados, EDA, treinamento, avaliação e predição.

---

## 🗃 Histórico de lançamentos

* **0.2.0** — Sprint 2 (2026)
    * Dataset padronizado com 300 registros e 3 classes de risco (BAIXO / MEDIO / ALTO)
    * Treinamento do modelo Random Forest (acurácia ~95%, CV ~89,6%)
    * Dashboard Streamlit com 3 páginas e simulação de sensores IoT
    * Integração com banco Oracle — 200 registros simulados persistidos
    * Notebook Google Colab com pipeline completo de ML
    * Scripts SQL para criação de tabelas e validação de dados

* **0.1.0** — Sprint 1 (2026)
    * Definição do problema e personas (operador, gestor, analista de risco)
    * Proposta de arquitetura da solução com fluxo de dados
    * Estrutura inicial do repositório

---

## 📋 Licença

<img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/cc.svg?ref=chooser-v1"><img style="height:22px!important;margin-left:3px;vertical-align:text-bottom;" src="https://mirrors.creativecommons.org/presskit/icons/by.svg?ref=chooser-v1"><p xmlns:cc="http://creativecommons.org/ns#" xmlns:dct="http://purl.org/dc/terms/"><a property="dct:title" rel="cc:attributionURL" href="https://github.com/agodoi/template">MODELO GIT FIAP</a> por <a rel="cc:attributionURL dct:creator" property="cc:attributionName" href="https://fiap.com.br">Fiap</a> está licenciado sobre <a href="http://creativecommons.org/licenses/by/4.0/?ref=chooser-v1" target="_blank" rel="license noopener noreferrer" style="display:inline-block;">Attribution 4.0 International</a>.</p>

---

## 📎 Documentação Técnica Completa

> As seções abaixo detalham a solução para fins de avaliação acadêmica.

---

### 1. Descrição do Problema

A operação de equipamentos agrícolas pesados (colheitadeiras, tratores, pulverizadores) está sujeita a riscos operacionais que hoje são tratados de forma reativa: o problema acontece, gera prejuízo, e só então há aprendizado. Uma colheitadeira atolada em solo encharcado pode gerar dezenas de milhares de reais em despesas de resgate, atrasar a janela de colheita e, em casos extremos, resultar em perda total do equipamento.

O cenário escolhido como foco é o de atolamento ou tombamento de colheitadeira em operação próxima a corpos d'água após períodos de chuva. Esse cenário concentra os fatores de risco mais relevantes do desafio: condição climática recente, tipo e umidade do solo, proximidade de água, declividade do terreno e características do equipamento.

Hoje o operador decide se entra ou não na lavoura com base em experiência e observação visual. Isso funciona em condições óbvias (solo claramente alagado), mas falha nos casos limítrofes — solo aparentemente firme na superfície mas instável em profundidade. É nesses casos que mora a maior parte das ocorrências evitáveis.

Impactos:

- Custos de resgate e reparo
- Atraso na janela operacional, impactando produtividade da safra
- Aumento de sinistralidade para a seguradora, refletindo em prêmios mais altos
- Risco à segurança do operador em tombamentos

---

### 2. Solução Proposta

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

### 3. Personas

#### Persona 1 - Operador de Colheitadeira

Profissional que opera o equipamento em campo. Experiência prática consolidada, decisões de curto prazo sob pressão de janela operacional. Precisa de informação rápida e clara antes de entrar na lavoura, recomendação objetiva (vai / não vai / ajusta rota), e confiança de que o sistema considera as condições reais do dia. A solução entrega um alerta visual simples no app antes de ligar o equipamento, reduzindo a chance de entrar em área de risco que não estava óbvia visualmente.

#### Persona 2 - Gestor da Fazenda

Responsável pelo planejamento operacional da propriedade. Coordena múltiplos equipamentos, operadores e glebas. Pensa na janela de colheita, custo e cronograma. Precisa de visão consolidada do risco em todas as glebas, capacidade de priorizar quais áreas operar primeiro, e histórico de eventos para aprender padrões da propriedade. A solução entrega um dashboard com mapa de risco da fazenda, filtros por equipamento e gleba, permitindo replanejar a ordem das operações.

#### Persona 3 - Analista de Risco da Seguradora

Profissional da Sompo, responsável por avaliar exposição ao risco e calcular prêmios. Trabalha com dados agregados. Precisa de dados anonimizados sobre padrões de risco por região, tipo de solo e equipamento, indicadores de sinistralidade preditiva, e evidência de que clientes que usam a solução têm menor sinistralidade. A solução entrega relatórios agregados e um painel analítico para cruzar fatores de risco com sinistralidade real.

---

### 4. Estruturação dos Dados

#### 4.1 - Definição dos Dados

Foi desenvolvido um conjunto de dados simulado representando condições reais de operação de máquinas agrícolas, com foco na previsão de risco de atolamento em áreas próximas a corpos d'água após períodos de chuva.

As variáveis foram definidas com base em fatores ambientais e operacionais que influenciam diretamente esse risco, permitindo representar diferentes cenários de operação.

#### 4.2 - Organização das Variáveis

As variáveis foram organizadas em cinco categorias principais:

- **Clima**: chuva acumulada e temperatura
- **Solo**: tipo e umidade do solo
- **Localização**: distância até corpos d'água
- **Operação**: peso do equipamento, tipo de pneu e horário da operação
- **Histórico**: ocorrências anteriores de atolamento

#### 4.3 - Tabela das Variáveis

| Variável | Tipo | Unidade | Descrição | Faixa Esperada |
|----------|------|---------|-----------|----------------|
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

#### 4.4 - Dataset Padronizado

O dataset principal utilizado para treinamento do modelo está disponível em: [dataset_agrorisk.csv](data/dataset_agrorisk.csv)

- **300 registros** com distribuição balanceada (≈33% por classe)
- Gerado pelo script [gerador_dataset.py](python/gerador_dataset.py) com sobreposição intencional de classes para acurácia realista

Análise exploratória e treinamento disponíveis no: [Notebook no Google Colab](agrorisk_colab.ipynb)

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

#### 4.6 - Cenários de Risco

| Condição | Risco esperado |
|---|---|
| Alta chuva + solo úmido + proximidade da água | ALTO |
| Solo argiloso + declividade elevada | ALTO |
| Condições moderadas sem fator dominante | MÉDIO |
| Baixa chuva + solo seco + longe da água | BAIXO |

#### 4.7 - Origem dos Dados Simulados

Os dados são simulados, mas baseados em padrões plausíveis do mundo real: volumes de chuva típicos de dados meteorológicos, comportamento de diferentes tipos de solo e características operacionais de máquinas agrícolas. As faixas foram definidas para representar condições realistas de operação, garantindo coerência para análise e modelagem.

---

### 5. Arquitetura da Solução

A solução segue um fluxo dividido em quatro etapas: coleta dos dados de entrada, processamento e preparação, execução do modelo preditivo e entrega da saída ao usuário.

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

**Coleta de Dados**
- **API Open-Meteo** — fornece dados climáticos automaticamente: chuva acumulada nas últimas 72h, umidade do solo e temperatura.
- **Cadastro da Gleba** — inserido pelo gestor: tipo de solo, declividade e distância até corpos d'água.
- **Cadastro do Equipamento** — inserido pelo gestor: peso e tipo de pneu.

**Processamento**
- **Limpeza e Validação** — verificação de valores ausentes e consistência dos dados antes da entrada no modelo.
- **Encoding de Variáveis Categóricas** — conversão de `tipo_solo`, `tipo_pneu` e `equipamento` em variáveis numéricas via Label Encoding.

**Modelo Preditivo**
- **Random Forest** — algoritmo de classificação baseado em conjunto de árvores de decisão. Escolhido por lidar bem com a mistura de variáveis numéricas e categóricas do dataset, ser robusto a outliers e não exigir tuning agressivo para um baseline.
- **Probabilidade de Atolamento** — saída direta do modelo, valor entre 0 e 1 convertido em escala de 0 a 100.

**Saída**
- **Score de Risco 0 a 100** — probabilidade convertida em escala legível.
- **Classificação** — Baixo (0–30), Médio (31–70), Alto (71–100).
- **Recomendação ao Operador** — texto direto baseado no nível de risco: proceder, ajustar rota ou adiar a operação.

---

### 6. Modelo Preditivo — Random Forest

O problema é tratado como uma **classificação multiclasse**: prever o nível de risco de atolamento em três categorias (`nivel_risco`: BAIXO / MEDIO / ALTO).

O Random Forest foi escolhido por ser a opção mais defensável para este dataset. Ele lida bem com a mistura de variáveis numéricas e categóricas, é robusto a outliers e oferece feature importance nativa — o que permite identificar quais variáveis mais contribuíram para cada score, entregando explicabilidade direta ao operador.

**Entradas do modelo**

11 variáveis após pré-processamento: `chuva_72h`, `umidade_solo`, `temperatura`, `declividade`, `distancia_agua`, `peso_equipamento`, `hora_operacao`, `historico_atolamentos`, `equipamento`, `tipo_solo` e `tipo_pneu` (últimas três com Label Encoding).

**Resultados obtidos**

| Métrica | Valor |
|---|---|
| Acurácia no teste (80/20) | ~95% |
| Média validação cruzada (5-fold) | ~89,6% |
| Desvio padrão CV | ~3,5% |

O Recall para ALTO recebe ênfase especial: um falso negativo — modelo indicar baixo risco quando o risco é real — representa o custo mais alto do sistema.

**Explicabilidade**

Feature importance do Random Forest indica `distancia_agua`, `umidade_solo` e `chuva_72h` como as variáveis de maior impacto na classificação.

📂 [Evidências do treinamento](./prints/evidencias.md) — matriz de confusão, importância das variáveis, mapa de correlação e distribuição de risco.

**Alternativas para sprints futuras**

Gradient Boosting / XGBoost como evolução do baseline, e Regressão Logística como modelo interpretável de comparação.

---

### 7. Dashboard — Interface da Solução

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

---

### 8. Segurança

- Controle de acesso por perfil de usuário
- Proteção de dados em ambiente seguro
- Registro de logs de operação
- Garantia de integridade dos dados

---

### 9. Planejamento das Etapas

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

#### Evoluções Futuras

**Dados e sensores**
- Rede de sensores IoT físicos distribuídos nas glebas — umidade do solo, temperatura e declividade em tempo real
- Integração com imagens de satélite (NDVI, índice de vegetação e saturação hídrica do solo)
- Coleta de dados meteorológicos via API Open-Meteo para preenchimento automático dos campos climáticos
- Compartilhamento anônimo de dados entre fazendas vizinhas da mesma microrregião para enriquecer o modelo com padrões locais

**Modelo preditivo**
- Evolução do baseline para Gradient Boosting / XGBoost
- Regressão Logística como modelo paralelo para comparação de explicabilidade
- Retreinamento contínuo com dados reais de campo conforme sinistros são registrados
- Modelo regionalizado por tipo de solo e microclima

**Plataforma e integração**
- Persistência das predições no banco Oracle: ao clicar em "Calcular Risco" no dashboard, os dados do formulário são gravados em `SENSORES_OPERACAO` e o resultado do modelo (score, nível, probabilidades, recomendação) em `ALERTAS` — estrutura de tabelas já criada e aguardando integração via `oracledb` com credenciais por variável de ambiente
- Atualização periódica da tabela `RISCO_OPERACIONAL` com métricas agregadas por equipamento, alimentando o painel do gestor com histórico real de operações
- Autenticação por perfil de usuário — operador (alerta simples), gestor (dashboard completo), analista de risco (relatórios agregados)
- App mobile para o operador receber o alerta antes de ligar o equipamento
- Integração com sistemas de telemetria das próprias máquinas agrícolas (John Deere Operations Center, CNH AFS)

**Análise e seguradora**
- Painel de sinistralidade preditiva para a Sompo cruzar score de risco com ocorrências reais
- Relatórios agregados e anonimizados por região, cultura e perfil de operação
- Score de risco como variável de precificação de apólice

---

### 10. Vídeos de Apresentação

**Sprint 1:** https://youtu.be/g8HmcF3Iu34?si=ojcyaJTjPhzfP3SI

**Sprint 2:** https://youtu.be/I5GuqOxoBCY

---

### 12. Sprint 2 — Integração e Persistência de Dados

Nesta etapa foi implementada a camada de persistência de dados do projeto AgroRisk AI utilizando Oracle SQL Developer e Python.

O objetivo desta etapa foi estruturar o armazenamento das informações operacionais agrícolas para permitir a futura integração com dashboards, alertas operacionais e modelos preditivos.

A integração foi organizada no fluxo:

**Sensores/Simulação → Python → Oracle SQL → Persistência dos Dados → Futuras análises e alertas**

#### 12.1 Estrutura do Banco de Dados

| Tabela | Finalidade |
|---|---|
| `SENSORES_OPERACAO` | Armazenamento principal dos dados operacionais e classificação de risco |
| `ALERTAS` | Estrutura preparada para futuras notificações e alertas automáticos |
| `RISCO_OPERACIONAL` | Análises consolidadas por equipamento e período |

#### 12.2 Variáveis no Banco de Dados

| Campo | Descrição |
|---|---|
| `EQUIPAMENTO` | Máquina agrícola utilizada |
| `CHUVA_72H` | Volume de chuva acumulada |
| `UMIDADE_SOLO` | Percentual de umidade do solo |
| `DECLIVIDADE` | Inclinação do terreno |
| `DISTANCIA_AGUA` | Distância de corpos d'água |
| `TEMPERATURA` | Temperatura ambiente |
| `TIPO_SOLO` | Classificação do solo |
| `TIPO_PNEU` | Tipo de pneu do equipamento |
| `PESO_EQUIPAMENTO` | Peso da máquina (kg) |
| `HORA_OPERACAO` | Hora do dia da operação |
| `HIST_ATOLAMENTOS` | Ocorrências históricas |
| `FONTE_DADOS` | MANUAL / IOT / API |
| `DATA_COLETA` | Timestamp do registro |
| `NIVEL_RISCO` | BAIXO / MEDIO / ALTO |

#### 12.3 Simulação e Inserção

Foi desenvolvido um processo de geração de dados simulados em Python com comportamento coerente para representar cenários agrícolas reais: solo seco, solo úmido, áreas próximas à água, terrenos inclinados e condições de alto risco operacional. Ao final da simulação, foram inseridos **200 registros** no banco de dados Oracle.

#### 12.4 Validação dos Dados

| Condição | Resultado esperado |
|---|---|
| Alta chuva + solo úmido + proximidade da água | Risco ALTO |
| Condições moderadas | Risco MÉDIO |
| Baixa chuva + solo seco + distância da água | Risco BAIXO |

#### 12.5 Scripts SQL

📂 [Scripts SQL](./sql)

| Arquivo | Finalidade |
|---|---|
| `create_tables.sql` | Criação das tabelas Oracle |
| `inserts_dados.sql` | 300 INSERTs gerados a partir do dataset — rodar no SQL Developer |
| `consultas_validacao.sql` | Queries de validação e análise dos dados |

#### 12.6 Scripts Python

📂 [Scripts Python](./python)

| Arquivo | Finalidade |
|---|---|
| `gerador_dados.py` | Geração e inserção de dados simulados no Oracle |
| `gerador_dataset.py` | Geração do dataset padronizado para treinamento do modelo ML |
| `modelo_ml.py` | Treinamento, avaliação e persistência do modelo Random Forest |

#### 12.7 Datasets CSV

📂 [Datasets](./data)

| Arquivo | Descrição |
|---|---|
| `dataset_agrorisk.csv` | Dataset principal: 300 registros, 3 classes (BAIXO/MEDIO/ALTO), usado para treinar o modelo ML |
| `risco_operacional_200_dados.csv` | Base simulada com 200 registros operacionais inseridos no Oracle |

#### 12.8 Evidências da Sprint

📂 [Evidências](./prints/evidencias.md)

**Banco de Dados Oracle**

| # | Evidência |
|---|---|
| 1 | Criação das tabelas `SENSORES_OPERACAO`, `ALERTAS` e `RISCO_OPERACIONAL` no Oracle SQL Developer |
| 2 | Execução do `inserts_dados.sql` — dados inseridos nas 3 tabelas |
| 3 | Consultas de validação — verificação da consistência dos dados por nível de risco |

**Dashboard Streamlit**

| # | Evidência |
|---|---|
| 4 | Previsão de Risco — formulário vazio com sensores IoT e tabela de referência (persona: operador) |
| 5 | Previsão de Risco — cenário ALTO: score 98.9, probabilidade 97.7%, recomendação de suspensão |
| 6 | Previsão de Risco — cenário MÉDIO: score 54.5, probabilidade 86.7%, recomendação de cautela |
| 7 | Previsão de Risco — cenário BAIXO: score 2.0, probabilidade 95.9%, condições favoráveis |
| 8 | Visão Geral — distribuição de risco, boxplot de umidade, risco por tipo de solo, scatter chuva vs. distância (persona: gestor) |
| 9 | Métricas do Modelo — matriz de confusão, feature importance, classification report, validação cruzada 5-fold (persona: analista) |

**Modelo de Machine Learning (gráficos gerados pelo script)**

| # | Evidência |
|---|---|
| 10 | Matriz de confusão — acurácia de ~95% no conjunto de teste |
| 11 | Importância das variáveis — `distancia_agua`, `umidade_solo` e `declividade` são as mais relevantes |
| 12 | Mapa de correlação entre variáveis numéricas do dataset |
| 13 | Distribuição do risco por classe e por tipo de solo |

#### 12.9 Consultas SQL Realizadas

- Quantidade total de registros
- Consulta por nível de risco
- Ordenação por maior risco
- Visualização dos equipamentos cadastrados
