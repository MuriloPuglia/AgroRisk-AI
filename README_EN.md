# AgroRisk AI — Agricultural Operation Stuck-Equipment Risk Prediction

<p align="center">
  <a href="https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="FIAP" width="280"></a>
</p>

<p align="center">
  <strong>An intelligent predictive system for mitigating operational risks in agriculture</strong><br>
  Transforming reactive management into proactive prevention through Machine Learning and IoT
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Sprint-4-blue" alt="Sprint 4" />
  <img src="https://img.shields.io/badge/Python-3.9+-green" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-0.109-teal" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Streamlit-1.29-red" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Oracle-SQL-orange" alt="Oracle" />
  <img src="https://img.shields.io/badge/ML-RandomForest-purple" alt="Machine Learning" />
</p>

------------------------------------------------------------------------

## 👥 Team & Members

- **Danilo Lopes Almeida** — RM573041 (Backend & Orchestration)
- **Ana Beatriz Grião Mariano** — RM570058 (Data Engineering)
- **Murilo Puglia Nunes** — RM568778 (Source Integration)
- **Rodnei Reis** — RM57287 (Information Security)
- **Miryam Marcele Defanti Araújo** — RM573988 (Interface &
  Documentation)

**Tutor:** Nicolly de Souza  
**Institution:** FIAP — Faculdade de Informática e Administração
Paulista  
**Challenge:** Sompo Seguros \| **Year:** 2026

------------------------------------------------------------------------

## 📋 Table of Contents

