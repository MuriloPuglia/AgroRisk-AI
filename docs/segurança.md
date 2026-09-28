# AgroRisk AI — Arquitetura de Segurança

## 1. Visão Geral

A camada de segurança do AgroRisk AI é responsável por proteger a API,
controlar o acesso às funcionalidades do sistema, proteger credenciais e
dados sensíveis e registrar eventos relevantes de segurança.

A arquitetura de segurança é composta pelos seguintes mecanismos:

- **Authentication** — Autenticação de usuários via JWT
- **Authorization (RBAC)** — Controle de acesso baseado em papéis
- **Password Security** — Proteção de senhas com bcrypt
- **Audit Logging** — Rastreabilidade completa de eventos
- **Data Protection** — Mascaramento de dados sensíveis
- **Input Validation** — Validação de entrada com Pydantic
- **Rate Limiting** — Proteção contra brute force
- **Token Blacklist** — Revogação de tokens JWT

---

## 2. Arquitetura

O fluxo geral de segurança da aplicação é:

```
User
  ↓
Authentication (Login + JWT)
  ↓
Authenticated User
  ↓
Authorization (RBAC)
  ↓
Permission Check
  ↓
Protected API Endpoint
  ↓
Application Service
```

A autenticação identifica o usuário através de credenciais validadas contra
base persistida com hashes bcrypt. O RBAC determina quais ações esse usuário
está autorizado a executar com base no seu perfil.

---

## 3. Authentication

### 3.1 Endpoint de Login

A autenticação é realizada através do endpoint `POST /api/v1/auth/login`.

**Fluxo de autenticação:**

1. Recebe credenciais (login + senha)
2. Verifica se IP está bloqueado por rate limiting
3. Busca usuário no repositório YAML (`security/auth/users.yaml`)
4. Verifica se usuário está ativo
5. Valida senha com bcrypt via `PasswordHandler.verificar_senha()`
6. Emite token JWT com expiração configurável
7. Registra evento de login em auditoria

**Credenciais padrão criadas:**

| Login | Senha | Perfil |
|-------|-------|--------|
| admin | Admin123# | Admin |
| gestor | Gestor123# | Gestor |
| operador | Operador123# | Operador |
| analista | Analista123# | Analista |
| visitante | Visitante123# | Visitante |

### 3.2 Tokens JWT

**Configuração:**
- **Access Token:** 60 minutos de expiração
- **Refresh Token:** 24 horas de expiração
- **Algoritmo:** HS256
- **Secret:** Carregado via variável de ambiente `JWT_SECRET_KEY`

**Validação:**
- Tokens expirados são rejeitados com 401
- Tokens na blacklist são rejeitados com 401
- Campo `sub` contém o ID do usuário
- Campo `role` contém o perfil do usuário

### 3.3 Token Blacklist

Sistema de revogação de tokens implementado em `security/auth/token_blacklist.py`.

- Tokens revogados no logout são adicionados à blacklist
- Blacklist armazenada em memória (produção: usar Redis)
- Verificação automática em cada requisição protegida

---

## 4. Authorization (RBAC)

### 4.1 Perfis Definidos

O sistema possui 5 perfis com permissões específicas:

| Perfil | Descrição |
|--------|-----------|
| **Admin** | Acesso total ao sistema |
| **Gestor** | Gestão de operações e relatórios |
| **Operador** | Execução de operações de campo |
| **Analista** | Análise de riscos e auditoria |
| **Visitante** | Acesso limitado somente leitura |

### 4.2 Matriz de Permissões

| Perfil | Prever Risco | Dashboards | Exportar Dados | Painel Admin | Logs Auditoria |
|--------|:---:|:---------:|:--------:|:-----:|:----:|
| **Admin** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Gestor** | ✅ | ✅ | ✅ | ❌ | ❌ |
| **Operador** | ✅ | ❌ | ❌ | ❌ | ❌ |
| **Analista** | ❌ | ✅ | ✅ | ❌ | ✅ |
| **Visitante** | ❌ | ✅(leitura) | ❌ | ❌ | ❌ |

### 4.3 Implementação

```python
# Exemplo de uso em endpoint
@app.post("/risco")
def prever_risco(
    usuario: dict = Depends(requer_permissao(Permissao.EXECUTAR_PREVISAO)),
):
    # Apenas Admin, Gestor e Operador têm acesso
    ...
```

**Arquivos:**
- `security/rbac/roles.py` — Definição de perfis e permissões
- `security/auth/dependencies.py` — Dependências de autorização

---

### 4.4 Reconhecimento de alertas

