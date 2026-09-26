# AgroRisk AI — Previsão de Risco de Atolamento em Operações Agrícolas

<p align="center">
  <a href="https://www.fiap.com.br/"><img src="assets/logo-fiap.png" alt="FIAP" width="280"></a>
</p>

<p align="center">
  <strong>Sistema inteligente e preditivo para mitigação de riscos operacionais no agronegócio</strong><br>
  Transformando a gestão reativa em prevenção proativa através de Machine Learning e IoT
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Sprint-3-blue" alt="Sprint 3" />
  <img src="https://img.shields.io/badge/Python-3.9+-green" alt="Python" />
  <img src="https://img.shields.io/badge/FastAPI-0.109-teal" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Streamlit-1.29-red" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Oracle-SQL-orange" alt="Oracle" />
  <img src="https://img.shields.io/badge/ML-RandomForest-purple" alt="Machine Learning" />
</p>

---

## 👥 Grupo & Integrantes

* **Danilo Lopes Almeida** — RM573041 (Backend & Orquestração)
* **Ana Beatriz Grião Mariano** — RM570058 (Engenharia de Dados)
* **Murilo Puglia Nunes** — RM568778 (Integração de Fontes)
* **Rodnei Reis** — RM57287 (Segurança da Informação)
* **Miryam Marcele Defanti Araújo** — RM573988 (Interface & Documentação)

**Tutora:** Nicolly de Souza  
**Instituição:** FIAP - Faculdade de Informática e Administração Paulista  
**Challenge:** Sompo Seguros | Ano: 2026

---

## 📋 Índice