- [Executive Summary](#-executive-summary)
- [Problem & Solution](#-problem--solution)
- [Sprint Development](#-sprint-development)
- [Solution Architecture](#-solution-architecture)
- [Delivered Features](#-delivered-features)
- [Technology Stack](#-technology-stack)
- [Running the Project](#-running-the-project)
- [REST API Usage](#-rest-api-usage)
- [Security & RBAC](#-security--rbac)
- [Presentation Video](#-presentation-video)
- [Documentation Hub](#-documentation-hub)
- [License](#-license)

------------------------------------------------------------------------

## 🎯 Executive Summary

**AgroRisk AI** is an operational risk prediction solution for the
agricultural sector, developed in partnership with **SOMPO Seguros** as
part of the **FIAP Challenge 2026**. The system calculates a **risk
score from 0 to 100** for operations involving heavy agricultural
machinery, helping identify conditions that may lead to equipment
becoming stuck in the field.

The model evidence records approximately **95% accuracy** on the test
set and **89.6%** in 5-fold cross-validation (±4.0% standard deviation).
See [prints/evidencias.md](prints/evidencias.md) for context on these
results. Model training generates a confusion matrix, classification
report, and feature importance; the repository does not contain
reproducible evidence for additional metrics such as MCC or ROC AUC in
that evidence file.

## 🔄 Sprint Development

- **Sprint 1:** problem discovery, user personas, user stories, and
  initial architecture.
- **Sprint 2:** data and Oracle database structuring, along with
  development of the initial model.
- **Sprint 3:** weather and IoT integration, FastAPI API, Streamlit
  dashboard, and security controls.
- **Sprint 4:** documentation consolidation, validation, and
  organization of data and integration routines.

The data layer includes validation, aggregation, and audit routines in
`data/pipeline/`. See the [Data Engineering
Guide](docs/README_engenharia_dados.md) for commands and details.

The goal is to support a shift from reactive management to a preventive
approach, helping identify higher-risk conditions before an operation
begins.

### Model performance and validation

> **Important:** The values below should only be populated with metrics
> from the final model artifact delivered by the Data Engineering team.
> No values were invented for the Sprint 4 closeout.

| Metric                | Final result |
|-----------------------|-------------:|
| Accuracy              |   **95.00%** |
| Recall — HIGH class   |   **1.0000** |
| F1-score — HIGH class |   **0.9756** |
| MCC                   |   **0.9254** |
| ROC AUC macro OVR     |   **0.9840** |

The values above are the final results documented in
`docs/modelo_justificativa.md`, evaluated on a test set of 60 records.
The repository does not contain raw execution output that would allow
these figures to be independently reproduced.

The project also uses variables such as `distancia_agua`,
`umidade_solo`, and `declividade` among the factors analyzed by the
model.

------------------------------------------------------------------------

## 🚜 Problem & Solution

### The problem

Heavy agricultural equipment is susceptible to becoming stuck in
saturated soil, especially after heavy rainfall and in areas close to
bodies of water.

An equipment-stuck incident can lead to:

- recovery and rescue costs;
- lost operating time;
- reduced productivity;
- risk of equipment damage;
- operational risks for agricultural activities.

Historically, the decision to enter a field may depend heavily on visual
observation of field conditions. AgroRisk AI uses data to complement
that decision with a predictive risk assessment.

### The solution

AgroRisk AI processes physical and environmental variables to produce:

- **Risk score:** 0 to 100;
- **LOW:** 0–30;
- **MEDIUM:** 31–70;
- **HIGH:** 71–100;
- an operational recommendation associated with the risk level.

------------------------------------------------------------------------

## 🔄 Development Across the 4 Sprints

### Sprint 1 — Discovery and Architecture

- understanding the business problem;
- defining user personas;
- gathering user stories;
- defining the initial solution architecture.

### Sprint 2 — Data, Database, and Model

- structuring the Oracle database;
- organizing operational data;
- developing the Random Forest model MVP;
- implementing initial prediction and persistence workflows.

### Sprint 3 — Integration, API, and Security

- integrating data sources;
- integrating with Open-Meteo;
- implementing IoT sensor simulators;
- developing the FastAPI API;
- JWT authentication;
- Role-Based Access Control (RBAC);
- audit logging;
- Streamlit dashboard.

### Sprint 4 — Consolidation and Final Delivery

- dashboard refinement;
- equipment reports;
- regional trend dashboard;
- alerts and recommendations;
- data aggregation;
- integration validation;
- documentation consolidation;
- final architecture diagram;
- end-to-end workflow consolidation.

------------------------------------------------------------------------

## 🏗️ Consolidated Architecture

The solution is organized into layers, separating presentation, API and
security, AI services, integration, and data.

Detailed documentation is available in:

- [General Architecture](docs/arquitetura/arquitetura_geral.md)
- [Data Flow](docs/arquitetura/fluxo_dados.md)
- [Data Dictionary](docs/dicionario_dados.md)
- [Relational Model](docs/modelo_relacional.md)

The consolidated architecture includes:

``` text
┌─────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                       │
│                                                             │
│       Streamlit Dashboard       │      Swagger / Redoc      │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                    API & SECURITY LAYER                     │
│                                                             │
│ FastAPI │ JWT │ Bcrypt │ RBAC │ Pydantic │ Audit Logging    │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                     SERVICES & AI LAYER                     │
│                                                             │
│ Random Forest │ Prediction │ Reports │ Oracle Persistence  │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                     INTEGRATION LAYER                       │
│                                                             │
│ IoT Sensors │ Open-Meteo │ Validators │ Geolocation         │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                        DATA LAYER                           │
│                                                             │
│ Oracle Database │ CSV │ PKL Models │ Aggregated Data        │
└─────────────────────────────────────────────────────────────┘
```

------------------------------------------------------------------------

## 🔄 End-to-End Workflow

The consolidated solution workflow is:

``` text
IoT Sensors / Operational Data
              ↓
         Open-Meteo
              ↓
        Data Validation
              ↓
       Random Forest Model
              ↓
          Risk Score
              ↓
       Risk Classification
              ↓
      Persistence / History
              ↓
      Alerts and Recommendations
              ↓
         Dashboard / API
```

The system also supports offline operation using local history when
Oracle is not configured.

------------------------------------------------------------------------

## ✨ Delivered Features

### 1. Backend & Orchestration

- REST API endpoints for diagnostics, predictions, authentication,
  auditing, and reports.
- Layered architecture.
- Pydantic validation.
- Global exception handling.
- Oracle persistence with retry mechanisms and fallback to local
  history.
- Risk reports.
- Automated end-to-end workflow.
- Automated backend tests.

### 2. Data Engineering

- Structured relational schema:
  - `SENSORES_OPERACAO`
  - `ALERTAS`
  - `RISCO_OPERACIONAL`
- Data integrity and aggregation pipeline.
- Historical data.
- Analytical views for reports.
- Aggregated data in `data/agregados/`.

### 3. Data Source Integration

- **Open-Meteo** integration.
- IoT sensor simulator.
- Data collection scenarios.
- Physical consistency validators.
- Request caching.

### 4. Information Security

- JWT authentication.
- Passwords protected with Bcrypt.
- RBAC.
- Audit logs.
- Role-based access control.

### 5. Dashboard & Reports

The Streamlit dashboard requires login and builds its sidebar menu
according to the user's role (`dashboard/app.py` and
`dashboard/navegacao.py`): each user sees only the pages allowed by
their role, and without login no page other than the login screen is
available. The screens are located in `dashboard/views/`, and the visual
theme is configured in `.streamlit/config.toml` and `dashboard/ui.py`.

#### 📊 Equipment and Fleet Trends

File:

``` text
dashboard/views/equipamentos.py
```

The page displays:

- number of operations;
- critical alerts;
- average score;
- equipment comparison;
- risk-level distribution;
- equipment rankings;
- details of available scenarios.

#### 🗺️ Risk by Region and Field

File:

``` text
dashboard/views/regioes.py
```

The page is structured to use geographic data available through the
integration workflow and display:

- regional filters;
- city/field visualization;
- daily trends;
- higher-risk areas;
- preventive recommendations.

When the history used by the dashboard does not contain geographic
information for a given set of records, the interface indicates that the
information is unavailable instead of creating fictional locations.

#### 🚨 Preventive Alerts and Recommendations

File:

``` text
dashboard/views/alertas.py
```

The page displays higher-priority alerts, score, equipment, operation,
and recommendation.

Criteria used:

|  Score | Level  | Recommendation                      |
|-------:|--------|-------------------------------------|
|   0–30 | LOW    | Normal operation                    |
|  31–70 | MEDIUM | Proceed with caution + adjust route |
| 71–100 | HIGH   | Suspend operation                   |

The page also supports exporting the available data.

------------------------------------------------------------------------

## 🛠️ Technology Stack

| Category         | Technology                   |
|------------------|------------------------------|
| Language         | Python                       |
| Backend API      | FastAPI                      |
| Server           | Uvicorn                      |
| Interface        | Streamlit                    |
| Machine Learning | Scikit-Learn / Random Forest |
| Visualization    | Plotly                       |
| Data Processing  | Pandas / NumPy               |
| Database         | Oracle Database / oracledb   |
| Security         | PyJWT / Bcrypt               |
| Weather Data     | Open-Meteo API               |
| Testing          | Pytest                       |

------------------------------------------------------------------------

## 📦 Running the Project

### 1. Prerequisites

- Python 3.9 or later;
- Git installed;
- Oracle XE is optional for full persistence;
- environment configuration according to the project's installation
  files.

### 2. Clone the repository

``` bash
git clone https://github.com/MuriloPuglia/AgroRisk-AI.git
cd AgroRisk-AI
```

### 3. Create and activate a virtual environment

Windows PowerShell:

``` powershell
python -m venv venv
.\\venv\\Scripts\\Activate
```

Linux/macOS:

``` bash
python -m venv venv
source venv/bin/activate
```

> The virtual environment must be active in **every new terminal**.
> Without it, commands such as `uvicorn` and `streamlit` may not be
> recognized. The prompt displays `(venv)` when it is active.

### 4. Install dependencies

``` bash
pip install -r requirements.txt

# Configure a user to access the dashboard
python setup_projeto.py --usuario
```

### 5. Run the API

In one terminal (with the virtual environment active):

``` bash
uvicorn backend.main:app --reload --port 8000
```

Swagger:

``` text
http://localhost:8000/docs
```

### 6. Run the dashboard

In another terminal (also with the virtual environment active):

``` bash
streamlit run dashboard/app.py
```

Dashboard:

``` text
http://localhost:8501
```

### 7. Run the end-to-end workflow

``` bash
python scripts/executar_fluxo_completo.py
```

With 20 operations and real weather data:

``` bash
python scripts/executar_fluxo_completo.py --operacoes 20 --clima-real
```

### 8. Run the tests

``` bash
python -m pytest tests/ -v
```

------------------------------------------------------------------------

## 🧠 Technical Decisions

### Random Forest

The project uses Random Forest for operational risk classification. The
choice is documented based on the behavior of the problem variables, the
multi-class classification task, and the need to analyze the critical
**HIGH** class.

For the detailed rationale, see:

``` text
docs/modelo_justificativa.md
```

Model evaluation considers, in addition to accuracy:

- precision;
- recall;
- F1-score;
- recall for the HIGH class;
- ROC AUC;
- MCC;
- error analysis.

### FastAPI

FastAPI was used as the REST API layer, organizing prediction,
authentication, reporting, and integration routes for the other
services.

### Streamlit

Streamlit was used for the interface because it enables rapid
development of an interactive application integrated with the Python
ecosystem and analytical data.

### Oracle

Oracle was used as the relational persistence layer for operational
data, alerts, and risk records.

### JWT + Bcrypt + RBAC

Authentication uses JWT, passwords are protected with Bcrypt, and access
to resources is controlled through RBAC.

------------------------------------------------------------------------

## 📈 Final Model Metrics

**Final values as documented in `docs/modelo_justificativa.md`.**

The results were evaluated on a test set of 60 records. The repository
does not contain raw execution output that would allow independent
reproduction of these numbers.

| Metric            |     Result |
|-------------------|-----------:|
| Accuracy          | **95.00%** |
| Recall — HIGH     | **1.0000** |
| F1-score — HIGH   | **0.9756** |
| MCC               | **0.9254** |
| ROC AUC macro OVR | **0.9840** |

### Related artifacts

``` text
python/modelo_ml.py
docs/modelo_justificativa.md
models/
prints/roc_auc.png
```

The recall for the **HIGH** class should receive particular attention
because it represents the model's ability to identify operations
classified as critical.

------------------------------------------------------------------------

## 🚀 REST API Usage

Protected routes require a JWT token. First, authenticate using a user
configured for the API:

``` bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \\
  -H "Content-Type: application/json" \\
  -d '{"login": "<username>", "senha": "<password>"}'
```

Use the returned `access_token` in the prediction request:

``` bash
curl -X POST "http://localhost:8000/risco" \\
  -H "Content-Type: application/json" \\
  -H "Authorization: Bearer <access_token>" \\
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

### Reports

| Route                                             | Content                                         |
|---------------------------------------------------|-------------------------------------------------|
| `GET /api/v1/relatorios/risco-por-equipamento`    | Average risk and score by equipment             |
| `GET /api/v1/relatorios/risco-por-regiao`         | Risk by region                                  |
| `GET /api/v1/relatorios/tendencia-diaria?dias=30` | Daily trends for operations, scores, and alerts |

### Alerts and acknowledgment

- `GET /api/v1/alertas`: lists alerts persisted in Oracle and their
  acknowledgment status.
- `PATCH /api/v1/alertas/{id_alerta}/reconhecimento`: idempotent
  acknowledgment, restricted to the MANAGER role.

Listing with `ID_ALERTA` and persistent acknowledgment depend on the API
being connected to Oracle. If Oracle is unavailable, the dashboard
continues in offline mode for viewing, but **Manager Acknowledgment** is
unavailable. For existing Oracle databases, apply
`sql/07_migracao_reconhecimento_alertas.sql` before using the
acknowledgment feature.

More examples:

- [Endpoint Documentation](docs/api/endpoints.md)
- [Practical Examples](docs/api/exemplos_uso.md)
- [Postman Collection](docs/api/postman_collection.json)

------------------------------------------------------------------------

## 🔒 Security & RBAC

Access to the system modules is controlled through **Role-Based Access
Control (RBAC)**.

| Role        |       Predict Risk       |        Dashboards        |       Export Data        | Administration |          Audit           |
|-------------|:------------------------:|:------------------------:|:------------------------:|:--------------:|:------------------------:|
| **Admin**   |            ✅            |            ✅            |            ✅            |       ✅       |            ✅            |
| **Manager** |            ✅            |            ✅            |            ✅            |       ❌       |            ✅            |
| **Analyst** |            ✅            |            ✅            | According to permissions |       ❌       | According to permissions |
| **Visitor** | According to permissions | According to permissions |            ❌            |       ❌       |            ❌            |

The complete rules are available in the project's security
documentation.

------------------------------------------------------------------------

## 🖼️ Final Architecture Diagram

The consolidated final architecture diagram is available at:

``` text
docs/arquitetura/diagrama_final.png
```

Source file:

``` text
docs/arquitetura/diagrama_final.mmd
```

The diagram represents the five layers used in the solution:

1.  Presentation;
2.  API and Security;
3.  Services and AI;
4.  Integration;
5.  Data.

------------------------------------------------------------------------

## 🎥 Presentation Video

**Unlisted YouTube presentation:**

<https://youtu.be/Jl7T0kFcmB4>

## 📚 Documentation Hub

### Architecture & Engineering

- [General Architecture](docs/arquitetura/arquitetura_geral.md)
- [Data Flow](docs/arquitetura/fluxo_dados.md)
- [Data Dictionary](docs/dicionario_dados.md)
- [Relational Model](docs/modelo_relacional.md)
- [Final Diagram](docs/arquitetura/diagrama_final.png)

### REST API

- [Endpoints](docs/api/endpoints.md)
- [cURL/Python Examples](docs/api/exemplos_uso.md)
- [Postman Collection](docs/api/postman_collection.json)

### Model

- [Model Rationale](docs/modelo_justificativa.md)

### Manuals

- [Operator Manual](docs/manuais/manual_operador.md)
- [Manager Manual](docs/manuais/manual_gestor.md)
- [Administrator Manual](docs/manuais/manual_admin.md)
- [Quick Start Guide](docs/manuais/guia_rapido.md)

### Installation & Deployment

- [Requirements](docs/instalacao/requisitos.md)
- [Local Installation](docs/instalacao/instalacao_local.md)
- [Production Deployment](docs/instalacao/instalacao_producao.md)
- [Troubleshooting](docs/instalacao/troubleshooting.md)

### Use Cases & Evidence

- [Use Case 01](docs/casos_uso/caso_uso_01.md)
- [Use Case 02](docs/casos_uso/caso_uso_02.md)
- [Use Case 03](docs/casos_uso/caso_uso_03.md)
- [Validation Evidence](docs/evidencias_validacao.md)

------------------------------------------------------------------------

## 🙏 Acknowledgments

- 🏗️ **Architecture & Engineering:** [General
  Architecture](docs/arquitetura/arquitetura_geral.md) \| [Data
  Flow](docs/arquitetura/fluxo_dados.md) \| [Data
  Dictionary](docs/dicionario_dados.md) \| [Relational
  Model](docs/modelo_relacional.md) \| [Data
  Engineering](docs/README_engenharia_dados.md)
- 🔌 **REST API:** [Endpoints](docs/api/endpoints.md) \| [cURL/Python
  Examples](docs/api/exemplos_uso.md) \| [Postman
  Collection](docs/api/postman_collection.json)
- 📖 **Manuals:** [Operator Manual](docs/manuais/manual_operador.md) \|
  [Manager Manual](docs/manuais/manual_gestor.md) \| [Administrator
  Manual](docs/manuais/manual_admin.md) \| [Quick Start
  Guide](docs/manuais/guia_rapido.md)
- 📦 **Deployment:** [Requirements](docs/instalacao/requisitos.md) \|
  [Local Installation](docs/instalacao/instalacao_local.md) \|
  [Production Deployment (GCP)](docs/instalacao/instalacao_producao.md)
  \| [Troubleshooting](docs/instalacao/troubleshooting.md)
- 🎯 **Use Cases:** [Use Case 01](docs/casos_uso/caso_uso_01.md) \| [Use
  Case 02](docs/casos_uso/caso_uso_02.md) \| [Use Case
  03](docs/casos_uso/caso_uso_03.md)

------------------------------------------------------------------------

## 📄 License

This project is licensed under the **Creative Commons Attribution 4.0
International (CC BY 4.0)** license.
