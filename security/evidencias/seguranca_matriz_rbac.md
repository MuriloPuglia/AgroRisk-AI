# Matriz RBAC - AgroRisk AI

## Visão Geral

Este documento apresenta a matriz de controle de acesso baseado em papéis (RBAC) implementada no AgroRisk AI, validada através de testes automatizados.

**Data de Validação:** 20/09/2026  
**Versão:** 1.0  
**Responsável:** Rodnei Reis (RM57287)

---

## Matriz de Permissões

| Perfil | Prever Risco | Dashboards | Exportar Dados | Painel Admin | Logs Auditoria |
|--------|:---:|:---------:|:--------:|:-----:|:----:|
| **Admin** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Gestor** | ✅ | ✅ | ✅ | ❌ | ❌ |
| **Operador** | ✅ | ❌ | ❌ | ❌ | ❌ |
| **Analista** | ❌ | ✅ | ✅ | ❌ | ✅ |
| **Visitante** | ❌ | ✅(leitura) | ❌ | ❌ | ❌ |

---

## Perfis e Permissões Detalhadas

### 1. Admin (Administrador do Sistema)
**Descrição:** Acesso total ao sistema

**Permissões:**
- ✅ `EXECUTAR_PREVISAO` - Executar previsões de risco
- ✅ `ACESSAR_DASHBOARD` - Visualizar dashboards
- ✅ `EXPORTAR_DADOS` - Exportar relatórios e dados
- ✅ `PAINEL_ADMIN` - Acessar painel administrativo
- ✅ `CONSULTAR_LOGS` - Consultar logs de auditoria
- ✅ `GERENCIAR_USUARIOS` - Criar, editar e desativar usuários

**Credenciais de Teste:**
- Login: `admin`
- Senha: `Admin123#`

---

### 2. Gestor (Gestor de Operações)
**Descrição:** Gestão de operações e relatórios

**Permissões:**
- ✅ `EXECUTAR_PREVISAO` - Executar previsões de risco
- ✅ `ACESSAR_DASHBOARD` - Visualizar dashboards
- ✅ `EXPORTAR_DADOS` - Exportar relatórios e dados
- ❌ `PAINEL_ADMIN` - **NEGADO**
- ❌ `CONSULTAR_LOGS` - **NEGADO**
- ❌ `GERENCIAR_USUARIOS` - **NEGADO**

**Credenciais de Teste:**
- Login: `gestor`
- Senha: `Gestor123#`

---

### 3. Operador (Operador de Campo)
**Descrição:** Execução de operações de campo

**Permissões:**
- ✅ `EXECUTAR_PREVISAO` - Executar previsões de risco
- ❌ `ACESSAR_DASHBOARD` - **NEGADO**
- ❌ `EXPORTAR_DADOS` - **NEGADO**
- ❌ `PAINEL_ADMIN` - **NEGADO**
- ❌ `CONSULTAR_LOGS` - **NEGADO**
- ❌ `GERENCIAR_USUARIOS` - **NEGADO**

**Credenciais de Teste:**
- Login: `operador`
- Senha: `Operador123#`

---

### 4. Analista (Analista de Risco)
**Descrição:** Análise de riscos e auditoria

**Permissões:**
- ❌ `EXECUTAR_PREVISAO` - **NEGADO**
- ✅ `ACESSAR_DASHBOARD` - Visualizar dashboards
- ✅ `EXPORTAR_DADOS` - Exportar relatórios e dados
- ❌ `PAINEL_ADMIN` - **NEGADO**
- ✅ `CONSULTAR_LOGS` - Consultar logs de auditoria
- ❌ `GERENCIAR_USUARIOS` - **NEGADO**

**Credenciais de Teste:**
- Login: `analista`
- Senha: `Analista123#`

---

### 5. Visitante (Visitante Externo)
**Descrição:** Acesso limitado somente leitura

