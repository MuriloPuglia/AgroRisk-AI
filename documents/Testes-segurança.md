# AgroRisk AI — Testes de segurança

## 1. Objetivo

Este documento contém os testes utilizados para validar os mecanismos
de autenticação, autorização e proteção da API.

---

## 2. Authentication Tests

### Valid Login

- [ ] Usuário válido consegue realizar login.
- [ ] Senha correta é aceita.
- [ ] Access token é gerado.
- [ ] Token possui expiração.
- [ ] Token contém a identificação do usuário.
- [ ] Token contém o role correto.

### Invalid Login

- [ ] Senha incorreta retorna HTTP 401.
- [ ] Usuário inexistente retorna HTTP 401.
- [ ] Usuário inativo não consegue acessar o sistema.
- [ ] Credenciais inválidas não revelam informações sensíveis.

---

## 3. JWT Tests

- [ ] JWT válido é aceito.
- [ ] JWT expirado é rejeitado.
- [ ] JWT adulterado é rejeitado.
- [ ] JWT assinado com chave incorreta é rejeitado.
- [ ] Token sem `sub` é rejeitado.
- [ ] Token sem `role` é rejeitado.
- [ ] Token com tipo inválido é rejeitado.

---

## 4. RBAC Tests

### Permission Granted

- [ ] Usuário com permissão correta consegue executar a ação.
- [ ] ANALISTA consegue executar somente as ações permitidas.
- [ ] GESTOR consegue executar somente as ações permitidas.
- [ ] ADMIN possui as permissões administrativas definidas.
- [ ] VISITANTE possui somente as permissões definidas.

### Permission Denied

- [ ] Usuário autenticado sem a permissão recebe HTTP 403.
- [ ] Tentativa de acesso negada é registrada na auditoria.
- [ ] Usuário não consegue executar ações de outro role.

---

## 5. API Security Tests

- [ ] Endpoint protegido sem autenticação retorna HTTP 401.
- [ ] Endpoint protegido com token inválido retorna HTTP 401.
- [ ] Endpoint protegido com role sem permissão retorna HTTP 403.
- [ ] Endpoint protegido com role correto funciona normalmente.

---

## 6. Input Validation Tests

- [ ] Valores fora dos limites são rejeitados.
- [ ] Valores inválidos para campos `Literal` são rejeitados.
- [ ] Campos obrigatórios ausentes são rejeitados.
- [ ] Dados inválidos não chegam ao modelo de ML.

---

## 7. Database Security Tests

- [ ] Credenciais do Oracle não estão no código.
- [ ] Credenciais são carregadas através das configurações.
- [ ] Queries utilizam parâmetros.
- [ ] Não existe concatenação direta de input do usuário em SQL.
- [ ] Erros do banco não são expostos diretamente ao cliente.

---

## 8. Audit Tests

- [ ] Token inválido gera evento de auditoria.
- [ ] Perfil inválido gera evento de auditoria.
- [ ] Permissão negada gera evento de auditoria.
- [ ] Previsão executada gera evento de auditoria.

---

## 9. Final Security Checklist

- [ ] Authentication funcionando.
- [ ] JWT funcionando.
- [ ] RBAC funcionando.
- [ ] Password hashing funcionando.
- [ ] Audit funcionando.
- [ ] Secrets protegidos.
- [ ] Input validation funcionando.
- [ ] Erros internos não são expostos.
- [ ] Endpoints protegidos.
- [ ] Testes concluídos.
- [ ] Documentação atualizada.
- [ ] Pull Request revisado.
