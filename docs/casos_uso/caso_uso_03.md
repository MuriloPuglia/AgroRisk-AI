# Caso de Uso 03: Gestão de Usuários, RBAC e Auditoria de Segurança

---

## 📌 Identificação
* **Código**: `UC-03`
* **Nome**: Cadastro de Operadores, Controle de Papéis e Auditoria de Acesso
* **Ator Principal**: Administrador do Sistema (TI / Segurança da Informação)
* **Atores Secundários**: Módulo de Autenticação (JWT / Bcrypt), Logs de Auditoria

---

## 🎯 Objetivo
Permitir que o administrador cadastre novos funcionários na plataforma, defina seus níveis de permissão (RBAC) e audite tentativas de violação de segurança ou acessos não autorizados.

---

## 🔄 Fluxo Principal (Cenário de Sucesso)

1. **Acesso**: O administrador acessa a página `dashboard/pages/admin.py` com credenciais autenticadas.
2. **Verificação de Permissão**: O sistema valida que a sessão possui o papel `admin` e libera a exibição do painel.
3. **Cadastro de Novo Usuário**:
   * O administrador seleciona a aba **"➕ Criar Usuário"**.
   * Preenche: Nome (*"Carlos Mendes"*), Email (*"carlos.mendes@fazenda.com.br"*), Perfil (*"operador"*), Matrícula (*"OP-089"*) e Senha.
   * O sistema valida o tamanho da senha (mínimo 8 caracteres) e gera o hash seguro em **Bcrypt**.
   * O sistema salva o registro e confirma com mensagem de sucesso.
4. **Auditoria de Segurança**:
   * O administrador clica na aba **"Logs de Auditoria"**.
   * O sistema lista todas as requisições recentes com IP de origem, timestamp e status.
   * O administrador filtra por eventos do tipo `acesso_negado`.
   * Verifica que um IP desconhecido tentou acessar `/dashboard/admin` sem token e foi devidamente bloqueado pelo gateway de segurança.
5. **Configuração de Canais**:
   * O administrador acessa a aba **"Configurações"** e ativa notificações automáticas via webhook para alertas de score ALTO emitidos no campo.
