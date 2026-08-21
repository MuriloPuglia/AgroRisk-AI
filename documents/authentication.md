# AgroRisk AI — Authentication

## 1. Objetivo

A autenticação é responsável por verificar a identidade dos usuários antes
que eles possam acessar funcionalidades protegidas da aplicação.

---

## 2. Authentication Flow

O fluxo esperado de autenticação é:

User
  ↓
Login
  ↓
User lookup
  ↓
Password verification
  ↓
User status verification
  ↓
JWT generation
  ↓
Authenticated session
  ↓
Protected API requests

A implementação final do login através do Streamlit ainda está sendo
definida pela equipe.

---

## 3. Password Verification

As senhas são verificadas utilizando bcrypt.

O sistema não compara a senha em texto plano com uma senha armazenada.

Em vez disso:

1. O usuário fornece sua senha.
2. O sistema recupera o hash armazenado.
3. bcrypt verifica a senha contra o hash.
4. O acesso é permitido somente se a verificação for bem-sucedida.

---

## 4. JWT

O sistema utiliza JSON Web Tokens (JWT) para representar a identidade
do usuário autenticado nas requisições protegidas.

O token é assinado utilizando:

- Algorithm: HS256
- Secret key: carregada através das configurações da aplicação
- Expiração: 30 minutos

A chave secreta não deve ser armazenada no código-fonte.

---

## 5. JWT Payload

O token contém informações necessárias para identificar e autorizar
o usuário.

Exemplo conceitual:

```json
{
    "sub": "15",
    "role": "ANALISTA",
    "iat": "...",
    "exp": "...",
    "type": "access"
}
