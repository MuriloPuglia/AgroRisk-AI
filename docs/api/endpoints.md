# Documentação de Endpoints da API — AgroRisk AI

A API REST do **AgroRisk AI** foi desenvolvida com **FastAPI**, oferecendo inferência preditiva em tempo real, validação estrutural com Pydantic, autenticação segura via JWT, controle de acesso RBAC e logs estruturados de auditoria.

**Base URL Local**: `http://localhost:8000`  
**Swagger UI Interativo**: `http://localhost:8000/docs`  
**Redoc**: `http://localhost:8000/redoc`

---

## 📋 Sumário de Endpoints

| Método | Endpoint | Autenticação | Descrição |
| :--- | :--- | :---: | :--- |
| `GET` | `/api/v1/alertas` | Bearer Token | Lista alertas persistidos e estado de reconhecimento (requer Oracle) |
| `PATCH` | `/api/v1/alertas/{id_alerta}/reconhecimento` | Bearer Token (GESTOR) | Registra o primeiro reconhecimento no Oracle |
| `GET` | `/` | Pública | Mensagem de boas-vindas e status da API |
| `GET` | `/health` | Pública | Health check e diagnóstico de conectividade |
| `POST` | `/risco` | Opcional/Bearer | Predição de risco de atolamento com persistência |
| `POST` | `/api/v1/previsao` | Bearer Token | Endpoint oficial v1 com controle RBAC e auditoria |
| `POST` | `/api/v1/auth/login` | Pública | Autenticação de usuário e emissão de JWT Token |
| `POST` | `/api/v1/auth/refresh` | Bearer Token | Renovação do Token JWT de acesso |
| `GET` | `/api/v1/estatisticas` | Bearer Token | Estatísticas consolidadas para gestores e seguradora |

---

## 1. Endpoints Básicos e Diagnóstico

### `GET /`
Retorna o status online do backend.

* **Headers**: Nenhum
* **Resposta de Sucesso (200 OK)**:
```json
{
  "mensagem": "AgroRisk AI API",
  "status": "online"
}
```

---

### `GET /health`
Verifica a saúde operacional dos componentes da aplicação (API, modelo ML em memória e conexão com banco).

* **Resposta de Sucesso (200 OK)**:
```json
{
  "status": "healthy",
  "servico": "AgroRisk AI",
  "versao": "1.0.0",
  "timestamp": "2024-01-15T14:35:00Z"
}
```

---

## 2. Autenticação e Segurança (`/api/v1/auth`)

### `POST /api/v1/auth/login`
Autentica o usuário com base em email/username e senha criptografada (Bcrypt) e retorna tokens JWT.

* **Content-Type**: `application/json`
* **Request Body**:
```json
{
  "username": "operador01",
  "password": "senha_segura_123"
}
```
* **Resposta de Sucesso (200 OK)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "username": "operador01",
    "nome": "João Silva",
    "roles": ["operador"]
  }
}
```
* **Respostas de Erro**:
  * `401 Unauthorized`: Credenciais incorretas ou conta inativa.

---

## 3. Previsão de Risco Operacional

### `POST /risco` (ou `/api/v1/previsao`)
Recebe os dados climáticos, parâmetros do solo e perfil do maquinário para calcular o risco de atolamento.

* **Headers**:
  * `Content-Type`: `application/json`
  * `Authorization`: `Bearer <SEU_TOKEN_JWT>` (recomendado)
* **Request Body (JSON)**:
```json
{
  "equipamento": "Colheitadeira",
  "peso_equipamento": 12000.0,
  "tipo_pneu": "padrao",
  "chuva_72h": 85.5,
  "temperatura": 28.0,
  "tipo_solo": "argiloso",
  "umidade_solo": 78.5,
  "declividade": 8.5,
  "distancia_agua": 150.0,
  "hora_operacao": 14,
  "historico_atolamentos": 3,
  "fonte_dados": "IOT"
}
```

#### Dicionário dos Campos de Entrada:
* `equipamento` (str): `"Trator"`, `"Colheitadeira"`, `"Pulverizador"`
* `peso_equipamento` (float): Peso operacional em kg (ex: `7000` a `15000`)
* `tipo_pneu` (str): `"padrao"`, `"esteira"`, `"alta_flutuacao"`
* `chuva_72h` (float): Acumulado de precipitação em mm (0 a 150 mm)
* `temperatura` (float): Temperatura ambiente em °C (5 a 50 °C)
* `tipo_solo` (str): `"argiloso"`, `"franco"`, `"arenoso"`
* `umidade_solo` (float): Percentual volumétrico de umidade (0 a 100%)
* `declividade` (float): Inclinação do terreno em graus (0 a 45°)
* `distancia_agua` (float): Distância em metros do corpo d'água mais próximo (5 a 2000 m)
* `hora_operacao` (int): Hora do dia em formato 24h (0 a 23)
* `historico_atolamentos` (int): Ocorrências anteriores registradas na gleba (0 a 10)
* `fonte_dados` (str, opcional): `"MANUAL"`, `"IOT"`, `"API_OPENMETEO"`

* **Resposta de Sucesso (200 OK)**:
```json
{
  "success": true,
  "operacao_id": 1042,
  "previsao": {
    "score": 87.3,
    "nivel_risco": "ALTO",
    "probabilidade_baixo": 2.1,
    "probabilidade_medio": 10.6,
    "probabilidade_alto": 87.3,
    "recomendacao": "⛔ OPERAÇÃO NÃO RECOMENDADA. Solo saturado e proximidade crítica de corpos d'água.",
    "fatores_principais": [
      "distancia_agua",
      "umidade_solo",
      "chuva_72h"
    ]
  },
  "metadata": {
    "fonte_dados": "IOT",
    "equipamento": "Colheitadeira"
  }
}
```

* **Respostas de Erro**:
  * `400 Bad Request`: Dados com inconsistência física (ex: umidade > 100%, declividade negativa).
  * `422 Unprocessable Entity`: Formato JSON inválido ou tipos incorretos.
  * `500 Internal Server Error`: Falha ao carregar artefatos ML ou timeout de persistência.

## 4. Alertas e reconhecimento pelo gestor

`GET /api/v1/alertas` lista alertas persistidos na tabela `ALERTAS` do Oracle, com `id_alerta`, `id_operacao` e estado de reconhecimento. Aceita `nivel_risco` (`ALTO`, `MEDIO` ou `BAIXO`) e `limite` (1 a 100, padrao 20). Requer JWT com permissao `dashboard:acessar`. Se Oracle estiver indisponivel, retorna `503`; o historico CSV offline nao e misturado nesta resposta.

`PATCH /api/v1/alertas/{id_alerta}/reconhecimento` nao recebe payload. Requer JWT e permissao `alerta:reconhecer`, exclusiva do perfil `GESTOR`. O backend obtem a identidade do subject JWT e horario de `SYSTIMESTAMP` no Oracle. O primeiro reconhecimento e preservado em chamadas repetidas. Retorna `200` com o registro, `401` sem autenticacao, `403` sem permissao, `404` para ID inexistente ou `503` quando Oracle esta indisponivel.