A permissão `alerta:reconhecer` é concedida somente ao perfil `GESTOR` e protege `PATCH /api/v1/alertas/{id_alerta}/reconhecimento`. O identificador do reconhecedor vem do subject do JWT assinado; usuário e horário enviados pelo navegador não são confiáveis. O dashboard emite o JWT no servidor a partir da sessão autenticada.

## 5. Password Security

### 5.1 Armazenamento

As senhas são protegidas utilizando **bcrypt** com salt automático.

**Implementação:** `security/auth/password.py`

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_senha(senha: str) -> str:
    return pwd_context.hash(senha)

def verificar_senha(senha: str, hash: str) -> bool:
    return pwd_context.verify(senha, hash)
```

**Características:**
- Hash bcrypt com custo 12 (padrão)
- Salt único gerado automaticamente
- Senhas nunca armazenadas em texto plano
- Verificação segura contra timing attacks

### 5.2 Política de Senhas

- Mínimo de 8 caracteres
- Pelo menos 1 letra maiúscula
- Pelo menos 1 letra minúscula
- Pelo menos 1 número
- Pelo menos 1 caractere especial

---

## 6. Audit Logging

### 6.1 Eventos Registrados

O sistema registra automaticamente os seguintes eventos:

| Evento | Descrição |
|--------|-----------|
| `LOGIN` | Login bem-sucedido |
| `FALHA_AUTENTICACAO` | Falha de autenticação |
| `TOKEN_EMITIDO` | Token JWT emitido |
| `TOKEN_INVALIDO` | Token rejeitado |
| `LOGOUT` | Logout do usuário |
| `PREVISAO_EXECUTADA` | Previsão de risco executada |
| `PERMISSAO_NEGADA` | Acesso negado por RBAC |
| `ACESSO_API` | Acesso a endpoint protegido |
| `RATE_LIMIT_EXCEDIDO` | IP bloqueado por muitas tentativas |
| `DADOS_ALTERADOS` | Alteração em cadastros/configurações |

### 6.2 Campos do Log

Cada evento contém:

| Campo | Descrição |
|-------|-----------|
| `timestamp` | ISO 8601 com timezone |
| `evento` | Tipo do evento |
| `usuario_id` | ID interno do usuário |
| `ip_origem` | IP do cliente |
| `recurso_acessado` | Rota/endpoint acessado |
| `sucesso` | Boolean indicando sucesso/falha |
| `detalhes` | Payload adicional (dados sensíveis mascarados) |

### 6.3 Consulta de Logs

**Endpoint:** `GET /api/v1/auditoria/logs`

**Permissão:** Apenas Admin e Analista

**Parâmetros:**
- `page` — Página (começa em 1)
- `page_size` — Tamanho da página (default: 50)
- `tipo_evento` — Filtrar por tipo
- `usuario_id` — Filtrar por usuário
- `data_inicio` — Filtrar a partir de data
- `data_fim` — Filtrar até data
- `sucesso` — Filtrar por sucesso/falha

---

## 7. Proteção de Dados Sensíveis

### 7.1 Mascaramento

Dados sensíveis são automaticamente mascarados nos logs:

| Dado | Mascaramento |
|------|-------------|
| Senhas | `***` (completamente oculto) |
| Token JWT | Primeiros 6 + `...` + últimos 4 caracteres |
| Email | Parcialmente ocultado (ex: `r***@agrorisk.local`) |

**Implementação:** `security/crypto/sensitive_data.py`

```python
def mascarar_valor(campo: str, valor: str) -> str:
    if campo in ["senha", "password"]:
        return "***"
    if campo in ["access_token", "token"]:
        return f"{valor[:6]}...{valor[-4:]}"
    if campo == "email":
        partes = valor.split("@")
        return f"{partes[0][0]}***@{partes[1]}"
    return valor
```

### 7.2 Criptografia (Opcional)

Criptografia Fernet simétrica disponível para arquivos sensíveis em produção:

- `security/crypto/encryption.py`
- Chave carregada via `ENCRYPTION_KEY`

---

## 8. Input Validation

### 8.1 Validação Pydantic

Todas as entradas da API são validadas via Pydantic.

**Exemplo:** `backend/models/request.py`

```python
class OperacaoAgricolaRequest(BaseModel):
    equipamento: Literal["Trator", "Colheitadeira", "Pulverizador"]
    peso_equipamento: int = Field(..., ge=5000, le=15000)
    chuva_72h: float = Field(..., ge=0.0, le=150.0)
    # ...
