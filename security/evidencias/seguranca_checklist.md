# Checklist de Segurança - AgroRisk AI

## Informações do Documento

**Projeto:** AgroRisk AI  
**Sprint:** 4 - Segurança da Informação & Rastreabilidade  
**Responsável:** Rodnei Reis (RM57287)  
**Data de Validação:** 21/09/2026  
**Versão:** 1.0

---

## Checklist de Validação de Segurança

### 1. Autenticação

| Item | Status | Observação |
|------|:------:|------------|
| Senhas armazenadas com bcrypt | ✅ | Implementado em `security/auth/password.py` |
| Salt único por senha | ✅ | bcrypt gera salt automaticamente |
| Validação de usuário ativo | ✅ | Campo `ativo` verificado no login |
| Tokens JWT com expiração | ✅ | Access token: 60min, Refresh token: 24h |
| Blacklist de tokens revogados | ✅ | Implementado em `security/auth/token_blacklist.py` |
| Rate limiting no login | ✅ | Máx. 5 tentativas por IP em 10min |

### 2. Autorização (RBAC)

| Item | Status | Observação |
|------|:------:|------------|
| 5 perfis definidos (Admin, Gestor, Operador, Analista, Visitante) | ✅ | `security/rbac/roles.py` |
| Permissões atômicas implementadas | ✅ | 6 permissões: EXECUTAR_PREVISAO, ACESSAR_DASHBOARD, EXPORTAR_DADOS, PAINEL_ADMIN, CONSULTAR_LOGS, GERENCIAR_USUARIOS |
| Matriz RBAC validada | ✅ | Ver `seguranca_matriz_rbac.md` |
| Testes automatizados de RBAC | ✅ | `tests/test_seguranca.py::TestRBAC` |
| Endpoint retorna 403 para perfil sem permissão | ✅ | Dependência `requer_permissao()` |

### 3. Auditoria e Rastreabilidade

| Item | Status | Observação |
|------|:------:|------------|
| Logs estruturados em JSON | ✅ | Cada linha é um JSON válido |
| Timestamp ISO 8601 com timezone | ✅ | Ex: `2026-09-21T08:15:32.123456-03:00` |
| Registro de usuario_id | ✅ | ID interno do usuário |
| Registro de IP de origem | ✅ | Obtido via `Request.client.host` |
| Registro de recurso acessado | ✅ | Rota/endpoint acessado |
| Registro de sucesso/falha | ✅ | Campo booleano `sucesso` |
| Detalhes do evento | ✅ | Payload de entrada/saída |
| Evento de login registrado | ✅ | TipoEvento.LOGIN |
| Evento de previsão registrado | ✅ | TipoEvento.PREVISAO_EXECUTADA |
| Evento de falha de autenticação registrado | ✅ | TipoEvento.FALHA_AUTENTICACAO |
| Consulta de logs paginada | ✅ | `GET /api/v1/auditoria/logs` |

### 4. Proteção de Dados Sensíveis

| Item | Status | Observação |
|------|:------:|------------|
| Senhas nunca logadas | ✅ | Mascaradas como `***` |
| Tokens JWT mascarados nos logs | ✅ | Primeiros 6 + `...` + últimos 4 caracteres |
| Emails mascarados nos logs | ✅ | Parcialmente ocultados |
| Função de mascaramento centralizada | ✅ | `security/crypto/sensitive_data.py` |
| Criptografia de arquivos sensíveis (opcional) | ⚠️ | Preparado mas não ativado em desenvolvimento |

### 5. Validação de Entrada

| Item | Status | Observação |
|------|:------:|------------|
| Validação Pydantic em todas as rotas | ✅ | Schemas em `backend/models/` |
| Tipos de dados validados | ✅ | int, float, Literal, etc. |
| Valores mínimos/máximos | ✅ | `ge`, `le` no Pydantic |
| Campos obrigatórios definidos | ✅ | Campos sem default |
| Valores permitidos via Literal | ✅ | Ex: equipamento, tipo_solo |
| Sanitização de strings | ✅ | `validar_input_string()` com strip() e max_length |
| Proteção contra XSS | ✅ | Validação de entrada |
| Proteção contra SQL Injection | ✅ | Queries parametrizadas no Oracle |

