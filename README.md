# AgroRisk AI — Previsão de Risco de Atolamento em Operações Agrícolas

<p align="center">
  <a href="https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="FIAP" width="280"></a>
</p>

<p align="center">
  <strong>Sistema inteligente e preditivo para mitigação de riscos operacionais no agronegócio</strong><br>
  Transformando a gestão reativa em prevenção proativa através de Machine Learning e IoT
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Sprint-4-blue" alt="Sprint 4" />
  <img src="https://img.shields.io/badge/Python-3.9+-green" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-0.109-teal" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Streamlit-1.29-red" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Oracle-SQL-orange" alt="Oracle" />
  <img src="https://img.shields.io/badge/ML-RandomForest-purple" alt="Machine Learning" />
</p>

---

## 👥 Grupo & Integrantes

- **Danilo Lopes Almeida** — RM573041 (Backend & Orquestração)
- **Ana Beatriz Grião Mariano** — RM570058 (Engenharia de Dados)
- **Murilo Puglia Nunes** — RM568778 (Integração de Fontes)
- **Rodnei Reis** — RM57287 (Segurança da Informação)
- **Miryam Marcele Defanti Araújo** — RM573988 (Interface & Documentação)

**Tutora:** Nicolly de Souza  
**Instituição:** FIAP - Faculdade de Informática e Administração Paulista  
**Challenge:** Sompo Seguros | **Ano:** 2026

---

## 📋 Índice

