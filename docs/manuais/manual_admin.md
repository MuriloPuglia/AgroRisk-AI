# Manual do Administrador do Sistema — AgroRisk AI

<p align="center">
  <strong>Guia de Gestão de Usuários, Controle de Acesso (RBAC) e Auditoria</strong>
</p>

---

## 🎯 Objetivo

Este manual orienta o **Administrador de TI / Segurança** na gestão de credenciais, controle de acesso baseado em funções (RBAC), auditoria de logs e configuração geral do ecossistema AgroRisk AI.

---

## ⚙️ 1. Painel de Administração

O painel administrativo está relacionado ao módulo:

`dashboard/views/admin.py`

O acesso às funcionalidades administrativas depende do perfil de usuário configurado no sistema.

### Funcionalidades disponíveis

#### 1. Gestão de Usuários

O administrador pode utilizar o módulo de gestão de usuários para:

- visualizar os usuários cadastrados;
- consultar o perfil de cada usuário;
- criar novos usuários;
- editar informações e permissões;
- desativar acessos quando necessário.

Os perfis utilizados pelo sistema incluem:

- `admin`
- `gestor`
- `operador`
- `analista`
- `visitante`

A utilização de cada perfil deve seguir as permissões definidas pela política de acesso do sistema.

---

## 🔒 2. Controle de Acesso RBAC

O AgroRisk AI utiliza **Role-Based Access Control (RBAC)** para controlar o acesso às funcionalidades de acordo com o perfil do usuário.

### Matriz de Perfis e Permissões

| Perfil | Prever Risco | Visualizar Dashboards | Exportar Histórico | Criar/Editar Usuários | Configurar Sistema |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Admin** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Gestor** | ✅ | ✅ | ✅ | ❌ | ❌ |
| **Operador** | ✅ | ❌ | ❌ | ❌ | ❌ |
| **Analista** | ❌ | ✅ | ✅ | ❌ | ❌ |
| **Visitante** | ❌ | ✅ (Leitura) | ❌ | ❌ | ❌ |

O administrador deve conceder somente as permissões necessárias para cada função.

---

## 👤 3. Criação e Gestão de Usuários

Para cadastrar um novo usuário:

1. Acesse o módulo administrativo.
2. Utilize a funcionalidade de gestão de usuários.
3. Informe os dados solicitados.
4. Defina o perfil de acesso adequado.
5. Configure a credencial de acesso conforme as regras do sistema.
6. Salve o cadastro.

### Alteração de usuários

Quando necessário, o administrador pode:

- alterar informações do usuário;
- alterar seu perfil de acesso;
- desativar um usuário;
- revisar as permissões atribuídas.

Usuários que não precisam mais acessar o sistema devem ter seu acesso desativado conforme os procedimentos administrativos definidos.

---

## 🛡️ 4. Logs de Auditoria

O sistema possui mecanismos de rastreabilidade das operações relacionadas à segurança.

Entre os eventos registrados estão:

- `login`;
- `logout`;
- `previsao`;
- `acesso_negado`.

Os registros de auditoria podem conter informações como:

- data e horário;
- usuário;
- evento realizado;
- recurso acessado;
- endereço IP;
- resultado da operação.

Os logs devem ser utilizados para investigação de acessos, acompanhamento de eventos e auditoria de segurança.

---

## 🚨 5. Alertas de Segurança

O administrador deve acompanhar eventos relacionados a:

- tentativas de autenticação inválidas;
- acessos não autorizados;
- falhas de autenticação;
- operações que apresentem comportamento inesperado.

Quando identificado um evento de segurança relevante, o administrador deve seguir os procedimentos internos de resposta e investigação.

---

## 📊 6. Monitoramento do Sistema

O módulo administrativo pode apresentar informações relacionadas ao funcionamento da aplicação.

Entre os indicadores previstos estão:

- quantidade de operações;
- disponibilidade dos serviços;
- distribuição das operações por equipamento;
- informações relacionadas ao funcionamento dos componentes.

Essas informações auxiliam o administrador no acompanhamento do ambiente.

---

## ⚙️ 7. Configurações do Sistema

As configurações administrativas podem envolver políticas relacionadas ao funcionamento do ambiente, incluindo:

- retenção de dados;
- retenção de logs;
- canais de notificação;
- configurações de usuários;
- acompanhamento das integrações disponíveis.

Alterações de configuração devem ser realizadas somente por usuários autorizados.

---

## 🔗 8. Integrações e Health Checks

O ambiente AgroRisk AI possui componentes de integração relacionados à obtenção, processamento e armazenamento dos dados.

O administrador deve acompanhar a disponibilidade dos serviços utilizados pelo sistema.

Entre as integrações consideradas na arquitetura estão:

- API do AgroRisk AI;
- banco de dados Oracle;
- fonte meteorológica Open-Meteo;
- componentes de integração com sensores IoT.

A disponibilidade de cada integração depende do ambiente de execução e da configuração utilizada.

---

## 🔐 9. Boas Práticas de Segurança

O administrador deve:

- não compartilhar credenciais;
- utilizar senhas adequadas;
- conceder somente as permissões necessárias;
- desativar usuários que não necessitem mais de acesso;
- acompanhar os registros de auditoria;
- investigar acessos não autorizados;
- evitar alterações não documentadas na configuração do sistema.

---

## 🧾 10. Rastreabilidade

As informações de auditoria permitem relacionar eventos de utilização do sistema aos usuários e operações correspondentes.

Essa rastreabilidade auxilia na:

- investigação de incidentes;
- análise de acessos;
- auditoria das operações;
- acompanhamento de alterações;
- identificação de eventos de segurança.

---

## 📚 11. Documentação Complementar

Para informações relacionadas às demais funções do sistema, consulte:

- [Manual do Operador](manual_operador.md)
- [Manual do Gestor](manual_gestor.md)
- [Guia Rápido](guia_rapido.md)
- [Autenticação](../autenticação.md)
- [RBAC](../rbac.md)
- [Segurança](../segurança.md)
- [Arquitetura](../arquitetura/arquitetura_geral.md)
- [Evidências de Validação](../evidencias_validacao.md)

---

## ⚠️ Importante

O acesso às funcionalidades administrativas deve ser restrito aos usuários autorizados.

As permissões apresentadas neste manual devem ser interpretadas de acordo com a configuração efetivamente utilizada no ambiente do AgroRisk AI.
