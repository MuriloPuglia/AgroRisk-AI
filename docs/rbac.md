# AgroRisk AI — Role-Based Access Control

## 1. Objetivo

Role-Based Access Control (RBAC) é utilizado para controlar quais
funcionalidades cada usuário pode acessar.

Em vez de definir permissões individualmente para cada usuário, as
permissões são associadas a roles.

O fluxo é:

User
  ↓
Role
  ↓
Permissions
  ↓
Requested Action
  ↓
Allow / Deny

---

## 2. Roles

O sistema utiliza diferentes perfis de usuário.

Os roles atualmente definidos no sistema devem ser consultados em:

`security/rbac/roles.py`

Os principais perfis definidos pelo projeto incluem:

- ANALISTA
- GESTOR
- ADMIN
- VISITANTE

---

## 3. Permissions

Cada role possui um conjunto específico de permissões.

As permissões devem ser mantidas centralizadas em:

`security/rbac/roles.py`

Isso evita que regras de autorização sejam espalhadas pelo código da
aplicação.

---

A permissao `alerta:reconhecer` e exclusiva do perfil `GESTOR`. Ela protege `PATCH /api/v1/alertas/{id_alerta}/reconhecimento`; a consulta da lista exige `dashboard:acessar`.

## 4. Authorization Flow

Quando um usuário tenta acessar uma funcionalidade protegida:

1. O token do usuário é recebido.
2. O JWT é validado.
3. O `user_id` e o `role` são extraídos.
4. O sistema identifica a permissão necessária para a ação.
5. O RBAC verifica se o role possui essa permissão.
6. O acesso é permitido ou negado.

Exemplo:

```python
Depends(
    requer_permissao(
        Permissao.EXECUTAR_PREVISAO
    )
)****