- [Visão Geral](#-visão-geral)
- [Problema e Solução](#-problema-e-solução)
- [Evolução nas Sprints](#-evolução-nas-sprints)
- [Arquitetura da Solução](#-arquitetura-da-solução)
- [Funcionalidades Entregues](#-funcionalidades-entregues)
- [Tecnologias Utilizadas](#-tecnologias-utilizadas)
- [Como Executar o Projeto](#-como-executar-o-projeto)
- [Uso da API REST](#-uso-da-api-rest)
- [Segurança e RBAC](#-segurança-e-rbac)
- [Vídeo de Apresentação](#-vídeo-de-apresentação)
- [Central de Documentação](#-central-de-documentação)
- [Licença](#-licença)

---

## 🎯 Resumo Executivo

O **AgroRisk AI** é uma solução de previsão de risco operacional voltada para o agronegócio, desenvolvida em parceria com a **SOMPO Seguros** no **Challenge FIAP 2026**. O sistema calcula um **score de risco de 0 a 100** para operações com maquinários agrícolas pesados, apoiando a identificação de condições que podem levar a atolamentos.

As evidências do modelo registram aproximadamente **95% de acurácia** no teste e **89,6%** na validação cruzada de 5 folds (desvio de ±4,0%). Consulte [prints/evidencias.md](prints/evidencias.md) para o contexto desses resultados. O treinamento gera matriz de confusão, relatório de classificação e importância das variáveis; não há no repositório evidência reproduzível para métricas adicionais como MCC ou ROC AUC.

## 🔄 Evolução nas Sprints

- **Sprint 1:** entendimento do problema, personas, histórias de usuário e arquitetura inicial.
- **Sprint 2:** estruturação dos dados e do banco Oracle, com desenvolvimento do modelo inicial.
- **Sprint 3:** integração meteorológica e IoT, API FastAPI, dashboard Streamlit e controles de segurança.
- **Sprint 4:** consolidação da documentação, validação e organização das rotinas de dados e integração.

Na camada de dados, o repositório inclui rotinas de validação, agregação e auditoria em `data/pipeline/`. Consulte o [guia de Engenharia de Dados](docs/README_engenharia_dados.md) para os comandos e detalhes.

O objetivo é apoiar uma mudança de gestão reativa para uma abordagem preventiva, permitindo identificar condições de maior risco antes da operação.

### Desempenho e validação

> **Importante:** os números abaixo devem ser preenchidos somente com as métricas do artefato final do modelo entregue pela Engenharia de Dados. Não foram inventados valores para o fechamento do Sprint 4.

| Métrica | Resultado final |
|---|---:|
| Accuracy | **95,00%** |
| Recall — classe ALTO | **1,0000** |
| F1-score — classe ALTO | **0,9756** |
| MCC | **0,9254** |
| ROC AUC macro OVR | **0,9840** |

Os valores acima são os resultados finais documentados em `docs/modelo_justificativa.md`, avaliados em um conjunto de teste de 60 registros. Não há saída bruta da execução salva no repositório para reproduzir esses números de forma independente.

O projeto também utiliza as variáveis `distancia_agua`, `umidade_solo` e `declividade` entre os fatores analisados pelo modelo.

---

## 🚜 Problema e Solução

### O problema

Equipamentos agrícolas pesados são suscetíveis a atolamentos em condições de solo saturado, especialmente após chuvas intensas e em áreas próximas a corpos d'água.

Um atolamento pode gerar:

- custos de resgate;
- perda da janela operacional;
- impacto na produtividade;
- risco de danos ao equipamento;
- risco operacional para a atividade agrícola.

Historicamente, a decisão de entrar na lavoura pode depender fortemente da observação das condições do campo. O AgroRisk AI utiliza dados para complementar essa decisão com uma avaliação preditiva de risco.

### A solução

O AgroRisk AI processa variáveis físicas e ambientais para produzir:

- **Score de risco:** 0 a 100;
- **BAIXO:** 0–30;
- **MÉDIO:** 31–70;
- **ALTO:** 71–100;
- recomendação operacional associada ao nível de risco.

---

## 🔄 Evolução nas 4 Sprints

### Sprint 1 — Entendimento e arquitetura

- entendimento do problema de negócio;
- definição das personas;
- levantamento das User Stories;
- definição inicial da arquitetura da solução.

### Sprint 2 — Dados, banco e modelo

- estruturação do banco Oracle;
- organização dos dados operacionais;
- desenvolvimento do MVP do modelo Random Forest;
- primeiros fluxos de previsão e persistência.

### Sprint 3 — Integração, API e segurança

- integração com fontes de dados;
- integração com Open-Meteo;
- simuladores de sensores IoT;
- desenvolvimento da API FastAPI;
- autenticação JWT;
- RBAC;
- auditoria;
- dashboard Streamlit.

### Sprint 4 — Consolidação e entrega final

- refinamento do dashboard;
- relatórios por equipamento;
- painel de tendências por região;
- alertas e recomendações;
- agregação dos dados;
- validação da integração;
- consolidação da documentação;
- diagrama de arquitetura final;
- consolidação do fluxo ponta a ponta.

--- 

## 🏗️ Arquitetura Consolidada

A solução é organizada em camadas, separando apresentação, API e segurança, serviços de IA, integração e dados.

A documentação detalhada está em:

- [Arquitetura Geral](docs/arquitetura/arquitetura_geral.md)
- [Fluxo de Dados](docs/arquitetura/fluxo_dados.md)
- [Dicionário de Dados](docs/dicionario_dados.md)
- [Modelo Relacional](docs/modelo_relacional.md)

A arquitetura consolidada considera:

```text
┌─────────────────────────────────────────────────────────────┐
│                    CAMADA DE APRESENTAÇÃO                  │
│                                                             │
│       Streamlit Dashboard       │      Swagger / Redoc      │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                 CAMADA DE API & SEGURANÇA                   │
│                                                             │
│ FastAPI │ JWT │ Bcrypt │ RBAC │ Pydantic │ Auditoria       │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                  CAMADA DE SERVIÇOS & IA                    │
│                                                             │
│ Random Forest │ Predição │ Relatórios │ Persistência Oracle │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                    CAMADA DE INTEGRAÇÃO                     │
│                                                             │
│ Sensores IoT │ Open-Meteo │ Validadores │ Geolocalização   │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                       CAMADA DE DADOS                       │
│                                                             │
│ Oracle Database │ CSV │ Modelos PKL │ Agregados             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 Fluxo Ponta a Ponta

O fluxo consolidado da solução é:

```text
Sensores IoT / Dados da operação
              ↓
        Open-Meteo
              ↓
     Validação dos dados
              ↓
      Modelo Random Forest
              ↓
       Score de risco
              ↓
     Classificação do risco
              ↓
       Persistência / histórico
              ↓
     Alertas e recomendações
              ↓
        Dashboard / API
```

O sistema também possui funcionamento offline utilizando histórico local quando o Oracle não está configurado.

---

## ✨ Funcionalidades Entregues

### 1. Backend & Orquestração

- API REST com rotas de diagnóstico, previsão, autenticação, auditoria e relatórios.
- Arquitetura em camadas.
- Validação Pydantic.
- Tratamento global de exceções.
- Persistência Oracle com mecanismos de retry e fallback para histórico local.
- Relatórios de risco.
- Fluxo ponta a ponta automatizado.
- Testes automatizados do backend.

### 2. Engenharia de Dados

- Schema relacional estruturado:
  - `SENSORES_OPERACAO`
  - `ALERTAS`
  - `RISCO_OPERACIONAL`
- Pipeline de integridade e agregação.
- Dados históricos.
- Views analíticas para relatórios.
- Agregados em `data/agregados/`.

### 3. Integração de Fontes

- Integração com **Open-Meteo**.
- Simulador de sensores IoT.
- Cenários de coleta.
- Validadores de consistência física.
- Cache de requisições.

### 4. Segurança da Informação

- Autenticação JWT.
- Senhas protegidas com Bcrypt.
- RBAC.
- Logs de auditoria.
- Controle de acesso por perfil.

### 5. Dashboard e Relatórios

O dashboard Streamlit exige login e monta o menu lateral conforme o perfil (`dashboard/app.py` e `dashboard/navegacao.py`): cada usuário vê só as páginas que o seu papel permite, e sem login não há nenhuma página além da tela de entrada. As telas ficam em `dashboard/views/`, e o tema visual em `.streamlit/config.toml` e `dashboard/ui.py`.

#### 📊 Tendências por Equipamento e Frota

Arquivo:

```text
dashboard/views/equipamentos.py
```

A página apresenta:

- quantidade de operações;
- alertas críticos;
- score médio;
- comparação entre equipamentos;
- distribuição dos níveis de risco;
- ranking de equipamentos;
- detalhamento dos cenários disponíveis.

#### 🗺️ Risco por Região e Gleba

Arquivo:

```text
dashboard/views/regioes.py
```

A página foi estruturada para trabalhar com dados geográficos disponíveis no fluxo de integração e apresentar:

- filtros regionais;
- visualização por cidade/gleba;
- tendência diária;
- áreas de maior risco;
- recomendações preventivas.

Quando o histórico utilizado pelo dashboard não possui informação geográfica para determinado conjunto de registros, a interface sinaliza a ausência em vez de criar localização fictícia.

#### 🚨 Alertas Preventivos e Recomendações

Arquivo:

```text
dashboard/views/alertas.py
```

A página apresenta alertas de maior criticidade, score, equipamento, operação e recomendação.

Critérios utilizados:

| Score | Nível | Recomendação |
|---:|---|---|
| 0–30 | BAIXO | Operação normal |
| 31–70 | MÉDIO | Proceder com cautela + ajuste de rota |
| 71–100 | ALTO | Suspender operação |

A página também possui recursos de exportação dos dados disponíveis.

---

## 🛠️ Tecnologias Utilizadas

| Categoria | Tecnologia |
|---|---|
| Linguagem | Python |
| Backend API | FastAPI |
| Servidor | Uvicorn |
| Interface | Streamlit |
| Machine Learning | Scikit-Learn / Random Forest |
| Visualização | Plotly |
| Dados | Pandas / NumPy |
| Banco de Dados | Oracle Database / oracledb |
| Segurança | PyJWT / Bcrypt |
| Meteorologia | Open-Meteo API |
| Testes | Pytest |

---

## 📦 Como Executar o Projeto

### 1. Pré-requisitos

- Python 3.9 ou superior;
- Git instalado;
- Oracle XE opcional para persistência completa;
- configuração de ambiente conforme os arquivos de instalação do projeto.

### 2. Clonar o repositório

```bash
git clone https://github.com/MuriloPuglia/AgroRisk-AI.git
cd AgroRisk-AI
```

### 3. Criar e ativar o ambiente virtual

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate
```

Linux/macOS:

```bash
python -m venv venv
source venv/bin/activate
```

> O ambiente virtual precisa estar ativo em **cada terminal novo**. Sem ele, comandos como `uvicorn` e `streamlit` não são reconhecidos. O prompt mostra `(venv)` quando está ativo.

### 4. Instalar dependências

```bash
pip install -r requirements.txt

# Configure um usuário para acessar o dashboard
python setup_projeto.py --usuario
```

### 5. Executar a API

Em um terminal (com o ambiente virtual ativo):

```bash
uvicorn backend.main:app --reload --port 8000
```

Swagger:

```text
http://localhost:8000/docs
```

### 6. Executar o dashboard

Em outro terminal (também com o ambiente virtual ativo):

```bash
streamlit run dashboard/app.py
```

Dashboard:

```text
http://localhost:8501
```

### 7. Executar o fluxo ponta a ponta

```bash
python scripts/executar_fluxo_completo.py
```

Com 20 operações e clima real:

```bash
python scripts/executar_fluxo_completo.py --operacoes 20 --clima-real
```

### 8. Executar os testes

```bash
python -m pytest tests/ -v
```

---

## 🧠 Decisões Técnicas

### Random Forest

O projeto utiliza Random Forest para a classificação do risco operacional. A escolha é documentada considerando o comportamento das variáveis do problema, a classificação multiclasse e a necessidade de analisar a classe crítica **ALTO**.

A justificativa detalhada deve ser consultada em:

```text
docs/modelo_justificativa.md
```

A avaliação do modelo considera, além da acurácia:

- precision;
- recall;
- F1-score;
- recall da classe ALTO;
- ROC AUC;
- MCC;
- análise de erros.

### FastAPI

O FastAPI foi utilizado como camada de API REST, permitindo organizar rotas de previsão, autenticação, relatórios e integração com os demais serviços.

### Streamlit

O Streamlit foi utilizado para a interface por permitir construir rapidamente uma aplicação interativa integrada ao ecossistema Python e aos dados analíticos do projeto.

### Oracle

O Oracle foi utilizado como camada de persistência relacional para os dados operacionais, alertas e registros de risco.

### JWT + Bcrypt + RBAC

A autenticação utiliza JWT, as senhas são protegidas com Bcrypt e o acesso aos recursos é controlado por RBAC.

---

## 📈 Métricas Finais do Modelo

**Valores finais conforme documentados em `docs/modelo_justificativa.md`.**

Os resultados foram avaliados em um conjunto de teste de 60 registros. Não há saída bruta de execução salva no repositório para reprodução independente desses números.

| Métrica | Resultado |
|---|---:|
| Accuracy | **95,00%** |
| Recall — ALTO | **1,0000** |
| F1-score — ALTO | **0,9756** |
| MCC | **0,9254** |
| ROC AUC macro OVR | **0,9840** |

### Artefatos relacionados

```text
python/modelo_ml.py
docs/modelo_justificativa.md
models/
prints/roc_auc.png
```

O recall da classe **ALTO** deve receber destaque porque representa a capacidade do modelo de identificar operações classificadas como críticas.

---

## 🚀 Uso da API REST

As rotas protegidas exigem um token JWT. Primeiro, autentique-se usando um usuário configurado para a API:

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"login": "<usuario>", "senha": "<senha>"}'
```

Use o `access_token` retornado na requisição de previsão:

```bash
curl -X POST "http://localhost:8000/risco" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{
    "equipamento": "Colheitadeira",
    "peso_equipamento": 12000,
    "tipo_pneu": "padrao",
    "chuva_72h": 85.5,
    "temperatura": 28.0,
    "tipo_solo": "argiloso",
    "umidade_solo": 78.5,
    "declividade": 8.5,
    "distancia_agua": 150.0,
    "hora_operacao": 14,
    "historico_atolamentos": 3,
    "fonte_dados": "IOT",
    "regiao": "Sorriso/MT"
  }'
```

### Relatórios

| Rota | Conteúdo |
|---|---|
| `GET /api/v1/relatorios/risco-por-equipamento` | Risco e score médio por equipamento |
| `GET /api/v1/relatorios/risco-por-regiao` | Risco por região |
| `GET /api/v1/relatorios/tendencia-diaria?dias=30` | Tendência diária de operações, score e alertas |

### Alertas e reconhecimento

- `GET /api/v1/alertas`: lista alertas persistidos no Oracle e seu estado de reconhecimento.
- `PATCH /api/v1/alertas/{id_alerta}/reconhecimento`: reconhecimento idempotente exclusivo para GESTOR.

A listagem com `ID_ALERTA` e o reconhecimento persistente dependem da API conectada ao Oracle. Se o Oracle estiver indisponivel, o dashboard continua em modo offline para consulta, mas **Visto pelo gestor** fica indisponivel. Em bancos Oracle existentes, aplique `sql/07_migracao_reconhecimento_alertas.sql` antes de usar o reconhecimento.

Mais exemplos:

- [Documentação de Endpoints](docs/api/endpoints.md)
- [Exemplos Práticos](docs/api/exemplos_uso.md)
- [Coleção Postman](docs/api/postman_collection.json)

---

## 🔒 Segurança e RBAC

O acesso aos módulos do sistema é controlado por **Role-Based Access Control (RBAC)**.

| Perfil | Prever Risco | Dashboards | Exportar Dados | Administração | Auditoria |
|---|:---:|:---:|:---:|:---:|:---:|
| **Admin** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Gestor** | ✅ | ✅ | ✅ | ❌ | ✅ |
| **Analista** | ✅ | ✅ | conforme permissão | ❌ | conforme permissão |
| **Visitante** | conforme permissão | conforme permissão | ❌ | ❌ | ❌ |

As regras completas podem ser consultadas na documentação de segurança do projeto.

---

## 🖼️ Diagrama Final

O diagrama consolidado da arquitetura final está disponível em:

```text
docs/arquitetura/diagrama_final.png
```

Arquivo-fonte:

```text
docs/arquitetura/diagrama_final.mmd
```

O diagrama representa as cinco camadas efetivamente utilizadas:

1. Apresentação;
2. API e Segurança;
3. Serviços e IA;
4. Integração;
5. Dados.

---

## 🎥 Vídeo de Apresentação

**Link do vídeo não listado no YouTube:**

```text
https://youtu.be/Jl7T0kFcmB4
```

## 📚 Central de Documentação

### Arquitetura & Engenharia

- [Arquitetura Geral](docs/arquitetura/arquitetura_geral.md)
- [Fluxo de Dados](docs/arquitetura/fluxo_dados.md)
- [Dicionário de Dados](docs/dicionario_dados.md)
- [Modelo Relacional](docs/modelo_relacional.md)
- [Diagrama Final](docs/arquitetura/diagrama_final.png)

### API REST

- [Endpoints](docs/api/endpoints.md)
- [Exemplos cURL/Python](docs/api/exemplos_uso.md)
- [Coleção Postman](docs/api/postman_collection.json)

### Modelo

- [Justificativa do Modelo](docs/modelo_justificativa.md)

### Manuais

- [Manual do Operador](docs/manuais/manual_operador.md)
- [Manual do Gestor](docs/manuais/manual_gestor.md)
- [Manual do Administrador](docs/manuais/manual_admin.md)
- [Guia Rápido](docs/manuais/guia_rapido.md)

### Instalação e Deploy

- [Requisitos](docs/instalacao/requisitos.md)
- [Instalação Local](docs/instalacao/instalacao_local.md)
- [Deploy em Produção](docs/instalacao/instalacao_producao.md)
- [Troubleshooting](docs/instalacao/troubleshooting.md)

### Casos de Uso e Evidências

- [Caso de Uso 01](docs/casos_uso/caso_uso_01.md)
- [Caso de Uso 02](docs/casos_uso/caso_uso_02.md)
- [Caso de Uso 03](docs/casos_uso/caso_uso_03.md)
- [Evidências de Validação](docs/evidencias_validacao.md)

---

## 🙏 Agradecimentos

* 🏗️ **Arquitetura & Engenharia**: [Arquitetura Geral](docs/arquitetura/arquitetura_geral.md) | [Fluxo de Dados](docs/arquitetura/fluxo_dados.md) | [Dicionário de Dados](docs/dicionario_dados.md) | [Modelo Relacional](docs/modelo_relacional.md) | [Engenharia de Dados](docs/README_engenharia_dados.md)
* 🔌 **API REST**: [Endpoints](docs/api/endpoints.md) | [Exemplos cURL/Python](docs/api/exemplos_uso.md) | [Coleção Postman](docs/api/postman_collection.json)
* 📖 **Manuais**: [Manual do Operador](docs/manuais/manual_operador.md) | [Manual do Gestor](docs/manuais/manual_gestor.md) | [Manual do Administrador](docs/manuais/manual_admin.md) | [Guia Rápido](docs/manuais/guia_rapido.md)
* 📦 **Deploy**: [Requisitos](docs/instalacao/requisitos.md) | [Instalação Local](docs/instalacao/instalacao_local.md) | [Deploy Produção (GCP)](docs/instalacao/instalacao_producao.md) | [Troubleshooting](docs/instalacao/troubleshooting.md)
* 🎯 **Casos de Uso**: [Caso de Uso 01](docs/casos_uso/caso_uso_01.md) | [Caso de Uso 02](docs/casos_uso/caso_uso_02.md) | [Caso de Uso 03](docs/casos_uso/caso_uso_03.md)

---

## 📄 Licença

Este projeto está licenciado sob a licença **Creative Commons Attribution 4.0 International (CC BY 4.0)**.
