# AgroRisk AI — Arquitetura de Segurança

## 1. Visão Geral

A camada de segurança do AgroRisk AI é responsável por proteger a API,
controlar o acesso às funcionalidades do sistema, proteger credenciais e
dados sensíveis e registrar eventos relevantes de segurança.

A arquitetura de segurança é composta pelos seguintes mecanismos:

- Authentication
- JWT
- Role-Based Access Control (RBAC)
- Password Security
- Audit Logging
- Data Protection
- Secure Configuration
- Input Validation
- Error Handling

---

## 2. Arquitetura

O fluxo geral de segurança da aplicação é:

User
  ↓
Authentication
  ↓
Authenticated User
  ↓
JWT / Session
  ↓
Authorization (RBAC)
  ↓
Permission Check
  ↓
Protected API Endpoint
  ↓
Application Service

A autenticação identifica o usuário, enquanto o RBAC determina quais
ações esse usuário está autorizado a executar.

---

## 3. Authentication

A autenticação é responsável por verificar a identidade do usuário.

O sistema possui componentes específicos para:

- validação de credenciais;
- gerenciamento de senhas;
- criação de tokens JWT;
- validação de tokens;
- identificação do usuário autenticado.

A implementação final do mecanismo de login através do Streamlit ainda está
sendo definida pela equipe.

> TODO: Documentar a implementação final do login após a definição da
> arquitetura de autenticação do Streamlit.

---

## 4. Authorization

Após a autenticação, o sistema utiliza Role-Based Access Control (RBAC)
para determinar quais ações podem ser executadas pelo usuário.

O acesso às rotas protegidas é controlado através das permissões associadas
ao role do usuário.

---

## 5. Password Security

As senhas são protegidas utilizando bcrypt.

As senhas não devem ser armazenadas em texto plano.

O sistema utiliza:

- bcrypt;
- salt;
- hash de senha;
- verificação através do hash armazenado.

---

## 6. Secrets Management

Informações sensíveis não são armazenadas diretamente no código-fonte.

As principais configurações sensíveis são carregadas através de variáveis
de ambiente e do arquivo `.env`.

Exemplos:

- JWT secret key;
- encryption key;
- Oracle credentials.

O arquivo `.env` não deve ser versionado no Git.

---

## 7. Audit Logging

Eventos relevantes de segurança são registrados através do mecanismo de
auditoria.

Exemplos de eventos:

- TOKEN_INVALIDO
- PERFIL_INVALIDO
- PERMISSAO_NEGADA
- PREVISAO_EXECUTADA

Os logs permitem identificar tentativas de acesso inválidas e ações
importantes realizadas no sistema.

---

## 8. Input Validation

As entradas da API são validadas utilizando Pydantic.

As validações incluem:

- tipos de dados;
- valores mínimos e máximos;
- valores permitidos através de `Literal`;
- campos obrigatórios e opcionais.

Essa validação reduz a possibilidade de dados inválidos chegarem aos
serviços internos da aplicação.

---

## 9. Database Security

As operações com Oracle utilizam queries parametrizadas.

Os valores recebidos da aplicação são enviados através de parâmetros
nomeados, evitando a construção de SQL através de concatenação direta
de strings.

As credenciais do banco são carregadas através das configurações da
aplicação.

---

## 10. Error Handling

Erros internos da aplicação não devem ser expostos diretamente ao cliente.

Detalhes técnicos devem ser registrados nos logs internos, enquanto a API
deve retornar mensagens apropriadas ao usuário.

---

## 11. Status

A infraestrutura principal de segurança foi implementada.

A integração final do sistema de login depende da definição da solução de
autenticação utilizada pelo Streamlit e da estrutura final da tabela de
usuários.
