# Roteiro do Vídeo — AgroRisk AI
## Challenge FIAP/Sompo 2026 — Sprint 4

**Duração máxima:** 5 minutos

| Tempo | Cena | O que mostrar | O que falar |
|---|---|---|---|
| 0:00–0:30 | Abertura | Tela de abertura do AgroRisk AI, logos FIAP/Sompo e nomes da equipe. | Apresentar o grupo e a solução desenvolvida para o Challenge FIAP/Sompo 2026. Explicar em uma frase o objetivo: apoiar a prevenção de riscos operacionais relacionados a máquinas agrícolas. |
| 0:30–1:15 | Problema | Tela ou material visual contextualizando o risco de atolamento de máquinas agrícolas e seus impactos operacionais. | Explicar o problema que a solução busca tratar e a importância de identificar situações de risco antes da ocorrência. |
| 1:15–2:00 | Arquitetura | Mostrar `docs/arquitetura/diagrama_final.png` e, se necessário, destacar as cinco camadas. | Explicar o fluxo em cinco camadas: apresentação; API e segurança; serviços; integração; dados. Mostrar a relação entre Streamlit, FastAPI, JWT/RBAC, Random Forest, sensores IoT, Open-Meteo, validadores e persistência/dados. |
| 2:00–3:30 | Demonstração funcional | Executar o dashboard: login → páginas do dashboard → relatório por equipamento → tendências por região → alertas e recomendações → exportação, quando validada. | Demonstrar o fluxo real do sistema. Mostrar como os dados chegam ao painel, como o score é apresentado e como os níveis de risco geram recomendações preventivas. Usar somente dados e funcionalidades efetivamente disponíveis no ambiente final. |
| 3:30–4:30 | Modelo e métricas | Mostrar a página/prints de métricas do modelo e a matriz de confusão. | Apresentar as métricas oficiais do modelo Random Forest. Inserir somente os valores finais fornecidos pela etapa de modelagem: acurácia, recall da classe ALTO, F1 e MCC. |
| 4:30–5:00 | Encerramento | Mostrar telas finais, equipe e repositório GitHub. | Retomar o objetivo da solução, destacar a integração entre dados, modelo, score, risco, recomendação e dashboard, e encerrar a apresentação. |

## Ordem da demonstração

1. Realizar login no dashboard.
2. Apresentar a visão inicial.
3. Abrir **Tendências por Equipamento e Frota**.
4. Mostrar os KPIs, gráficos e ranking disponíveis.
5. Abrir **Risco por Região e Gleba**.
6. Explicar que dados geográficos históricos devem ser mostrados somente quando estiverem disponíveis na fonte.
7. Abrir **Alertas Preventivos e Recomendações**.
8. Mostrar os critérios:
   - **ALTO:** score > 70 → Suspender operação.
   - **MÉDIO:** score 31–70 → Proceder com cautela + ajuste de rota.
   - **BAIXO:** score ≤ 30 → Operação normal.
9. Demonstrar as funcionalidades de exportação e de “Visto pelo gestor” somente após validação final dessas ações.
10. Encerrar com as métricas oficiais e o fluxo ponta a ponta.

## Observações para gravação

- Não inventar métricas ou dados de demonstração.
- Não apresentar como funcional uma ação que ainda não tenha sido testada.
- Caso alguma informação geográfica não esteja disponível nos dados históricos, explicar essa limitação em vez de atribuir uma localização artificial.
- Substituir os campos de métricas pelos números oficiais antes da gravação final.
- O link do vídeo deve ser incluído posteriormente no `README.md` após a publicação no YouTube como vídeo não listado.
