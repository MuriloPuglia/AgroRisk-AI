Atue como arquiteto de softwares.
Eu e meu grupo recebemos a ativide de AgroRisk-AI\AgroRisk-AI\temp\context.md

e separamos as atividade em 

Divisão sugerida (grupo de 5)
Pessoa	Frente	Entrega
1	Backend & orquestração	API em Python que recebe os dados, valida, chama o banco e o modelo, trata exceções
2	Engenharia de dados	Schema do banco, scripts de persistência (dados brutos + scores), pipeline de integridade histórica
3	Integração de fontes	Simulador/gerador dos dados de telemetria, ambiente e operação; validação de consistência das entradas
4	Segurança	Autenticação nas APIs, proteção de dados sensíveis, logs de auditoria (quem chamou o quê, quando)
5	Interface & documentação	Dashboard, diagrama final, README, roteiro e gravação do vídeo


Faça uma analise no projeto e crie 5 prompt(em AgroRisk-AI\AgroRisk-AI\temp\prompts) especificos e bem detalhados para cada etapa considerando a estrutura atual do projeto. Para cada integrante construir sua parte.



O projeto **AgroRisk AI — Previsão de Risco de Atolamento em Operações Agrícolas** é uma solução inteligente e preditiva voltada para o setor do agronegócio. O seu principal objetivo é **prever o risco de atolamento de maquinários agrícolas pesados** (como colheitadeiras, tratores e pulverizadores) antes do início das operações de campo, transformando uma gestão que historicamente é reativa em uma abordagem totalmente proativa.

Abaixo, detalho o funcionamento, a estrutura e a tecnologia do projeto, além de trazer uma perspectiva de especialista de como escalá-lo utilizando a nuvem (GCP) e canais de comunicação.

---

### 1. O Problema que o Projeto Resolve
A operação de equipamentos agrícolas pesados é altamente vulnerável a fatores ambientais. Quando uma máquina atola (especialmente perto de corpos d'água após períodos de chuva), as consequências são graves:
* Custos elevadíssimos com operações de resgate e guincho.
* Perda de janelas ideais de colheita.
* Risco de perda total do equipamento e danos ao solo.

Atualmente, os operadores decidem entrar ou não na lavoura com base na experiência visual, o que falha em cenários limítrofes (quando o solo parece seco na superfície, mas está instável na subsuperfície).

---

### 2. A Solução Proposta
O **AgroRisk AI** calcula um **Score de Risco de 0 a 100** baseado em variáveis ambientais, dados do solo e características físicas da máquina. A partir desse score, o sistema classifica o risco e fornece uma recomendação direta:
* **Risco BAIXO**: Recomendação para prosseguir com a operação.
* **Risco MÉDIO**: Recomendação de atenção e ajuste de rotas.
* **Risco ALTO**: Recomendação para adiar ou suspender a operação.

A solução atende a três perfis (personas) diferentes:
1. **O Operador**: Recebe o alerta e a recomendação clara antes de colocar a máquina em campo.
2. **O Gestor Agrícola**: Visualiza um painel consolidado com a situação de todas as glebas e frotas de maquinários.
3. **A Seguradora**: Obtém histórico de dados agregados para refinar o cálculo de sinistralidade e prêmios de seguro agrícola.

---

### 3. Arquitetura e Estrutura do Projeto
O projeto está organizado da seguinte forma:

* **`dashboard/app.py`**: Um aplicativo interativo desenvolvido em **Streamlit** que simula dados de sensores IoT e oferece três visões:
  1. *Previsão de Risco*: Formulário dinâmico para simular operações em tempo real.
  2. *Visão Geral*: Análise exploratória dos dados históricos (gráficos de umidade, correlações, etc.).
  3. *Métricas do Modelo*: Detalhamento técnico da performance do modelo para analistas.
* **`models/`**: Contém os arquivos binários serializeis (`.pkl`) do modelo de Machine Learning, escalonador de dados (`scaler.pkl`) e codificadores de categorias (`label_encoders.pkl`).
* **`python/`**: Scripts para geração de dados sintéticos balanceados, treinamento do modelo (`modelo_ml.py`) e conexão com o banco de dados.
* **`sql/`**: Scripts para criação de tabelas, inserções (inserts de 300 dados simulados) e consultas de validação no banco de dados **Oracle SQL**.
* **`data/`**: Os datasets utilizados para treino (`dataset_agrorisk.csv`) e dados históricos de simulação.
* **`agrorisk_colab.ipynb`**: Notebook completo configurado para execução rápida no Google Colab, contendo todo o ciclo de vida do modelo (EDA, treinamento, avaliação e testes).

---

### 4. Pilha de Tecnologia (Tech Stack)
* **Linguagem**: Python (versão 3.9+).
* **Machine Learning**: `scikit-learn` (implementando o algoritmo **Random Forest** multiclasse), `pandas` e `numpy` para manipulação de dados.
* **Visualização de Dados**: `matplotlib` e `seaborn` para geração de gráficos estatísticos.
* **Interface do Usuário**: `Streamlit` (framework rápido para prototipagem de dashboards de dados).
* **Banco de Dados**: Oracle (foco em persistência corporativa de alertas e telemetria de sensores).
* **Integração Externa**: API *Open-Meteo* para captura automatizada de dados climáticos reais em tempo real.

---

### 5. Desempenho do Modelo
O modelo preditivo de **Random Forest** foi treinado com 300 registros bem distribuídos e obteve resultados excepcionais:
* **Acurácia de ~95%** no conjunto de testes.
* **Acurácia de ~89.6%** utilizando Validação Cruzada (*5-fold Cross Validation*), o que demonstra alta capacidade de generalização e baixa propensão ao *overfitting*.
* **Variáveis mais influentes** para a previsão: distância de corpos d'água (`distancia_agua`), umidade do solo (`umidade_solo`) e declividade do terreno (`declividade`).

---

### 6. Visão de Especialista: Próximos Passos e Escalonamento (GCP & Comunicação)

Pensando em elevar este projeto para um nível de **produção robusto e escalável em nuvem**, como especialista em Python, GCP e integrações digitais, eu sugiro as seguintes evoluções:

#### A. Arquitetura Serverless no Google Cloud Platform (GCP)
1. **Hospedagem do Dashboard (Streamlit)**: Podemos conteinerizar o aplicativo com Docker e implantá-lo no **Google Cloud Run**. Ele escalará automaticamente para zero quando não estiver em uso, gerando grande economia de custos.
2. **Pipeline de Machine Learning (MLOps)**: Mover o treinamento e o versionamento do modelo de Random Forest para o **Google Vertex AI**. O Vertex AI permite treinar, monitorar e implantar o modelo como uma API REST segura e rápida.
3. **Ingestão de Dados IoT**: Utilizar o **Google Cloud Pub/Sub** acoplado a **Cloud Functions** em Python para receber dados telemétricos em tempo real diretamente dos sensores físicos instalados nos tratores e colheitadeiras.
4. **Armazenamento de Grande Volume**: Migrar dados brutos de sensores e histórico preditivo para o **Google BigQuery**, o que facilitaria a criação de dashboards de Business Intelligence (como Looker Studio) para os gestores e seguradoras sem sobrecarregar o banco operacional.

#### B. Integração com Canais de Comunicação / Redes Sociais
* **Alertas Inteligentes em Tempo Real**: Em vez de exigir que o operador abra o dashboard a todo momento, podemos implementar uma integração via Python utilizando webhooks para enviar notificações automáticas diretamente no **WhatsApp**, **Telegram** ou **Slack** do gestor ou do próprio operador assim que um risco de nível ALTO for detectado em sua rota programada.

---
