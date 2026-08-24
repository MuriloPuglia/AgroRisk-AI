# Caso de Uso 01: Consulta de Risco Operacional pelo Operador de Campo

---

## 📌 Identificação
* **Código**: `UC-01`
* **Nome**: Previsão de Risco de Atolamento Antes da Entrada em Gleba Úmida
* **Ator Principal**: Operador de Campo (Maquinista / Tratorista)
* **Atores Secundários**: Backend FastAPI, Modelo Random Forest, API Open-Meteo, Banco Oracle

---

## 🎯 Objetivo
Permitir que o operador verifique em tempo real as condições físicas e meteorológicas do talhão antes de deslocar uma colheitadeira de 14 toneladas para a lavoura, prevenindo acidentes e perda de equipamento.

---

## 📋 Pré-condições
1. O operador deve estar autenticado no Dashboard Streamlit.
2. A API FastAPI e o modelo ML devem estar ativos.

---

## 🔄 Fluxo Principal (Cenário de Sucesso)

1. **Acesso**: O operador acessa a aba **"Previsão de Risco"** no tablet da cabine.
2. **Localização**: O operador seleciona a cidade da gleba (ex: *Ribeirão Preto / SP*).
3. **Coleta Automática**: O operador clica no botão **"⛅ Clima Real"**. O sistema consulta a API Open-Meteo e preenche a chuva acumulada das últimas 72h (`88.0 mm`) e temperatura (`25.0 °C`).
4. **Leitura IoT**: O operador clica em **"📡 Ler Sensores"**, capturando a umidade do solo medida pelos sensores de campo (`82%`) e a proximidade do corpo d'água (`75 metros`).
5. **Configuração da Máquina**: O operador confirma o equipamento como *Colheitadeira*, tipo de pneu *Padrão* e peso de *14.000 kg*.
6. **Processamento**: O operador clica em **"Calcular Risco"**.
7. **Resultado**: O sistema processa os dados no Random Forest e exibe:
   * **Nível de Risco**: 🔴 **ALTO**
   * **Score de Risco**: `94.2 / 100`
   * **Probabilidades**: Alto: `91.5%`, Médio: `7.0%`, Baixo: `1.5%`
   * **Recomendação**: *"⛔ OPERAÇÃO NÃO RECOMENDADA. Solo saturado e proximidade crítica de corpos d'água. Suspenda as atividades até melhora das condições climáticas."*
8. **Persistência**: A operação e o alerta gerado são salvos automaticamente com um `operacao_id` único no Oracle SQL para fins de rastreabilidade.
9. **Ação**: O operador suspende a entrada no talhão e redireciona a colheita para um talhão de solo arenoso mais elevado.

---

## ⚠️ Fluxos Alternativos e de Exceção

* **Exceção 1A - Queda de Sinal de Internet**:
  * O sistema não consegue acessar a Open-Meteo.
  * O sistema emite um aviso no topo da tela e permite ao operador inserir manualmente os dados estimados de chuva e umidade nos sliders.
* **Exceção 2A - Dados Físicos Inconsistentes**:
  * O operador insere declividade de `60°` (fora dos limites operacionais).
  * O validador rejeita a entrada com alerta visual e solicita correção dos parâmetros.