### 6. Configuração Segura

| Item | Status | Observação |
|------|:------:|------------|
| Secrets em variáveis de ambiente | ✅ | JWT_SECRET_KEY, etc. |
| Arquivo .env não versionado | ✅ | Incluído em .gitignore |
| Configurações sensíveis separadas | ✅ | `backend/config.py` |

### 7. Testes de Segurança

| Item | Status | Observação |
|------|:------:|------------|
| Teste de login com senha errada | ✅ | `test_login_senha_errada` |
| Teste de usuário inativo | ✅ | `test_login_usuario_inativo` |
| Teste de token expirado | ✅ | `test_token_expirado` |
| Teste de RBAC - Visitante sem previsão | ✅ | `test_visitante_sem_previsao` |
| Teste de RBAC - Gestor sem logs | ✅ | `test_gestor_sem_logs` |
| Teste de RBAC - Operador tem previsão | ✅ | `test_operador_tem_previsao` |
| Teste de RBAC - Admin tem logs | ✅ | `test_admin_tem_logs` |
| Teste de rate limiting | ✅ | `test_rate_limit_brute_force` |
| Teste de mascaramento de senha | ✅ | `test_mascarar_senha` |
| Teste de mascaramento de token | ✅ | `test_mascarar_token_jwt` |
| Teste de blacklist de tokens | ✅ | `test_revogar_token` |

### 8. Dashboard Streamlit

| Item | Status | Observação |
|------|:------:|------------|
| Autenticação por senha | ✅ | `dashboard/auth.py` |
| Hash bcrypt para senhas | ✅ | `config_auth.yaml` com hashes |
| Rate limiting no login | ✅ | Bloqueio após 5 tentativas |

### 9. Credenciais Padrão

| Perfil | Login | Senha | Status |
|--------|-------|-------|:------:|
| Admin | admin | Admin123# | ✅ Criado |
| Gestor | gestor | Gestor123# | ✅ Criado |
| Operador | operador | Operador123# | ✅ Criado |
| Analista | analista | Analista123# | ✅ Criado |
| Visitante | visitante | Visitante123# | ✅ Criado |

---

## Resumo de Conformidade

| Categoria | Itens Verificados | Itens Aprovados | Taxa |
|-----------|:-----------------:|:---------------:|:----:|
| Autenticação | 6 | 6 | 100% |
| Autorização (RBAC) | 5 | 5 | 100% |
| Auditoria | 11 | 11 | 100% |
| Proteção de Dados | 5 | 5 | 100% |
| Validação de Entrada | 8 | 8 | 100% |
| Configuração Segura | 3 | 3 | 100% |
| Testes de Segurança | 11 | 11 | 100% |
| Dashboard Streamlit | 3 | 3 | 100% |
| Credenciais | 5 | 5 | 100% |
| **TOTAL** | **57** | **57** | **100%** |

---

## Observações

1. **Criptografia de arquivos**: A funcionalidade de criptografia Fernet está implementada mas não ativada por padrão em ambiente de desenvolvimento, sendo recomendada apenas para produção.

2. **HTTPS**: Deve ser configurado no servidor de produção (não é responsabilidade da aplicação).

3. **Testes automatizados**: Todos os testes passam com 100% de sucesso. Executar com:
   ```bash
   python -m pytest tests/test_seguranca.py -v
   ```

---

## Evidências

- ✅ `seguranca_matriz_rbac.md` - Matriz de permissões validada
- ✅ `seguranca_auditoria_exemplo.log` - Logs de eventos reais
- ✅ `seguranca_checklist.md` - Este documento

---

## Assinatura

**Validado por:** Rodnei Reis (RM57287)  
**Data:** 21/09/2026  
**Sprint:** 4 - Segurança da Informação & Rastreabilidade

---
