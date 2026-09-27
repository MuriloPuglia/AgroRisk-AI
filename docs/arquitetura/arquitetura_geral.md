# Arquitetura Geral da Solução — AgroRisk AI

Este documento descreve a arquitetura final do MVP do **AgroRisk AI** (Sprint 4): as camadas do sistema, o fluxo de ponta a ponta, a responsabilidade de cada módulo e como o sistema se comporta diante de falhas. A seção 2 mantém a visão de escala em nuvem proposta na Sprint 3.

---

## 1. Arquitetura do MVP (Sprint 4)

O backend FastAPI é o núcleo do sistema: toda previsão passa por ele para ser validada, pontuada pelo modelo, persistida e auditada. As fontes de dados chegam pela camada de integração, e os relatórios são servidos a partir das views analíticas do Oracle, com o mesmo resultado quando o banco está offline.

```mermaid
graph LR
    subgraph Entrada [Entrada de dados]
        IOT[Simulador IoT<br/>telemetria]
        CLIMA[Open-Meteo<br/>clima real]
        CAD[Cadastro da operação]
    end

    subgraph Integracao [integracao/]
        COL[ColetorFontes<br/>unifica + valida]
    end

    subgraph API [backend/ — FastAPI]
        SEC[Segurança<br/>JWT + RBAC]
        VAL[Validação Pydantic<br/>limites físicos]
        UC[Caso de uso<br/>PreverRisco]
        PRED[ServicoPredicao<br/>Random Forest]
        PERS[ServicoPersistencia<br/>retry + timeout]
        REL[ServicoRelatorios]
        ERR[Handlers globais<br/>de exceção]
    end

    subgraph Dados [Persistência]
        ORA[(Oracle<br/>tabelas + views)]
        HIST[(Histórico local<br/>CSV offline)]
    end

    subgraph Saida [Saída]
        RESP[Score, nível de risco,<br/>recomendação e fatores]
        DASH[Dashboard Streamlit]
        AUD[(auditoria.log)]
    end

    IOT --> COL
    CLIMA --> COL
    CAD --> COL
    COL -->|POST /risco| SEC --> VAL --> UC
    UC --> PRED
    UC -->|Oracle disponível| PERS --> ORA
    UC -->|Oracle offline| HIST
    UC --> AUD
    UC --> RESP
    DASH -->|GET /api/v1/relatorios/*| REL
    REL -->|views analíticas| ORA
    REL -.->|fallback| HIST
    ERR -.->|erros viram JSON estruturado| RESP
```

### 1.1 Fluxo de ponta a ponta

1. **Coleta** — `integracao.coletor.ColetorFontes` combina cadastro, telemetria simulada e clima (Open-Meteo, com fallback para o simulador) e valida a operação.
2. **Autenticação e autorização** — o `POST /risco` exige token JWT e a permissão `EXECUTAR_PREVISAO`.
3. **Validação** — `OperacaoAgricolaRequest` rejeita valores fora dos limites físicos, categorias desconhecidas e textos com padrões de injeção, devolvendo 422 com o campo e o motivo.
4. **Previsão** — `ServicoPredicao` aplica encoders e scaler e executa o Random Forest. O resultado traz score (0–100), nível (BAIXO/MEDIO/ALTO), probabilidades, recomendação e fatores principais.
5. **Persistência** — `ServicoPersistencia` grava a operação e o alerta no Oracle (`SENSORES_OPERACAO` e `ALERTAS`). Sem banco, a operação recebe um ID `SIM-…` e vai para o histórico local.
6. **Auditoria** — cada previsão gera um evento `previsao_executada` com usuário, IP, entrada, score, nível, recomendação e onde foi persistida.
7. **Relatórios** — `GET /api/v1/relatorios/{risco-por-equipamento | risco-por-regiao | tendencia-diaria}` leem as views de `sql/04_views_analiticas.sql` ou, offline, calculam as mesmas agregações a partir do histórico local.

O script `scripts/executar_fluxo_completo.py` executa esse fluxo inteiro sem intervenção e confere cada etapa.

### 1.2 Responsabilidades dos módulos do backend

| Módulo | Responsabilidade |
|---|---|
| `backend/main.py` | Camada HTTP: rotas, dependências de segurança e montagem das respostas. Não contém regra de negócio. |
| `backend/usecases/prever_risco.py` | Orquestra predição → persistência (com fallback) → auditoria. Recebe os serviços por injeção, o que permite testá-lo com dublês. |
| `backend/services/predicao.py` | Carrega os artefatos do modelo e executa a inferência. Sobe sem o modelo e responde 503 até ele ficar disponível. |
| `backend/services/persistencia.py` | Acesso ao Oracle: gravação transacional (commit/rollback), retry com backoff, timeout, pausa após falha e leitura das views (whitelist). |
| `backend/services/historico_local.py` | Histórico em CSV usado quando o Oracle está indisponível. |
| `backend/services/relatorios.py` | Relatórios agregados com os mesmos campos nas duas fontes (Oracle ou histórico local). |
| `backend/models/` | Contratos Pydantic de entrada (com limites físicos) e de saída (inclusive `ErrorResponse` e `RelatorioResponse`). |
| `backend/excecoes.py` | Handlers globais que convertem qualquer falha em JSON estruturado. |
| `backend/config.py` | Configuração centralizada via variáveis de ambiente / `.env`. |

### 1.3 Tratamento de falhas

| Situação | Comportamento |
|---|---|
| Entrada inválida ou fora dos limites | 422 `ValidationError`, com a lista de campos e motivos |
| Sem token / sem permissão | 401 / 403 (formato `detail` do FastAPI) |
| Modelo ausente ou corrompido | API sobe normalmente; `POST /risco` responde 503 `ModeloIndisponivel` |
| Oracle não configurado | Previsão segue normalmente; operação vai para o histórico local |
| Oracle configurado, mas fora do ar | Até 3 tentativas com backoff exponencial; depois, pausa de 60 s indo direto ao fallback |
| Erro inesperado | 500 `ErroInterno`, sem expor detalhes internos; stack trace apenas no log do servidor |

### 1.4 Observação sobre o dashboard

A página de simulação do dashboard (`dashboard/app.py`) ainda carrega os artefatos do modelo diretamente, sem passar pela API. As previsões feitas por ela, portanto, não passam pela validação, persistência e auditoria descritas acima. Os relatórios por equipamento, região e tendência estão disponíveis na API para o dashboard consumir.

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
