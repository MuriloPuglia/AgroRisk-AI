# Prompt Sprint 4 — Rodnei Reis (RM57287)
## Segurança da Informação & Rastreabilidade | Entrega: 28/09/2026

---

### 🎯 Missão
Consolidar todas as camadas de segurança do MVP: autenticação forte, autorização RBAC consolidada, logs de auditoria completos, proteção de dados sensíveis e evidências de boas práticas. Garantir que **todas as entradas, saídas e decisões do sistema sejam rastreáveis** para auditoria e explicabilidade do score.

---

### 📋 Tarefas Obrigatórias (conforme requisitos da Sprint 4)

#### 1. Autenticação & Autorização (Consolidação)
- Em `backend/main.py`, **substituir o login simplificado atual** (o `login()` de [main.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/backend/main.py#L44-L61) fixa role "admin" baseado em substring) pelo `AuthService` completo:
  - O endpoint `/api/v1/auth/login` deve:
    1. Buscar o usuário em uma base YAML/JSON persistida (em `security/auth/users.yaml` com hashes bcrypt)
    2. Verificar se o usuário está `ativo`
    3. Validar senha com `PasswordHandler.verificar_senha()`
    4. Registrar **login bem-sucedido** ou **falha** em auditoria com IP
    5. Retornar access_token JWT + (opcional) refresh_token
- Em `security/auth/dependencies.py`:
  - Garantir que a validação do JWT expira corretamente (ajustar tempo de expiração: access_token = 60 min, refresh_token = 24h)
  - Implementar validação de token revogado (blacklist simples em arquivo ou memória)
- **Criar usuário padrão de demonstração** ao rodar `python setup_projeto.py --usuario`:
  - admin / Admin123#  (perfil admin)
  - gestor / Gestor123# (perfil gestor)
  - operador / Operador123# (perfil operador)
  - analista / Analista123# (perfil analista)
  - Todos os hashes gerados com bcrypt via `security/auth/password.py`

#### 2. Rastreabilidade — Logs de Auditoria Completos
- Em `security/audit/logger.py`:
  - Expandir os tipos de evento (`TipoEvento`) para incluir:
    - `PREVISAO_EXECUTADA` → salvar entrada completa (11 features), score, nível de risco, recomendação, timestamp, usuário, IP
    - `DADOS_ALTERADOS` → qualquer edição em cadastros/configurações
    - `TOKEN_EMITIDO`, `TOKEN_EXPIRADO`, `TOKEN_INVALIDO`
    - `ACESSO_API`, `FALHA_AUTENTICACAO`, `LOGOUT`
  - **Todo log de evento deve incluir**:
    - `timestamp` ISO 8601 com timezone
    - `usuario_id` (não o login, o ID interno)
    - `ip_origem` (pegar do request FastAPI via `Request.client.host`)
    - `recurso_acessado` (rota, endpoint, página)
    - `sucesso` (bool)
    - `detalhes` (payload de entrada + saída — mascarar dados sensíveis)
  - Criar rota de consulta: `GET /api/v1/auditoria/logs` (apenas Admin/Analista) com paginação e filtros por período/tipo/usuário

#### 3. Proteção de Dados Sensíveis
- Em `security/crypto/sensitive_data.py` e `security/crypto/encryption.py`:
  - **Mascarar** dados sensíveis antes de logar:
    - Senhas → nunca logar nem em hash (só "***")
    - Token JWT → logar só primeiros 6 + "..." + últimos 4 caracteres
    - Se futuramente houver CPF/CNPJ → aplicar máscara `***.***.***-**`
  - **Criptografar** (opcionalmente com Fernet simétrico) os arquivos `auditoria.log` e `users.yaml` em ambientes de produção
  - Validar inputs contra XSS/Injeção SQL em TODAS as rotas:
    - Já o Pydantic ajuda, mas adicionar validação extra de `strip()`, `max_length`, e regex em campos string
- **Proteger o dashboard Streamlit**:
  - Em `dashboard/auth.py`, integrar autenticação por senha com bcrypt (não só o formulário simplificado)
  - Adicionar rate limit de 5 tentativas de login por IP por 10 min (bloquear temporariamente após 5 falhas)

#### 4. Segurança e RBAC na API
- Em `security/rbac/roles.py` e `security/auth/dependencies.py`:
  - Revisar e **testar todas as permissões** contra a matriz RBAC do README:
    | Perfil | Prever Risco | Dashboards | Exportar Dados | Painel Admin | Logs Auditoria |
    |--------|:---:|:---:|:---:|:---:|:---:|
    | Admin | ✅ | ✅ | ✅ | ✅ | ✅ |
    | Gestor | ✅ | ✅ | ✅ | ❌ | ❌ |
    | Operador | ✅ | ❌ | ❌ | ❌ | ❌ |
    | Analista | ❌ | ✅ | ✅ | ❌ | ✅ |
    | Visitante | ❌ | ✅(leitura) | ❌ | ❌ | ❌ |
  - Garantir que `POST /risco` retorne **403 Forbidden** para Visitante/Analista
  - Garantir que `GET /api/v1/auditoria/logs` retorne 403 para Operador/Gestor/Visitante

#### 5. Testes de Segurança e Evidências
- Criar `tests/test_seguranca.py` com, no mínimo:
  - 3 testes de autenticação (senha errada, usuário inativo, token expirado)
  - 4 testes de RBAC (verificar 403 em perfis sem permissão)
  - 2 testes de auditoria (confirmar que login e previsão geram registros em log)
  - 1 teste de rate limit / brute-force protection
- **Gerar evidências** em `security/evidencias/`:
  - `seguranca_matriz_rbac.md` → matriz de permissões validada + prints dos testes
  - `seguranca_auditoria_exemplo.log` → 20 linhas de logs de eventos reais (login, previsão, falha)
  - `seguranca_checklist.md` → checklist auto-aplicado: senhas bcrypt? JWT com expiração? Dados mascarados? Rate limit? HTTPS? (marcar itens atendidos)
- Atualizar `docs/seguranca.md` com um resumo executivo das medidas adotadas.

---

### ✅ Critérios de Aceite
1. Login via `/api/v1/auth/login` funciona com as 5 credenciais padrão e bloqueia senha errada
2. Todos os 5 perfis passam na matriz RBAC (testes automatizados)
3. Logs de auditoria contêm os 7 campos mínimos (timestamp, user_id, IP, recurso, etc.)
4. Nenhum dado sensível aparece cru nos logs
5. `tests/test_seguranca.py` executa com 100% de sucesso
6. Pasta `security/evidencias/` contém os 3 arquivos de prova

---

### 📁 Arquivos Alvo
- [security/auth/auth_service.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/security/auth/auth_service.py)
- [security/auth/dependencies.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/security/auth/dependencies.py)
- [security/auth/jwt_handler.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/security/auth/jwt_handler.py)
- [security/audit/logger.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/security/audit/logger.py)
- [security/crypto/sensitive_data.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/security/crypto/sensitive_data.py)
- [security/rbac/roles.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/security/rbac/roles.py)
- [dashboard/auth.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/dashboard/auth.py)
- [setup_projeto.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/setup_projeto.py)
- [docs/seguranca.md](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/docs/seguranca.md)
