# Arquitetura Geral da Solução — AgroRisk AI

Este documento detalha o desenho arquitetural do **AgroRisk AI** na **Sprint 3**, contemplando a integração entre os módulos do protótipo funcional (MVP) e a visão futura de escalabilidade corporativa utilizando recursos serverless na nuvem **Google Cloud Platform (GCP)** e canais de comunicação integrados.

---

## 1. Visão Geral da Arquitetura do MVP (Sprint 3)

O protótipo funcional foi desenvolvido visando acoplamento fraco (loose coupling) e alta coesão entre os componentes. O fluxo é orquestrado por um backend em Python que centraliza as regras de negócio e validações, liberando a interface do usuário (Streamlit) e as conexões de persistência (Oracle SQL) de dependências diretas mútuas.

```mermaid
graph TD
    %% Nós
    subgraph Cliente [Camada de Apresentação]
        A[Interface Streamlit]
    end

    subgraph Orquestrador [Camada de Serviços & Segurança]
        B[API FastAPI]
        C[Módulo de Segurança JWT/Bcrypt]
        D[Gerador / Simulador de Telemetria]
    end

    subgraph ModeloIA [Camada de Inteligência]
        E[Artefatos do Modelo .pkl]
    end

    subgraph Persistencia [Camada de Dados]
        F[(Banco de Dados Oracle XE)]
    end

    %% Relações
    D -->|Simula JSON| B
    A -->|1. Autenticação e Requisições| B
    B -->|2. Valida Token e Logs de Auditoria| C
    B -->|3. Carrega Features & Infere| E
    B -->|4. Persiste Operação e Alerta| F
    A -->|5. Consulta Histórico de Alertas| B

    %% Estilos
    style A fill:#27ae60,stroke:#2ecc71,stroke-width:2px,color:#fff
    style B fill:#2980b9,stroke:#3498db,stroke-width:2px,color:#fff
    style C fill:#9b59b6,stroke:#8e44ad,stroke-width:2px,color:#fff
    style D fill:#d35400,stroke:#e67e22,stroke-width:2px,color:#fff
    style E fill:#f1c40f,stroke:#f39c12,stroke-width:2px,color:#333
    style F fill:#e74c3c,stroke:#c0392b,stroke-width:2px,color:#fff
```

### Componentes do MVP:
* **Interface (Streamlit)**: Oferece um dashboard interativo para simular as condições do terreno em tempo real e visualizar métricas estatísticas consolidadas.
* **Backend (FastAPI)**: Centraliza as requisições HTTP, gerencia rotas de predição e histórico de dados, tratando possíveis exceções de rede e conexão.
* **Segurança**: Garante criptografia de senhas (Bcrypt), emissão de tokens JWT para chamadas de API e gravação de logs de auditoria detalhados.
* **Engine de Predição**: Executa a inferência utilizando um classificador **Random Forest** pré-treinado com dados consolidados de relevo, clima e maquinário.
* **Banco de Dados**: Oracle SQL Database para armazenamento persistente e rastreável de todas as telemetrias processadas e alertas gerados.

---

## 2. Visão de Escala: Arquitetura Serverless na Google Cloud Platform (GCP)

Para evoluir o AgroRisk AI para um ambiente de produção robusto capaz de lidar com milhares de equipamentos agrícolas transmitindo dados de telemetria simultaneamente, propõe-se a seguinte arquitetura nativa em nuvem na **GCP**:

```mermaid
graph TD
    %% Fontes
    A[Sensores IoT no Maquinário] -->|1. Telemetria via HTTP/MQTT| B[GCP Cloud Pub/Sub]
    
    %% Ingestão e Processamento
    subgraph GCP [Google Cloud Platform]
        B -->|2. Event-Driven Trigger| C[Google Cloud Functions]
        C -->|3. Chamada de Inferência| D[Vertex AI Prediction Endpoint]
        C -->|4. Gravação de Dados Brutos| E[(Google BigQuery)]
        
        F[Dashboard Streamlit] -->|Hospedado no| G[Google Cloud Run]
        G -->|5. Consulta Analítica| E
    end

    %% Alertas
    C -->|6. Risco ALTO Detectado| H[Python Notification Hook]
    H -->|Alerta Push de Emergência| I[WhatsApp Business / Telegram API]

    %% Estilos
    style B fill:#4285F4,stroke:#33b5e5,stroke-width:2px,color:#fff
    style C fill:#34A853,stroke:#2ecc71,stroke-width:2px,color:#fff
    style D fill:#EA4335,stroke:#e74c3c,stroke-width:2px,color:#fff
    style E fill:#FBBC05,stroke:#f1c40f,stroke-width:2px,color:#333
    style G fill:#4285F4,stroke:#1a73e8,stroke-width:2px,color:#fff
    style I fill:#25D366,stroke:#128C7E,stroke-width:2px,color:#fff
```

### Detalhes das Tecnologias Cloud Aplicadas:
1. **Google Cloud Pub/Sub**: Mensageria assíncrona escalável para absorver fluxos contínuos de telemetria de sensores de umidade de solo e geolocalização dos tratores sem sobrecarregar o sistema de backend.
2. **Google Cloud Functions (Serverless)**: Scripts leves em Python disparados por eventos do Pub/Sub. Realizam a validação rápida dos dados recebidos, orquestram a inferência e gravam os resultados.
3. **Vertex AI (MLOps)**: Hospedagem do modelo Random Forest como um endpoint REST escalável e monitorado de forma contínua para predições com baixíssima latência.
4. **Google BigQuery**: Data Warehouse serverless para armazenar petabytes de dados operacionais e históricos de risco. Facilita análises complexas para seguradoras (Sompo) e conexões com ferramentas de BI (Looker Studio).
5. **Google Cloud Run**: Hospedagem conteinerizada (via Docker) do Dashboard em Streamlit. Escala automaticamente conforme o uso (incluindo escala para zero se o app não estiver sendo acessado à noite), economizando custos operacionais.
6. **Integração com WhatsApp/Telegram**: Utilizando bibliotecas como `twilio` ou webhooks do Telegram para enviar alertas push imediatos diretamente ao celular do operador e do gestor agrícola ao detectar um risco crítico.
