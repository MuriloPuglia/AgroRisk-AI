# Manual do Gestor Agrícola & Seguradora — AgroRisk AI

<p align="center">
  <strong>Guia de Monitoramento Estratégico, Análise de Risco e Acompanhamento da Frota</strong>
</p>

---

## 🎯 Objetivo

Este manual orienta **Gestores de Frotas/Fazendas** e **Analistas de Risco da Seguradora (Sompo)** na utilização do dashboard AgroRisk AI para acompanhamento de risco operacional, análise da frota, tendências e alertas preventivos.

---

## 📊 1. Painel de Visão Geral

Ao acessar o dashboard pelo Streamlit, o gestor pode consultar os indicadores gerais disponíveis na aplicação.

Entre as informações apresentadas estão:

- quantidade de operações analisadas;
- distribuição dos níveis de risco;
- informações relacionadas aos equipamentos;
- indicadores de risco operacional;
- informações utilizadas pelo modelo de previsão.

Os indicadores devem ser interpretados de acordo com os dados disponíveis no ambiente da aplicação.

---

## 📈 2. Tendências por Equipamento e Frota

Na página:

**📊 Tendências por Equipamento e Frota**

o gestor pode analisar o comportamento do risco por tipo de equipamento.

### Filtros

A página permite selecionar:

- tipo de equipamento;
- faixa de risco;
- período, quando houver informação temporal disponível na fonte de dados.

Os tipos de equipamento considerados são:

- Trator;
- Colheitadeira;
- Pulverizador.

### Indicadores principais

A página apresenta indicadores de:

- total de operações;
- alertas críticos;
- score médio;
- equipamento com maior criticidade no conjunto analisado.

### Gráfico de Score Médio

O gráfico apresenta o score médio de risco por equipamento.

A interpretação das faixas segue:

| Score | Nível | Interpretação |
|---:|---|---|
| 0–30 | BAIXO | Operação normal |
| 31–70 | MÉDIO | Proceder com cautela + ajuste de rota |
| >70 | ALTO | Suspender operação |

### Distribuição dos níveis de risco

O gráfico de distribuição apresenta a proporção das operações classificadas em:

- BAIXO;
- MÉDIO;
- ALTO.

### Ranking de equipamentos

A página também apresenta o ranking dos equipamentos com maior concentração de situações de risco ALTO.

Esse recurso permite ao gestor direcionar a análise para os equipamentos que apresentam maior criticidade no conjunto de dados analisado.

---

## 🗺️ 3. Risco por Região e Gleba

Na página:

**🗺️ Risco por Região e Gleba**

o objetivo é analisar o risco considerando informações geográficas quando essas informações estiverem disponíveis na fonte de dados.

### Filtros

A página possui filtros relacionados a:

- estado;
- cidade;
- tipo de solo.

### Visualização por região

Quando existem dados geográficos disponíveis, a aplicação pode apresentar os níveis de risco por região utilizando a classificação:

- 🟢 BAIXO — até 30;
- 🟡 MÉDIO — de 31 a 70;
- 🔴 ALTO — acima de 70.

### Dados históricos

A base histórica atualmente utilizada pelo dashboard pode não possuir cidade ou gleba associada a todos os registros.

Nessa situação, a aplicação apresenta a limitação de disponibilidade dos dados em vez de atribuir uma localização que não esteja presente na fonte original.

Os dados geográficos devem ser interpretados somente quando estiverem efetivamente disponíveis.

---

## 🚨 4. Alertas Preventivos e Recomendações

Na página:

**🚨 Alertas Preventivos e Recomendações**

o gestor pode consultar as situações classificadas como de maior criticidade.

A página apresenta os alertas ALTO disponíveis no conjunto de dados analisado, juntamente com informações como:

- equipamento;
- identificação da operação;
- score;
- nível de risco;
- localização, quando disponível;
- recomendação preventiva.

### Visto pelo gestor

Somente o perfil GESTOR pode reconhecer um alerta. O sistema registra o usuário autenticado e a data/hora fornecida pelo Oracle, vinculados ao `ID_ALERTA` real. A persistência depende da API conectada ao Oracle. No modo offline, os alertas locais ficam disponíveis somente para consulta e a ação de reconhecimento fica indisponível.

### Critérios de recomendação

| Nível | Score | Recomendação |
|---|---:|---|
| ALTO | >70 | Suspender operação |
| MÉDIO | 31–70 | Proceder com cautela + ajuste de rota |
| BAIXO | ≤30 | Operação normal |

Esses critérios devem ser utilizados como referência para a interpretação do score apresentado pelo sistema.

---

## 📤 5. Exportação de Alertas

A página de alertas disponibiliza recursos de exportação para facilitar o acompanhamento das informações.

O gestor pode utilizar a exportação disponível na própria interface para registrar ou compartilhar os dados apresentados.

A disponibilidade de cada formato deve ser considerada conforme a versão executada do dashboard.

---

## 🔎 6. Interpretação dos Scores

O score representa o nível de risco operacional calculado pelo sistema.

A classificação utilizada no dashboard é:

- **BAIXO:** score ≤ 30;
- **MÉDIO:** score entre 31 e 70;
- **ALTO:** score > 70.

O score deve ser analisado em conjunto com as demais informações disponíveis, como equipamento, condições do solo e variáveis ambientais.

---

## 🛡️ 7. Acompanhamento de Risco

O dashboard deve ser utilizado como ferramenta de apoio ao acompanhamento preventivo.

Ao identificar uma situação classificada como ALTO, o gestor deve consultar as informações associadas à operação e avaliar a recomendação apresentada pelo sistema.

As informações apresentadas dependem da disponibilidade e qualidade dos dados utilizados na análise.

---

## 📌 8. Observações sobre os Dados

O AgroRisk AI utiliza dados provenientes das fontes disponibilizadas pelo projeto.

Quando determinada informação não estiver presente na fonte histórica, ela não deve ser interpretada como existente.

Em especial, informações de cidade, região ou gleba devem ser consideradas somente quando estiverem disponíveis nos dados utilizados pela aplicação.

---

## 📊 9. Métricas do Modelo

As métricas finais do modelo devem ser consultadas na documentação oficial do modelo e no README do projeto.

Os valores apresentados nesta documentação devem corresponder aos resultados finais validados pela equipe responsável pelo modelo.

> **Observação:** os valores finais de acurácia, recall da classe ALTO, F1 e MCC serão apresentados somente após a consolidação das métricas oficiais do modelo.

---

## 📚 10. Documentação Complementar

Para informações adicionais, consulte:

- [Manual do Operador](manual_operador.md)
- [Manual do Administrador](manual_admin.md)
- [Guia Rápido](guia_rapido.md)
- [Modelo e Justificativa](../modelo_justificativa.md)
- [Arquitetura](../arquitetura/arquitetura_geral.md)
- [Evidências de Validação](../evidencias_validacao.md)

---

## ⚠️ Importante

O dashboard é uma ferramenta de apoio à análise e prevenção de riscos operacionais.

As recomendações apresentadas devem ser interpretadas considerando os dados disponíveis, o contexto da operação e os procedimentos definidos pelo gestor responsável.