- [Visão Geral](#-visão-geral)
- [Problema e Solução](#-problema-e-solução)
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

## 🎯 Visão Geral

O **AgroRisk AI** é uma solução completa de previsão de risco operacional voltada para o agronegócio, desenvolvida em parceria com a **SOMPO Seguros** no âmbito do **Challenge FIAP (Sprint 3)**. O sistema calcula em tempo real um **score de risco contínuo de 0 a 100** para operações com maquinários agrícolas pesados (colheitadeiras, tratores e pulverizadores), prevenindo atolamentos e danos mecânicos graves.

### 📊 Desempenho e Validação:
- **~95.0% de acurácia** no conjunto de teste independente.
- **~89.6% na validação cruzada (5-fold CV)** com baixo desvio (`±4.0%`), comprovando alta capacidade de generalização sem overfitting.
- **Top 3 Variáveis Decisivas**: Distância de corpos d'água (`distancia_agua`), Umidade do solo (`umidade_solo`) e Declividade (`declividade`).
- **Base Persistida**: 300+ operações e alertas históricos integrados no banco **Oracle Database XE**.

### 🎯 Personas Atendidas:
| Persona | Benefício Prático |
| :--- | :--- |
| **Operador de Campo** | Recebe alerta visual claro e recomendação imediata antes de colocar a máquina no talhão. |
| **Gestor Agrícola** | Visualiza painel consolidado de glebas e frotas, priorizando talhões de menor risco. |
| **Seguradora (Sompo)** | Obtém base histórica estruturada para calibração de sinistralidade, precificação atuarial e auditoria de sinistros. |

---

## 🚜 Problema e Solução

### O Problema
Equipamentos agrícolas pesados (10 a 15 toneladas) são altamente suscetíveis a atolamentos em solos saturados próximos a represas e rios após chuvas intensas. Um atolamento acarreta:
* Custos de resgate que ultrapassam dezenas de milhares de reais;
* Perda da janela operacional de colheita e depreciação da safra;
* Risco de tombamento e perda total do equipamento.

Historicamente, o operador decide entrar na lavoura com base apenas em **observação visual**, falhando em casos limítrofes (solo aparentemente seco na crosta, mas instável em profundidade).

### A Solução
O AgroRisk AI processa 11 variáveis físicas e ambientais coletadas via **sensores IoT**, **API meteorológica Open-Meteo** e parâmetros do maquinário para gerar:
* **Score Contínuo (0 a 100)**;
* **Nível de Risco**: 🟢 BAIXO (0–30), 🟡 MÉDIO (31–70), 🔴 ALTO (71–100);
* **Recomendação Objetiva**: Prosseguir com operação / Redobrar atenção e ajustar rota / **Operação Suspensa**.

---

## 🏗️ Arquitetura da Solução

O sistema foi estruturado seguindo os princípios de microsserviços desacoplados e alta coesão:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        CAMADA DE APRESENTAÇÃO                          │
│  ┌─────────────────────────┐  ┌─────────────────────────────────────┐  │
│  │   Dashboard Streamlit   │  │   API Swagger UI / Redoc (FastAPI)  │  │
│  │   (Operador & Gestor)   │  │   (http://localhost:8000/docs)      │  │
│  └─────────────────────────┘  └─────────────────────────────────────┘  │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│                        CAMADA DE API & SEGURANÇA                       │
│  ┌──────────────────────────────────────────────────────────────────┐  │
│  │  FastAPI Backend (Python)                                        │  │
│  │  - Autenticação JWT & Senhas Bcrypt                              │  │
│  │  - Controle de Acesso RBAC (5 Perfis)                            │  │
│  │  - Validação Estrutural e Física (Pydantic)                      │  │
│  │  - Logs Estruturados de Auditoria de Acesso                      │  │
│  └──────────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│                       CAMADA DE SERVIÇOS & IA                          │
│  ┌────────────────────────┐  ┌──────────────────────────────────────┐  │
│  │   Serviço de Predição  │  │    Serviço de Persistência           │  │
│  │   (Random Forest .pkl) │  │    (Oracle Database / oracledb)      │  │
│  └────────────────────────┘  └──────────────────────────────────────┘  │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│                         CAMADA DE INTEGRAÇÃO                           │
│  ┌────────────────────────┐  ┌──────────────────────────────────────┐  │
│  │   Sensores IoT Campo   │  │   Open-Meteo Weather API             │  │
│  │   (Simulador Telemetria│  │   (Clima Real Georreferenciado)      │  │
│  └────────────────────────┘  └──────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────────┘
```

📄 Para mais detalhes, consulte a [Arquitetura Geral](docs/arquitetura/arquitetura_geral.md) e a [Visão de Escala na Nuvem (GCP Serverless)](docs/arquitetura/arquitetura_geral.md#2-visão-de-escala-arquitetura-serverless-na-google-cloud-platform-gcp).

---

## ✨ Funcionalidades Entregues

### 🔹 1. Backend & Orquestração (FastAPI)
- ✅ API REST com rotas de diagnóstico (`/health`), predição (`/risco`), autenticação, auditoria e relatórios.
- ✅ Arquitetura em camadas: rotas HTTP finas, caso de uso `PreverRisco` e serviços de predição, persistência e relatórios ([detalhes](docs/arquitetura/arquitetura_geral.md)).
- ✅ Validação Pydantic com limites físicos por variável; entradas inválidas retornam 422 indicando o campo e o motivo.
- ✅ Tratamento global de exceções: nenhuma falha chega crua ao cliente (422/400/503/500 em JSON estruturado).
- ✅ Oracle com retry e backoff, timeout e fallback para histórico local: o sistema continua prevendo e gerando relatórios sem banco.
- ✅ Relatórios de risco por equipamento, por região e tendência diária, a partir das views analíticas.
- ✅ Script de fluxo ponta a ponta e 25 testes unitários do backend.

### 🔹 2. Engenharia de Dados (Oracle SQL)
- ✅ Schema relacional estruturado (`SENSORES_OPERACAO`, `ALERTAS` e `RISCO_OPERACIONAL`).
- ✅ Pipeline de integridade histórica e scripts para popular 300+ registros.
- ✅ Consultas analíticas e views para auditoria de sinistros.

### 🔹 3. Integração de Fontes
- ✅ Integração real com a API meteorológica **Open-Meteo** para busca georreferenciada de chuva e temperatura.
- ✅ Simulador de sensores IoT com cenários realistas (*Seguro*, *Moderado*, *Crítico*, *Aleatório*).
- ✅ Validadores de consistência física e cache de requisições.

### 🔹 4. Segurança da Informação
- ✅ Autenticação por Token JWT e criptografia de senhas com **Bcrypt**.
- ✅ Controle de Acesso Baseado em Funções (**RBAC**) para 5 perfis de usuário.
- ✅ Registro estruturado de logs de auditoria para rastreabilidade de acessos e tentativas de invasão.

### 🔹 5. Interface & Documentação
- ✅ Dashboard Streamlit multi-página com previsão em tempo real, painel de sensores IoT e gráficos exploratórios.
- ✅ Painel de Administração de Usuários e Auditoria (`dashboard/pages/admin.py`).
- ✅ Componentes visuais reutilizáveis em `dashboard/components/`.
- ✅ Documentação completa de API, manuais por persona, guias de deploy e casos de uso em `docs/`.

---

## 🛠️ Tecnologias Utilizadas

| Categoria | Tecnologia | Versão | Descrição |
| :--- | :--- | :--- | :--- |
| **Linguagem** | Python | 3.9+ | Linguagem principal do ecossistema |
| **Backend API** | FastAPI | 0.109.0 | Framework web assíncrono de alta performance |
| **Servidor ASGI**| Uvicorn | 0.27.0 | Servidor de execução para a API |
| **Interface** | Streamlit | 1.29.0 | Dashboard interativo para operadores e gestores |
| **Machine Learning** | Scikit-Learn | 1.3.2 | Algoritmo Random Forest e pré-processadores |
| **Manipulação**| Pandas / NumPy | 2.1.4 / 1.26.2 | Estruturação e análise de dados tabulares |
| **Visualização**| Matplotlib / Seaborn | 3.8.2 / 0.13.0 | Geração de gráficos estatísticos |
| **Banco de Dados**| Oracle Database | 19c+ | Persistência relacional corporativa (`oracledb`) |
| **Segurança** | PyJWT / Bcrypt | 2.8.0 / 4.1.2 | Criptografia e controle de tokens de acesso |
| **Meteorologia**| Open-Meteo API | REST | Ingestão de dados climáticos em tempo real |

---

## 📦 Como Executar o Projeto

### 1. Pré-requisitos
* Python 3.9 ou superior instalado.
* Git instalado.

### 2. Clonar e Instalar Dependências
```bash
# Clone o repositório
git clone https://github.com/MuriloPuglia/AgroRisk-AI.git
cd AgroRisk-AI

# Crie e ative o ambiente virtual
python -m venv venv
.\venv\Scripts\Activate       # No Windows (PowerShell)
source venv/bin/activate      # No Linux/macOS

# Instale os pacotes
pip install -r requirements.txt
```

### 3. Configurar Usuário Inicial do Dashboard
```bash
python setup_projeto.py --usuario
```

### 4. Executar os Serviços (Em 2 Terminais Separados)

**Terminal 1 — API Backend (FastAPI):**
```bash
uvicorn backend.main:app --reload --port 8000
```
> Acesse a documentação Swagger em: **http://localhost:8000/docs**

**Terminal 2 — Interface do Usuário (Streamlit):**
```bash
streamlit run dashboard/app.py
```
> Acesse o dashboard interativo em: **http://localhost:8501**

### 5. Validar o Fluxo Ponta a Ponta e os Testes

O script abaixo executa o fluxo completo sem intervenção: coleta operações pela camada de integração, chama `POST /risco`, confere que elas aparecem nos relatórios e que cada previsão foi registrada na auditoria. Não precisa da API rodando nem do Oracle: sem `.env`, o sistema opera em modo offline com histórico local.

```bash
python scripts/executar_fluxo_completo.py
python scripts/executar_fluxo_completo.py --operacoes 20 --clima-real
```

Para rodar a suíte de testes:

```bash
python -m pytest tests/ -v
```

---

## 🚀 Uso da API REST

As rotas de previsão e de relatórios exigem um token JWT. Primeiro, faça login com um dos usuários padrão (por exemplo, o gestor):

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"login": "gestor", "senha": "Gestor123#"}'
```

Use o `access_token` retornado para pedir a previsão de risco:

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

**Resposta JSON (200 OK):**
```json
{
  "success": true,
  "timestamp": "2026-09-26T14:45:06.526332",
  "operacao_id": "SIM-1790444706525",
  "previsao": {
    "score": 72.03,
    "nivel_risco": "MEDIO",
    "probabilidade_baixo": 0.0,
    "probabilidade_medio": 55.95,
    "probabilidade_alto": 44.05,
    "recomendacao": "Operação requer atenção. Avaliar as condições antes de iniciar.",
    "fatores_principais": [
      "Umidade elevada",
      "Chuva acumulada",
      "Proximidade de corpo d'água",
      "Histórico de atolamentos"
    ]
  },
  "metadata": {
    "fonte_dados": "IOT",
    "equipamento": "Colheitadeira",
    "persistido_no_oracle": false
  }
}
```

O prefixo `SIM-` e `persistido_no_oracle: false` indicam que a operação foi registrada no histórico local, porque o Oracle não estava configurado. Com o banco disponível, o ID é o da tabela `SENSORES_OPERACAO`.

### Relatórios de risco

Perfis com acesso ao dashboard (admin, gestor, analista e visitante) podem consultar:

| Rota | Conteúdo |
| :--- | :--- |
| `GET /api/v1/relatorios/risco-por-equipamento` | % de risco ALTO/MEDIO/BAIXO e score médio por equipamento |
| `GET /api/v1/relatorios/risco-por-regiao` | O mesmo, por região (Cidade/UF) |
| `GET /api/v1/relatorios/tendencia-diaria?dias=30` | Operações, score médio e alertas de risco ALTO por dia |

```json
{
  "fonte": "historico_local",
  "gerado_em": "2026-09-26T14:45:06.543774",
  "total_registros": 1,
  "dados": [
    {
      "regiao": "Sorriso/MT",
      "total_operacoes": 1,
      "pct_alto": 0.0,
      "pct_medio": 100.0,
      "pct_baixo": 0.0,
      "score_medio": 72.03
    }
  ]
}
```

O campo `fonte` indica se os dados vieram das views do Oracle (`oracle`) ou do histórico local (`historico_local`). Os campos de `dados` são os mesmos nos dois casos.

📄 Para mais exemplos, consulte a [Documentação de Endpoints](docs/api/endpoints.md) e os [Exemplos Práticos](docs/api/exemplos_uso.md).

---

## 🔒 Segurança e RBAC

O acesso aos módulos do sistema é controlado por **Role-Based Access Control (RBAC)**:

| Perfil | Prever Risco | Acessar Dashboards | Exportar Dados | Painel Administrativo | Logs de Auditoria |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Admin** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Gestor** | ✅ | ✅ | ✅ | ❌ | ❌ |
| **Operador**| ✅ | ❌ | ❌ | ❌ | ❌ |
| **Analista**| ❌ | ✅ | ✅ | ❌ | ✅ |
| **Visitante**| ❌ | ✅ (Leitura) | ❌ | ❌ | ❌ |

---

## 📹 Vídeo de Apresentação

* 🎥 **Vídeo da Sprint 3**: [Link do Vídeo no YouTube (Não Listado)](https://youtu.be/8mpuECgTI00)
* 🎬 **Guia de Demonstração Prática**: [docs/apresentacao/demonstracao.md](docs/apresentacao/demonstracao.md)

---

## 📚 Central de Documentação

Acesse todos os manuais e especificações técnicas detalhadas:

* 🏗️ **Arquitetura & Engenharia**: [Arquitetura Geral](docs/arquitetura/arquitetura_geral.md) | [Fluxo de Dados](docs/arquitetura/fluxo_dados.md) | [Dicionário de Dados](docs/dicionario_dados.md) | [Modelo Relacional](docs/modelo_relacional.md)
* 🔌 **API REST**: [Endpoints](docs/api/endpoints.md) | [Exemplos cURL/Python](docs/api/exemplos_uso.md) | [Coleção Postman](docs/api/postman_collection.json)
* 📖 **Manuais**: [Manual do Operador](docs/manuais/manual_operador.md) | [Manual do Gestor](docs/manuais/manual_gestor.md) | [Manual do Administrador](docs/manuais/manual_admin.md) | [Guia Rápido](docs/manuais/guia_rapido.md)
* 📦 **Deploy**: [Requisitos](docs/instalacao/requisitos.md) | [Instalação Local](docs/instalacao/instalacao_local.md) | [Deploy Produção (GCP)](docs/instalacao/instalacao_producao.md) | [Troubleshooting](docs/instalacao/troubleshooting.md)
* 🎯 **Casos de Uso**: [Caso de Uso 01](docs/casos_uso/caso_uso_01.md) | [Caso de Uso 02](docs/casos_uso/caso_uso_02.md) | [Caso de Uso 03](docs/casos_uso/caso_uso_03.md)

---

## 📄 Licença

Este projeto está licenciado sob a licença **Creative Commons Attribution 4.0 International (CC BY 4.0)**.
