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
| chuva_72h | Numérico | mm | Chuva acumulada nas últimas 72 horas | 0 – 120 |
| tipo_solo | Categórico | - | Tipo de solo (argiloso, arenoso, franco, misto) | - |
| umidade_solo | Numérico | % | Umidade estimada do solo | 20 – 100 |
| declividade | Numérico | % | Inclinação do terreno | 0 – 15 |
| distancia_agua | Numérico | m | Distância até corpo d'água mais próximo | 1 – 300 |
| peso_equipamento | Numérico | kg | Peso da máquina agrícola | 5000 – 15000 |
| tipo_pneu | Categórico | - | Tipo de pneu (esteira, padrão, alta flutuação) | - |
| hora_operacao | Numérico | hora | Hora do dia da operação | 0 – 23 |
| historico_atolamentos | Numérico | contagem | Ocorrências nos últimos 12 meses | 0 – 10 |
| temperatura | Numérico | °C | Temperatura ambiente | 10 – 40 |
| ocorrencia_atolamento | Binário | - | 0 = não atolou / 1 = atolou | - |

---

#### 4.4 - Exemplo de Dataset Simulado

Exemplo de dataset: [dataset_exemplo.csv](data/dataset_exemplo.csv)

Análise exploratória completa disponível em: [Notebook no Google Colab](https://colab.research.google.com/drive/1Fyh3D1CHSyGYSf4kCDrNL-DWcD1EUzF3)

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

A variável **ocorrencia_atolamento** representa o resultado final, sendo utilizada como variável alvo para um problema de **classificação de risco em IA supervisionada**.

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

## 6. Proposta do Modelo Preditivo

  O problema é tratado como uma **classificação binária**: prever se haverá ou não ocorrência de atolamento (`ocorrencia_atolamento = 0 ou 1`).

**Algoritmo baseline: Random Forest**

  O Random Forest foi escolhido como ponto de partida por ser a opção mais defensável para este dataset. Ele lida bem com a mistura de variáveis numéricas e categóricas presente nos dados, é robusto a outliers e não exige tuning agressivo para entregar um baseline confiável. Além disso, oferece feature importance nativa — o que permite identificar quais variáveis mais contribuíram para cada score, entregando explicabilidade direta ao operador.

**Entradas do modelo**

Todas as variáveis do dataset após processamento: `chuva_72h`, `umidade_solo`, `temperatura`, `declividade`, `distancia_agua`, `peso_equipamento`, `hora_operacao`, `historico_atolamentos`, e as variáveis geradas pelo encoding de `tipo_solo` e `tipo_pneu`.

**Saída do modelo**

Probabilidade de ocorrência convertida em score de 0 a 100, com classificação em faixas: Baixo (0–30), Médio (31–70) e Alto (71–100).

**Métricas de avaliação previstas**

  Precisão, Recall, F1-Score e AUC-ROC. O Recall receberá ênfase especial: um falso negativo — o modelo indicar baixo risco quando o risco é real — significa o equipamento atolar de fato, que é o custo mais alto do sistema.

**Explicabilidade**

  O top 3 de fatores que mais contribuíram para o score será exibido ao operador (ex.: "Chuva 72h: 85mm | Solo argiloso | Distância até rio: 40m"), gerado via feature importance do modelo.

**Alternativas para sprints futuras**

Gradient Boosting / XGBoost como evolução do baseline, e Regressão Logística como modelo interpretável de comparação.

> Nesta Sprint 1 nenhum modelo está treinado — esta seção representa a proposta de abordagem.

---

## 7. Interface da Solução

O sistema contará com um dashboard que apresenta:

- Score de risco em tempo real
- Indicadores visuais por cores
- Alertas automáticos
- Recomendações operacionais

**Exemplo de visualização (wireframe)**

```
|      AgroRisk AI Dashboard      |
|---------------------------------|
| RISCO: 82 (ALTO)                |
| Clima: Chuva forte              |
| Solo: Muito úmido               |
| Operação: Colheita              |
| Recomendação: NÃO OPERAR        |
```

  Esse exemplo ilustra como o usuário (operador ou gestor) visualizaria as informações e tomaria decisões com base nos alertas gerados pelo sistema.

---

## 8. Segurança

- Controle de acesso por perfil de usuário
- Proteção de dados em ambiente seguro
- Registro de logs de operação
- Garantia de integridade dos dados

---

## 9. Planejamento das Próximas Etapas

#### Sprint 2

- Criação do dataset completo
- Implementação inicial do modelo de IA

#### Sprint 3

- Desenvolvimento do dashboard
- Integração dos dados

#### Sprint Final

- Protótipo funcional
- Testes e validação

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
├── data/
└── video/
```

---

## 12. Vídeo de Apresentação

Link do vídeo: https://youtu.be/g8HmcF3Iu34?si=ojcyaJTjPhzfP3SI

---

## Conclusão

O AgroRisk AI propõe uma abordagem inovadora para o setor agrícola, utilizando dados e Inteligência Artificial para antecipar riscos e melhorar a tomada de decisão.

A solução contribui para a redução de prejuízos, aumento da eficiência operacional e maior segurança no uso de equipamentos agrícolas.

----------


# 13. Sprint 2

## 13.1 Integração e Persistência de Dados

Nesta etapa foi implementada a camada de persistência de dados do projeto AgroRisk AI utilizando Oracle SQL Developer e Python.

O objetivo desta etapa foi estruturar o armazenamento das informações operacionais agrícolas para permitir a futura integração com dashboards, alertas operacionais e modelos preditivos.

A integração foi organizada no fluxo:

Sensores/Simulação → Python → Oracle SQL → Persistência dos Dados → Futuras análises e alertas

---

## 13.2 Estrutura do Banco de Dados

Foram criadas tabelas responsáveis pela organização das informações operacionais e armazenamento dos registros simulados.

### Tabelas desenvolvidas

| Tabela | Finalidade |
|---|---|
| `RISCO_OPERACIONAL` | Armazenamento principal dos dados operacionais e classificação de risco |
| `SENSORES_OPERACAO` | Estrutura preparada para futuras integrações com sensores |
| `ALERTAS` | Estrutura preparada para futuras notificações e alertas automáticos |

---

## 13.3 Modelagem das Informações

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

## 13.4 Simulação e Inserção dos Dados

Foi desenvolvido um processo de geração de dados simulados utilizando Python.

Os dados foram criados com comportamento coerente para representar cenários agrícolas reais envolvendo:

- Solo seco
- Solo úmido
- Áreas próximas à água
- Terrenos inclinados
- Condições de alto risco operacional

Ao final da simulação, foram inseridos mais de 200 registros no banco de dados Oracle.

---

## 13.5 Validação dos Dados

Após a inserção dos registros, os dados foram validados para garantir coerência entre as variáveis e o nível de risco atribuído.

### Exemplos de validação realizada

| Condição | Resultado esperado |
|---|---|
| Alta chuva + solo úmido + proximidade da água | Risco ALTO |
| Condições moderadas | Risco MÉDIO |
| Baixa chuva + solo seco + distância da água | Risco BAIXO |

A validação confirmou consistência entre os dados simulados e os cenários operacionais representados.

---

## 13.6 Scripts SQL

Os scripts SQL utilizados na criação das tabelas e inserção dos dados estão disponíveis na pasta abaixo:

📂 [Scripts SQL](./sql)

### Arquivos disponíveis

| Arquivo | Finalidade |
|---|---|
| `create_tables.sql` | Criação das tabelas |
| `inserts_dados.sql` | Inserção dos registros simulados |
| `consultas.sql` | Queries de validação e análise |

---

## 13.7 Scripts Python

Os códigos Python utilizados para geração e organização dos dados simulados estão disponíveis na pasta:

📂 [Scripts Python](./python/gerador_dados.py)

### Arquivos disponíveis

| Arquivo | Finalidade |
|---|---|
| `gerador_dados.py` | Geração dos dados simulados |


---

## 13.8 Dataset CSV

O dataset gerado para validação e persistência também foi disponibilizado em formato CSV.

📂 [Dataset CSV](./data/risco_operacional_200_dados.cvs)

### Arquivo disponível

| Arquivo | Descrição |
|---|---|
| `risco_operacional_200_dados.cvs` | Base simulada com os registros operacionais |

---

## 13.9 Evidências da Sprint

As capturas de tela da execução do projeto foram organizadas na pasta:

📂 [Evidências da Sprint](./prints/prints.md)

### Evidências incluídas

## 1 - Tabelas Criadas
Print demonstrando a criação das tabelas `SENSORES_OPERACAO`, `RISCO_OPERACIONAL` e `ALERTAS` no Oracle SQL Developer.

## 2 - 200 Dados Inseridos
Print mostrando a execução dos inserts SQL e a persistência dos aproximadamente 200 registros simulados no banco de dados.

## 3 - Visualização dos Dados
Print exibindo consultas `SELECT` realizadas na tabela `RISCO_OPERACIONAL`, permitindo visualizar os registros armazenados.

## 4 - Validação dos Riscos
Print demonstrando a validação dos níveis de risco (`BAIXO`, `MEDIO` e `ALTO`) presentes nos dados persistidos.

---

## 13.10 Consultas SQL Realizadas

Foram executadas consultas para validação da persistência e organização dos dados.

### Exemplos

- Quantidade total de registros
- Consulta por nível de risco
- Ordenação por maior risco
- Visualização dos equipamentos cadastrados
