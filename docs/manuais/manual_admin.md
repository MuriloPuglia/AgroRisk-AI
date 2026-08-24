# Manual do Administrador do Sistema — AgroRisk AI

<p align="center">
  <strong>Guia de Gestão de Usuários, Controle de Acesso (RBAC) e Auditoria</strong>
</p>

---

## 🎯 Objetivo
Este manual orienta o **Administrador de TI / Segurança** na gestão de credenciais, controle de acesso baseado em funções (RBAC), auditoria de logs e configuração geral do ecossistema AgroRisk AI.

---

## ⚙️ 1. Painel de Administração (`dashboard/pages/admin.py`)

Acesse o menu administrativo através de `dashboard/pages/admin.py` ou selecione o módulo de gestão.

### Funcionalidades Disponíveis:

1. **Gestão de Usuários**:
   * **Listar**: Visualize todos os usuários cadastrados, filtrando por perfil (`admin`, `gestor`, `operador`, `analista`, `visitante`) e status (`Ativo`/`Inativo`).
   * **Criar**: Cadastre novos operadores ou analistas informando nome, email, perfil de permissão e senha com requisitos de complexidade.
   * **Editar / Desativar**: Altere papéis ou desative acessos de funcionários desligados.

2. **Logs de Auditoria de Segurança**:
   * Rastreamento cronológico de eventos (`login`, `logout`, `previsao`, `acesso_negado`).
   * Exibição de IP de origem, timestamp, recurso acessado e status da operação.
   * Painel de **Alertas de Segurança** para tentativas de login inválidas ou requisições não autorizadas.

3. **Estatísticas e Monitoramento**:
   * Contadores de operações diárias, uptime dos serviços e distribuição de carga por tipo de equipamento.

4. **Configurações Globais**:
   * Definição de políticas de retenção de dados (dias de armazenamento para operações e logs).
   * Canais de notificação (emails de administradores e webhooks de disparo).
   * Health checks em tempo real das conexões com o Oracle Database e API Open-Meteo.

---

## 🔒 2. Matriz de Perfis e Permissões (RBAC)

| Perfil | Prever Risco | Visualizar Dashboards | Exportar Histórico | Criar/Editar Usuários | Configurar Sistema |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Admin** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Gestor** | ✅ | ✅ | ✅ | ❌ | ❌ |
| **Operador** | ✅ | ❌ | ❌ | ❌ | ❌ |
| **Analista** | ❌ | ✅ | ✅ | ❌ | ❌ |
| **Visitante** | ❌ | ✅ (Leitura) | ❌ | ❌ | ❌ |
