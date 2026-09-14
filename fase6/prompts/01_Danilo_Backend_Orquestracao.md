# Prompt Sprint 4 — Danilo Lopes Almeida (RM573041)
## Backend & Orquestração | Entrega: 28/09/2026

---

### 🎯 Missão
Consolidar o backend FastAPI como núcleo estável, reproduzível e bem arquitetado do MVP AgroRisk AI. Transformar o código atual em uma estrutura de produção com tratamento de exceções completo, validações robustas, testes unitários e documentação do fluxo ponta-a-ponta.

---

### 📋 Tarefas Obrigatórias (conforme requisitos da Sprint 4)

#### 1. Refinamento da Arquitetura e Código
- **Modularizar e padronizar funções** em `backend/`:
  - Extrair lógica repetida do `main.py` para módulos de casos de uso (ex: `backend/usecases/prever_risco.py`)
  - Padronizar nomes de métodos, tratamento de retorno e tipagem Pydantic em todos os serviços
  - Revisar `backend/config.py` e centralizar todas as variáveis de ambiente (Oracle, JWT, paths dos modelos)
- **Documentar a arquitetura do sistema**:
  - Atualizar `docs/arquitetura/arquitetura_geral.md` com o diagrama final de camadas
  - Descrever o **fluxo de execução completo** (entrada → validação → modelo → persistência → resposta)
  - Registrar responsabilidades de cada módulo (`services/`, `models/`, `utils/`)

#### 2. Tratamento de Exceções e Validações
- **Implementar tratamento global de erros** no FastAPI (`@app.exception_handler`):
  - Capturar `ValidationError`, `ValueError`, `oracledb.Error`, `pickle.UnpicklingError`, `FileNotFoundError`
  - Retornar respostas JSON estruturadas com código de status apropriado (400, 401, 404, 500, 503)
  - Nunca deixar uma exceção "crua" vazar para o cliente
- **Fortalecer validações no Pydantic** (`backend/models/request.py`):
  - Adicionar `Field` com limites físicos realistas:
    - `chuva_72h`: ≥ 0 e ≤ 500 mm
    - `umidade_solo`: 0–100 %
    - `declividade`: 0–30 °
    - `distancia_agua`: ≥ 0 m
    - `temperatura`: -10 a 50 °C
    - `peso_equipamento`: 5000 a 20000 kg
    - `hora_operacao`: 5 a 20
    - `historico_atolamentos`: 0 a 10
  - Validar enums (`tipo_solo`, `tipo_pneu`, `equipamento`, `fonte_dados`)
  - Garantir que entradas ausentes ou inválidas não quebrem o fluxo

#### 3. Melhorias no Serviço de Persistência
- Em `backend/services/persistencia.py`:
  - Implementar **connection pooling** ou retry logic (até 3 tentativas com backoff) para conexões Oracle
  - Adicionar timeout nas operações de banco
  - Garantir que `connection.rollback()` seja chamado em qualquer cenário de falha
  - Criar método para consultar operações históricas (necessário para os relatórios/dashboards)
- **Criar endpoints auxiliares de relatório** em `main.py`:
  - `GET /api/v1/relatorios/risco-por-equipamento` → agregação por equipamento
  - `GET /api/v1/relatorios/risco-por-regiao` → agregação por cidade/gleba
  - `GET /api/v1/relatorios/tendencia-diaria` → série temporal de scores
  - Esses endpoints devem ler do Oracle (com fallback para CSV se offline) e retornar JSON pronto para o dashboard

#### 4. Testes Unitários do Backend
- Criar `tests/test_backend.py` com, no mínimo:
  - 5 testes do `ServicoPredicao` (entradas limítrofes, inválidas, etc.)
  - 5 testes do `ServicoPersistencia` (com mock do Oracle)
  - 3 testes de tratamento de exceções globais
  - 2 testes dos novos endpoints de relatório
- Executar e garantir que todos passem (`python -m pytest tests/ -v` ou `python -m unittest`)

#### 5. Estabilidade do Fluxo Ponta-a-Ponta
- Criar um script `scripts/executar_fluxo_completo.py` que:
  1. Simula uma operação via camada de integração
  2. Chama `POST /risco` (via FastAPI TestClient ou requests)
  3. Verifica que o score foi salvo e pode ser recuperado
  4. Loga todos os passos com timestamps
- Garantir que esse script rode **sem intervenção humana** e reproduza o fluxo 100%

---

### ✅ Critérios de Aceite
1. `uvicorn backend.main:app --port 8000` inicia sem warnings/erros
2. Todos os testes unitários passam (≥ 12 testes)
3. Nenhuma exceção crua chega ao cliente; tudo vira HTTPError estruturado
4. Script de fluxo completo executa 5 vezes consecutivas sem falhas
5. `docs/arquitetura/arquitetura_geral.md` atualizado com diagrama e responsabilidades
6. README principal atualizado com as novidades do backend

---

### 📁 Arquivos Alvo
- [backend/main.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/backend/main.py)
- [backend/services/persistencia.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/backend/services/persistencia.py)
- [backend/services/predicao.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/backend/services/predicao.py)
- [backend/models/request.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/backend/models/request.py)
- [backend/config.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/backend/config.py)
- [docs/arquitetura/arquitetura_geral.md](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/docs/arquitetura/arquitetura_geral.md)
