# Manual do Usuário — AgroRisk AI

Este manual detalha o funcionamento da interface visual (Dashboard Streamlit) do **AgroRisk AI** e orienta cada perfil de usuário (Persona) sobre como interagir com o sistema para tomar decisões de campo mais seguras e inteligentes.

---

## 👨‍🌾 Persona 1: O Operador de Campo

### Objetivo:
Avaliar as condições ambientais, de solo e de maquinário para obter um **Score de Risco de Atolamento** e recomendação imediata antes de colocar uma máquina pesada em campo.

### Como Operar (Passo a Passo):
1. **Acessar a Página de Previsão de Risco**:
   * No menu lateral esquerdo do Dashboard, clique na aba **"Previsão de Risco"**.
2. **Entrada de Dados (Simulada ou Manual)**:
   * **Simulação de Sensores (IoT)**: Na seção superior, selecione um cenário rápido de simulação se preferir não digitar tudo manualmente. Os cenários são:
     * *Seguro*: Solo seco, sem chuvas recentes, terreno plano e longe de corpos d'água.
     * *Moderado*: Umidade média do solo, declividade leve.
     * *Crítico*: Chuva recente de grande acumulado, solo encharcado, declividade acentuada e proximidade de lagos/rios.
     * *Aleatório*: Simula valores de sensores de forma randômica.
   * **Ajuste Manual**: Você pode refinar as variáveis individualmente utilizando os campos do formulário:
     * *Dados Climáticos*: Temperatura ambiente e chuva acumulada em 72h.
     * *Dados da Gleba (Terreno)*: Umidade do solo (%), declividade (graus) e distância até corpos d'água (metros).
     * *Perfil da Operação*: Tipo do equipamento, peso total (t), tipo do rodado (esteira, pneu comum, pneu largo) e horário de operação.
3. **Executar a Análise**:
   * Clique no botão **"Calcular Risco de Operação"**.
4. **Interpretar o Alerta de Risco**:
   * O AgroRisk AI emitirá uma tela colorida de alerta e o respectivo **Score de Risco (0 a 100)**:
     * 🟢 **RISCO BAIXO (Score 0 a 30)**: Operação segura. Recomendação: *Proceder normalmente com as atividades*.
     * 🟡 **RISCO MÉDIO (Score 31.1 a 70)**: Atenção necessária. Recomendação: *Operar com cuidado. Ajustar rotas para evitar declives e áreas baixas.*
     * 🔴 **RISCO ALTO (Score 71.1 a 100)**: Perigo iminente de atolamento. Recomendação: *ADIAR OPERAÇÃO! Risco crítico de atolamento detectado pelas variáveis de solo e clima.*

---

## 📈 Persona 2: O Gestor Agrícola

### Objetivo:
Monitorar e consolidar o histórico de predições e comportamento ambiental das glebas para coordenar o cronograma de plantio, pulverização e colheita em larga escala.

### Como Operar (Passo a Passo):
1. **Acessar a Página de Visão Geral**:
   * No menu lateral esquerdo, clique na aba **"Visão Geral"**.
2. **Análise de Indicadores de Campo**:
   * **Distribuição de Riscos**: Visualize no gráfico de pizza a proporção das operações que foram seguras, moderadas ou críticas nas últimas semanas.
   * **Correlação Solo vs Clima**: Analise o gráfico de dispersão que relaciona a umidade do solo com a distância de corpos d'água para entender quais quadrantes da fazenda são propensos a encharcamento crônico.
   * **Tabela de Dados Consolidados**: No final da página, acesse a tabela contendo todos os registros de sensores armazenados no banco para auditar operações específicas.

---

## 🛡️ Persona 3: A Seguradora (Sompo Seguros)

### Objetivo:
Auditar a qualidade estatística das predições do modelo de machine learning para precificação justa de prêmios de seguro agrícola e análise de conformidade de sinistros.

### Como Operar (Passo a Passo):
1. **Acessar a Página de Métricas do Modelo**:
   * No menu lateral esquerdo, selecione **"Métricas do Modelo"**.
2. **Avaliação Técnica e Atuarial**:
   * **Acurácia Geral**: Verifique a acurácia global do Random Forest no conjunto de teste (~95%).
   * **Validação Cruzada (Cross-Validation)**: Avalie a estabilidade e generalização do modelo utilizando o score médio da validação cruzada em 5 subconjuntos (~89.6%). Isso garante que o modelo não está sofrendo de *overfitting* (memorização de dados).
   * **Matriz de Confusão**: Visualize graficamente onde ocorrem os falsos positivos ou falsos negativos do classificador, garantindo controle sobre a margem de erro.
   * **Importância das Variáveis (Feature Importance)**: Identifique as variáveis que mais influenciam o atolamento de acordo com o modelo (ex: `distancia_agua`, `umidade_solo` e `declividade`). Esta informação pode ser utilizada diretamente pelos atuários da Sompo para refinar os questionários de avaliação de risco em novas apólices.
3. **Auditoria de Conformidade (Sinistros)**:
   * Ao cruzar os dados de um sinistro reportado pelo segurado com os dados salvos em `ALERTAS` e `SENSORES_OPERACAO` no banco de dados para a data/hora exata do incidente, a seguradora consegue comprovar se o operador ignorou um alerta de **Risco Alto** emitido pelo sistema, auxiliando na regulação justa do sinistro.