```

**Validações aplicadas:**
- Tipos de dados (int, float, str, Literal)
- Valores mínimos e máximos (`ge`, `le`)
- Valores permitidos (`Literal`)
- Campos obrigatórios (sem default)
- Sanitização de strings (strip, max_length)

### 8.2 Proteção contra Injeção

- **SQL Injection:** Queries parametrizadas no Oracle
- **XSS:** Sanitização de campos string
- **Validação extra:** `validar_input_string()` com regex

---

## 9. Rate Limiting

### 9.1 Configuração

Proteção contra brute force no login:

- **Limite:** 5 tentativas por IP
- **Janela:** 10 minutos
- **Bloqueio:** Temporário após exceder limite

**Implementação:** `security/auth/rate_limiter.py`

### 9.2 Resposta

Ao exceder o limite:

```json
{
  "detail": "Muitas tentativas de login. Tente novamente em 8 minutos."
}
```

Status HTTP: **429 Too Many Requests**

---

## 10. Secrets Management

### 10.1 Variáveis de Ambiente

Configurações sensíveis carregadas via variáveis de ambiente:

| Variável | Descrição |
|----------|-----------|
| `JWT_SECRET_KEY` | Chave secreta para JWT |
| `ENCRYPTION_KEY` | Chave para criptografia Fernet |
| `ORACLE_USER` | Usuário do banco Oracle |
| `ORACLE_PASSWORD` | Senha do banco Oracle |

### 10.2 Arquivo .env

```
JWT_SECRET_KEY=sua-chave-secreta-super-segura
ENCRYCTION_KEY=sua-chave-fernet
ORACLE_USER=agrorisk_user
ORACLE_PASSWORD=sua-senha-oracle
```

**Importante:** O arquivo `.env` está incluído em `.gitignore` e não deve ser versionado.

---

## 11. Dashboard Streamlit

### 11.1 Autenticação

O dashboard Streamlit possui autenticação própria em `dashboard/auth.py`:

- Hash bcrypt para senhas
- Configuração em `config_auth.yaml`
- Rate limiting de 5 tentativas por IP

### 11.2 Configuração

```yaml
# dashboard/config_auth.yaml
credentials:
  usernames:
    admin:
      email: admin@agrorisk.local
      name: Administrador
      password: $2b$12$... # hash bcrypt
      role: admin
```

---

## 12. Testes de Segurança

### 12.1 Cobertura

Arquivo: `tests/test_seguranca.py`

| Categoria | Testes | Status |
|-----------|:------:|:------:|
| Autenticação | 3 | ✅ |
| RBAC | 4 | ✅ |
| Auditoria | 2 | ✅ |
| Rate Limiting | 1 | ✅ |
| Mascaramento | 3 | ✅ |
| Token Blacklist | 1 | ✅ |
| **Total** | **14** | ✅ |

### 12.2 Execução

```bash
python -m pytest tests/test_seguranca.py -v
```

---

## 13. Evidências

A pasta `security/evidencias/` contém os arquivos de prova:

1. **seguranca_matriz_rbac.md** — Matriz de permissões validada
2. **seguranca_auditoria_exemplo.log** — Logs de eventos reais
3. **seguranca_checklist.md** — Checklist de segurança verificado

---

## 14. Conformidade Sprint 4

### 14.1 Critérios de Aceite

| Critério | Status |
|----------|:------:|
| Login via `/api/v1/auth/login` funciona com 5 credenciais padrão | ✅ |
| Todos os 5 perfis passam na matriz RBAC | ✅ |
| Logs de auditoria contêm 7 campos mínimos | ✅ |
| Nenhum dado sensível aparece cru nos logs | ✅ |
| `tests/test_seguranca.py` executa com 100% sucesso | ✅ |
| Pasta `security/evidencias/` contém 3 arquivos de prova | ✅ |

### 14.2 Resumo de Implementação

| Item | Implementação |
|------|---------------|
| Autenticação forte | ✅ JWT + bcrypt |
| Autorização RBAC | ✅ 5 perfis + 6 permissões |
| Logs de auditoria | ✅ 11 tipos de eventos |
| Proteção de dados | ✅ Mascaramento automático |
| Rate limiting | ✅ 5 tentativas / 10 min |
| Token blacklist | ✅ Revogação de tokens |
| Input validation | ✅ Pydantic + sanitização |
| Testes automatizados | ✅ 14 testes passando |

---

**Responsável:** Rodnei Reis (RM57287)  
**Sprint:** 4 - Segurança da Informação & Rastreabilidade  
**Data:** 21/09/2026
