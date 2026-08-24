# Caso de Uso 02: Análise Exploratória e Auditoria pela Gestão Agrícola e Seguradora

---

## 📌 Identificação
* **Código**: `UC-02`
* **Nome**: Monitoramento de Frota e Auditoria Estatística da Safra
* **Ator Principal**: Gestor Agrícola / Analista Atuarial da Sompo Seguros
* **Atores Secundários**: Dashboard Streamlit, Tabela de Dados Agregados

---

## 🎯 Objetivo
Permitir que o gestor de operações agrícolas e os peritos da seguradora Sompo avaliem o histórico consolidado de predições, identifiquem correlações críticas de solo/clima e auditem a conformidade de rotas executadas na safra.

---

## 🔄 Fluxo Principal (Cenário de Sucesso)

1. **Acesso**: O gestor faz login no sistema com perfil `gestor` ou `analista` e seleciona a página **"Visão Geral"**.
2. **Análise de Distribuição**: O painel exibe a volumetria total de operações e a proporção de alertas (ex: `33% Alto`, `34% Médio`, `33% Baixo`).
3. **Identificação de Fatores Críticos**:
   * O analista inspeciona o gráfico de dispersão *Chuva 72h vs. Distância da Água*.
   * O gráfico evidencia que operações com distância inferior a 100m da água após chuvas acima de 60mm concentram 100% dos riscos graves.
4. **Consulta às Métricas do Modelo**:
   * O analista da Sompo acessa a página **"Métricas do Modelo"**.
   * Verifica a acurácia de teste (`~95%`) e o resultado por fold da validação cruzada.
   * Confirma a importância das variáveis para calibração das apólices de seguro agrícola.
5. **Auditoria de Sinistro**:
   * Em caso de um sinistro registrado em 14/01/2024 às 15:30 envolvendo uma colheitadeira, o analista abre a página **"Histórico"** (`dashboard/pages/historico.py`).
   * Aplica o filtro pela data e pelo equipamento.
   * O sistema exibe o registro com status `ALTO`, comprovando que o operador havia sido notificado para suspender as atividades antes do início do trajeto.
6. **Exportação**: O gestor exporta o relatório em formato CSV para anexar ao laudo atuarial.
