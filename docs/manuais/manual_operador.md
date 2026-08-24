# Manual do Operador de Campo — AgroRisk AI

<p align="center">
  <strong>Guia Prático de Operação para Condutores de Maquinários Agrícolas</strong>
</p>

---

## 🎯 Objetivo
Este manual orienta o **Operador de Campo** sobre como utilizar a interface do **AgroRisk AI** antes de iniciar qualquer atividade agrícola (plantio, pulverização ou colheita) com máquinas pesadas, evitando atolamentos e acidentes.

---

## 🚜 Passo a Passo da Rotina Diária

### 1. Acessando o Sistema
1. Abra o navegador no tablet ou smartphone de bordo e acesse: `http://localhost:8501`.
2. Faça login com suas credenciais de operador (usuário e senha fornecidos pela gestão).
3. No menu lateral à esquerda, selecione **"Previsão de Risco"**.

---

### 2. Escolhendo a Gleba e Obtendo Dados Climáticos Reais
Para economizar tempo e garantir precisão:
1. No topo da tela, no painel **"Sensores IoT"**, selecione a **Cidade da Gleba** onde a operação ocorrerá (ex: *Ribeirão Preto / SP*, *Sorriso / MT*, etc.).
2. Clique no botão azul **"⛅ Clima Real"**. O sistema consultará automaticamente a API meteorológica Open-Meteo e preencherá os campos de **Chuva acumulada (72h)** e **Temperatura**.
3. Se a gleba possuir sensores de solo IoT conectados, clique em **"📡 Ler sensores"** para capturar a umidade instantânea e a declividade.

---

### 3. Preenchendo os Dados do Maquinário
No formulário abaixo, confirme ou ajuste:
* **Equipamento**: Trator, Colheitadeira ou Pulverizador.
* **Tipo de solo**: Argiloso (terra vermelha/pesada), Franco (misto) ou Arenoso.
* **Tipo de pneu**: Padrão, Esteira ou Alta Flutuação.
* **Distância da água**: Distância aproximada em metros até o córrego, lagoa ou represa mais próxima.
* **Peso do equipamento**: Peso total estimado da máquina (kg).

---

### 4. Calculando o Risco
Clique no botão principal **"Calcular Risco"**.

O sistema exibirá instantaneamente o resultado na coluna da direita:

| Classificação | Faixa de Score | Sinalização | Ação Obrigatória do Operador |
| :--- | :---: | :---: | :--- |
| **🟢 BAIXO RISCO** | 0 a 30 | Alerta Verde | **Liberado.** Proceder normalmente com a operação. |
| **🟡 MÉDIO RISCO** | 31 a 70 | Alerta Amarelo | **Atenção.** Reduzir velocidade, evitar aproximação de margens e preferir rodados de esteira. |
| **🔴 ALTO RISCO** | 71 a 100 | Alerta Vermelho | **OPERAÇÃO SUSPENSA.** Não entrar na área. Comunicar o gestor imediatamente. |

---

## ❓ Perguntas Frequentes do Operador

* **O que fazer se a internet do campo cair?**  
  O sistema funciona em modo offline com simulação e formulário manual no tablet de bordo.
* **E se o solo parecer seco na superfície mas o sistema der Risco Alto?**  
  Respeite o alerta do AgroRisk AI! O modelo cruza a chuva acumulada de 72h e a proximidade de corpos d'água, prevendo bolsões de saturação profunda onde máquinas pesadas afundam repentinamente.
