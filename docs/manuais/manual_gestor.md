# Manual do Gestor Agrícola & Seguradora — AgroRisk AI

<p align="center">
  <strong>Guia de Monitoramento Estratégico, Análise Exploratória e Auditoria Atuarial</strong>
</p>

---

## 🎯 Objetivo
Este manual orienta **Gestores de Frotas/Fazendas** e **Analistas de Risco da Seguradora (Sompo)** na tomada de decisões estratégicas de alocação de maquinário, auditoria de sinistros e análise de produtividade.

---

## 📊 1. Painel de Visão Geral do Dataset
Ao selecionar a aba **"Visão Geral"** no menu do Streamlit, o gestor tem acesso aos seguintes indicadores:

1. **Contadores de Frota & Distribuição de Risco**:
   * Total de registros coletados na safra.
   * Proporção percentual de operações em Risco Alto, Médio e Baixo.
2. **Boxplot de Umidade por Nível de Risco**:
   * Identifica a mediana e a dispersão da umidade do solo que desencadeia cada nível de perigo.
3. **Distribuição Cruzada Solo vs. Risco**:
   * Gráfico empilhado mostrando quais tipos de solo (ex: argiloso) mais concentram ocorrências de risco alto, permitindo planejar drenagem prévia.
4. **Dispersão Chuva 72h vs. Distância da Água**:
   * Mapeamento dos pontos críticos da propriedade.

---

## 📈 2. Métricas Técnicas do Modelo (Para Seguradora Sompo)
Na aba **"Métricas do Modelo"**, atuários e analistas podem auditar a confiabilidade do algoritmo preditivo:

* **Acurácia Global no Teste**: `~95.0%` de acerto em conjunto de dados inédito.
* **Validação Cruzada (5-Fold CV)**: Média de `~89.6%` com baixo desvio padrão (`±4.0%`), comprovando que o modelo generaliza de forma estável.
* **Matriz de Confusão**: Permite auditar falsos positivos e falsos negativos por classe.
* **Importância das Variáveis (Feature Importance)**:
  1. `distancia_agua` (distância de rios/lagos)
  2. `umidade_solo` (saturação)
  3. `declividade` e `chuva_72h`

---

## 🛡️ 3. Regulação de Sinistros e Conformidade
Em caso de ocorrência de sinistro (máquina danificada por atolamento):
1. O analista da Sompo consulta o ID da operação registrado no banco de dados Oracle (`ALERTAS` e `SENSORES_OPERACAO`).
2. O sistema fornece o timestamp exato, a recomendação emitida pela IA na hora e os dados dos sensores no momento do cálculo.
3. Isso comprova se as normas de segurança operacional foram cumpridas.
