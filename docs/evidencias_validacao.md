# Evidências de Validação — Sprint 4

## 1. Objetivo

Registrar as principais validações realizadas no Sprint 4 do AgroRisk AI, cobrindo pipeline de dados, páginas do dashboard, autenticação e documentação.

## 2. Validação do ambiente Python

Foi utilizado ambiente virtual `.venv`.

Dependências principais verificadas com importação bem-sucedida:

- NumPy 2.5.3
- SciPy 1.18.0
- Pandas 3.0.6
- scikit-learn 1.9.1
- Plotly 7.1.0

## 3. Validação do ETL e dados agregados

Comando executado:

```bash
python data/pipeline/etl_agregacao.py
```

Execução concluída com geração dos arquivos:

- `data/agregados/agregados_detalhados.csv`
- `data/agregados/agregados_por_equipamento.csv`
- `data/agregados/agregados_por_tipo_solo.csv`
- `data/agregados/agregados_por_faixa_score.csv`

A consolidação por equipamento resultou em 300 operações:

| Equipamento | Operações | Score médio | Operações em faixa crítica |
|---|---:|---:|---:|
| Colheitadeira | 114 | 53,68 | 42 |
| Pulverizador | 85 | 50,23 | 25 |
| Trator | 101 | 50,54 | 32 |

## 4. Validação das páginas do dashboard

### 4.1 Tendências por Equipamento e Frota

Arquivo:

`dashboard/pages/relatorios_equipamento.py`

Validações realizadas:

- página carregada no Streamlit;
- filtros de equipamento e faixa de risco disponíveis;
- indicadores de total de operações, alertas críticos e score médio apresentados;
- gráfico de risco por equipamento apresentado;
- distribuição por faixa de risco apresentada;
- ranking de cenários de maior risco apresentado;
- dados carregados a partir dos agregados reais do projeto.

Indicadores observados no dashboard:

- Total de operações: 300
- Alertas críticos: 99
- Score médio: 51,6
- Equipamento com maior score médio: Colheitadeira

### 4.2 Risco por Região e Gleba

Arquivo:

`dashboard/pages/tendencias_regiao.py`

A página foi carregada e validada no Streamlit.

Durante a validação foi identificado que os dados históricos atualmente utilizados pelo dashboard não possuem, nas tabelas/CSVs de origem, preenchimento histórico confiável de cidade, gleba e região para as 300 operações. Por isso, a página sinaliza a ausência desse dado em vez de atribuir localidades artificialmente.

Essa decisão mantém a rastreabilidade dos dados e evita a criação de informações geográficas que não estão presentes na base histórica.

### 4.3 Alertas Preventivos e Recomendações

Arquivo:

`dashboard/pages/alertas_recomendacoes.py`

A página foi carregada e validada no Streamlit.

Foram apresentados 20 alertas de maior criticidade, com:

- equipamento;
- operação/identificação disponível;
- score;
- nível de risco;
- recomendação operacional.

Na carga histórica validada, os alertas apresentados possuíam score médio de aproximadamente 95,1 e maior score de 96,9.

As regras documentadas para recomendação são:

- ALTO (>70): Suspender operação
- MÉDIO (31–70): Proceder com cautela + ajuste de rota
- BAIXO (≤30): Operação normal

## 5. Validação da autenticação

O dashboard apresentou controle de acesso por autenticação.

Foi realizada configuração local de `dashboard/config_auth.yaml` a partir do arquivo de exemplo e validado o acesso com usuário configurado para o ambiente de demonstração.

O login no dashboard foi concluído com sucesso.

## 6. Validação sintática das páginas

Foi executado `py_compile` nos arquivos criados/alterados das páginas do dashboard:

- `dashboard/pages/relatorios_equipamento.py`
- `dashboard/pages/tendencias_regiao.py`
- `dashboard/pages/alertas_recomendacoes.py`

Os três arquivos foram compilados sem erro de sintaxe.

## 7. Validação da documentação

A pasta `docs/manuais/` contém os seguintes documentos:

- `guia_rapido.md`
- `manual_admin.md`
- `manual_gestor.md`
- `manual_operador.md`
- `manual_usuario.md`

Também foram consolidados no repositório:

- README final do Sprint 4;
- documentação da arquitetura;
- `docs/arquitetura/diagrama_final.mmd`;
- `docs/arquitetura/diagrama_final.png`.

## 8. Observações

Os resultados acima representam as validações efetivamente realizadas durante a implementação do Sprint 4.

Métricas finais do modelo (accuracy, recall da classe ALTO, F1, ROC AUC e MCC) não são reproduzidas neste documento porque os valores finais oficiais da etapa de modelagem não foram localizados nos artefatos analisados. Esses valores devem ser preenchidos a partir dos resultados oficiais da etapa de modelagem, sem estimativas.

Da mesma forma, a ausência de dados históricos de região/cidade/gleba foi mantida explícita no dashboard, sem criação de dados fictícios.

## 9. Status da validação

- [x] Ambiente Python validado
- [x] ETL executado
- [x] Arquivos agregados gerados
- [x] Dashboard de equipamentos validado
- [x] Dashboard de região validado com tratamento transparente da ausência de dados históricos
- [x] Dashboard de alertas validado
- [x] Autenticação validada
- [x] Sintaxe das páginas validada
- [x] Manuais presentes
- [x] README do Sprint 4 consolidado
- [x] Diagrama final em Mermaid presente
- [x] Diagrama final em PNG presente
- [ ] Métricas finais oficiais do modelo preenchidas
- [ ] Link final do vídeo preenchido
## Reconhecimento de alertas pelo gestor

Testes automatizados de endpoints, RBAC e persistencia estao em `tests/test_backend.py` e `tests/test_seguranca.py`. A gravacao requer Oracle com `sql/07_migracao_reconhecimento_alertas.sql` aplicada. O fluxo visual de login Gestor, clique, atualizacao da pagina e exibicao do estado requer validacao manual no Streamlit conectado a API e ao Oracle; nao deve ser declarado como validado visualmente ate essa execucao.
