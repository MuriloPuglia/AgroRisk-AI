# Manual do Operador de Campo — AgroRisk AI

<p align="center">
  <strong>Guia Prático de Operação para Condutores de Maquinários Agrícolas</strong>
</p>

---

## 🎯 Objetivo

Este manual orienta o **Operador de Campo** sobre como utilizar a interface do **AgroRisk AI** para consultar previsões e classificações de risco operacional antes ou durante uma atividade agrícola.

O sistema apresenta um score de risco que auxilia na identificação de situações de maior criticidade relacionadas às condições da operação.

---

## 🚜 1. Acessando o Sistema

1. Abra o navegador e acesse a aplicação AgroRisk AI.
2. Faça login utilizando suas credenciais.
3. Após a autenticação, utilize o menu lateral para acessar as funcionalidades disponíveis para o seu perfil.
4. Para realizar uma previsão, selecione a opção **Previsão de Risco**, quando disponível.

O acesso às funcionalidades depende do perfil de usuário configurado no sistema.

---

## 📋 2. Informações Utilizadas na Previsão

A previsão de risco utiliza informações relacionadas às condições da operação e do equipamento.

Entre as variáveis consideradas pelo sistema estão:

- equipamento;
- chuva acumulada em 72 horas;
- umidade do solo;
- declividade;
- distância da água;
- temperatura;
- tipo de solo;
- tipo de pneu;
- peso do equipamento;
- horário da operação;
- histórico de atolamentos.

Os dados devem ser preenchidos ou disponibilizados conforme os recursos existentes no ambiente de execução.

---

## 🚜 3. Equipamentos

Os tipos de equipamento considerados pelo AgroRisk AI são:

- **Trator**
- **Colheitadeira**
- **Pulverizador**

O operador deve conferir se o equipamento selecionado corresponde à máquina utilizada na operação.

---

## 🌱 4. Condições da Operação

As informações relacionadas ao solo, equipamento e condições ambientais devem representar, tanto quanto possível, a situação real da operação.

Entre os dados utilizados estão:

### Tipo de solo

- Argiloso
- Franco
- Arenoso

### Tipo de pneu

- Padrão
- Esteira
- Alta Flutuação

### Condições ambientais

- Chuva acumulada em 72 horas;
- Umidade do solo;
- Temperatura;
- Declividade;
- Distância da água.

Informações incorretas podem alterar o resultado apresentado pelo sistema.

---

## 📊 5. Calculando e Interpretando o Risco

Após o preenchimento das informações necessárias, utilize a funcionalidade de previsão disponível no dashboard.

O sistema apresenta um **score de risco** e sua respectiva classificação.

### Classificação

| Classificação | Faixa de Score | Recomendação |
|---|---:|---|
| 🟢 **BAIXO** | ≤ 30 | Operação normal |
| 🟡 **MÉDIO** | 31–70 | Proceder com cautela + ajuste de rota |
| 🔴 **ALTO** | > 70 | Suspender operação |

### BAIXO

Score igual ou inferior a 30.

A classificação corresponde a uma situação de menor criticidade segundo os critérios utilizados pelo sistema.

### MÉDIO

Score entre 31 e 70.

A recomendação associada é:

**Proceder com cautela + ajuste de rota.**

### ALTO

Score superior a 70.

A recomendação associada é:

**Suspender operação.**

Em uma situação classificada como ALTO, o operador deve seguir os procedimentos definidos pela gestão responsável pela operação.

---

## 🚨 6. Alertas Preventivos

As classificações de risco também são utilizadas pelo sistema para gerar recomendações preventivas.

Os critérios são:

- **ALTO:** score > 70 → Suspender operação
- **MÉDIO:** score 31–70 → Proceder com cautela + ajuste de rota
- **BAIXO:** score ≤ 30 → Operação normal

O operador deve considerar a classificação apresentada juntamente com as condições reais encontradas no campo e seguir os procedimentos operacionais estabelecidos pela gestão.

---

## 🔎 7. O que Fazer em Caso de Risco ALTO

Quando o sistema apresentar **ALTO risco**:

1. Não iniciar ou interromper a operação conforme os procedimentos da gestão.
2. Conferir as informações utilizadas na análise.
3. Comunicar o responsável pela operação.
4. Aguardar a orientação do gestor antes de prosseguir.

O sistema é uma ferramenta de apoio à prevenção e não substitui os procedimentos de segurança definidos para a operação.

---

## ❓ 8. Perguntas Frequentes

### O que significa um score alto?

Significa que a operação foi classificada em uma faixa de maior risco segundo os critérios utilizados pelo AgroRisk AI.

### O que fazer quando o sistema apresentar MÉDIO?

A recomendação é:

**Proceder com cautela + ajuste de rota.**

O operador deve seguir também as orientações da gestão responsável.

### O que fazer quando o sistema apresentar ALTO?

A recomendação do sistema é:

**Suspender operação.**

O operador deve comunicar o gestor responsável e seguir os procedimentos definidos para a situação.

### Posso ignorar o alerta se as condições parecerem normais?

O alerta deve ser considerado na tomada de decisão operacional. Caso exista divergência entre os dados informados e as condições observadas, comunique o responsável e confira as informações utilizadas na previsão.

---

## ⚠️ 9. Importante

O AgroRisk AI é uma ferramenta de apoio à prevenção de riscos operacionais.

A qualidade da análise depende dos dados fornecidos ao sistema.

O operador deve:

- informar corretamente os dados disponíveis;
- conferir o equipamento selecionado;
- considerar a classificação apresentada;
- comunicar situações de risco ao responsável;
- seguir os procedimentos de segurança da operação.

Nenhuma informação deve ser inventada ou atribuída ao equipamento sem confirmação.

---

## 📚 10. Documentação Complementar

Para outras funcionalidades do sistema, consulte:

- [Manual do Gestor](manual_gestor.md)
- [Manual do Administrador](manual_admin.md)
- [Guia Rápido](guia_rapido.md)