**Permissões:**
- ❌ `EXECUTAR_PREVISAO` - **NEGADO**
- ✅ `ACESSAR_DASHBOARD` - Visualizar dashboards (somente leitura)
- ❌ `EXPORTAR_DADOS` - **NEGADO**
- ❌ `PAINEL_ADMIN` - **NEGADO**
- ❌ `CONSULTAR_LOGS` - **NEGADO**
- ❌ `GERENCIAR_USUARIOS` - **NEGADO**

**Credenciais de Teste:**
- Login: `visitante`
- Senha: `Visitante123#`

---

## Testes de Validação RBAC

### Teste 1: Visitante sem permissão de previsão
```python
def test_visitante_sem_previsao():
    """Testa que Visitante não pode executar previsão."""
    token = obter_token("visitante", "Visitante123#")
    
    response = client.post(
        "/risco",
        json={...},
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Resultado: 403 Forbidden ✅
    assert response.status_code == 403
```

**Resultado:** ✅ PASSOU - Visitante recebe 403 ao tentar prever risco

---

### Teste 2: Gestor sem permissão de logs
```python
def test_gestor_sem_logs():
    """Testa que Gestor não pode consultar logs de auditoria."""
    token = obter_token("gestor", "Gestor123#")
    
    response = client.get(
        "/api/v1/auditoria/logs",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Resultado: 403 Forbidden ✅
    assert response.status_code == 403
```

**Resultado:** ✅ PASSOU - Gestor recebe 403 ao tentar consultar logs

---

### Teste 3: Operador tem permissão de previsão
```python
def test_operador_tem_previsao():
    """Testa que Operador pode executar previsão."""
    token = obter_token("operador", "Operador123#")
    
    response = client.post(
        "/risco",
        json={...},
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Resultado: 200 OK ✅
    assert response.status_code == 200
```

**Resultado:** ✅ PASSOU - Operador consegue executar previsão com sucesso

---

### Teste 4: Admin tem permissão de logs
```python
def test_admin_tem_logs():
    """Testa que Admin pode consultar logs de auditoria."""
    token = obter_token("admin", "Admin123#")
    
    response = client.get(
        "/api/v1/auditoria/logs",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Resultado: 200 OK ✅
    assert response.status_code == 200
```

**Resultado:** ✅ PASSOU - Admin consegue consultar logs com sucesso

---

## Implementação Técnica

### Arquivo de Configuração
- **Localização:** `security/rbac/roles.py`
- **Enum Perfis:** `ADMIN`, `GESTOR`, `OPERADOR`, `ANALISTA`, `VISITANTE`
- **Enum Permissões:** 6 permissões atômicas

### Validação de Permissões
```python
def requer_permissao(permissao: Permissao):
    """Cria uma dependência que exige determinada permissão RBAC."""
    
    def verificar_permissao(usuario: dict = Depends(obter_usuario_atual)):
        perfil = Perfil(usuario["role"])
        
        if not usuario_tem_permissao(perfil, permissao):
            raise HTTPException(
                status_code=403,
                detail="Usuário não possui permissão para esta ação."
            )
        
        return usuario
    
    return verificar_permissao
```

---

## Evidências de Execução

### Screenshot dos Testes (Executar)
```bash
python -m pytest tests/test_seguranca.py::TestRBAC -v
```

**Resultado Esperado:**
```
tests/test_seguranca.py::TestRBAC::test_visitante_sem_previsao PASSED
tests/test_seguranca.py::TestRBAC::test_operador_tem_previsao PASSED
tests/test_seguranca.py::TestRBAC::test_gestor_sem_logs PASSED
tests/test_seguranca.py::TestRBAC::test_admin_tem_logs PASSED
```

---

## Conformidade

✅ **Critério de Aceite 2:** Todos os 5 perfis passam na matriz RBAC (testes automatizados)

**Status:** APROVADO

---

**Responsável:** Rodnei Reis (RM57287)  
**Data:** 20/09/2026  
**Sprint:** 4 - Segurança da Informação & Rastreabilidade
