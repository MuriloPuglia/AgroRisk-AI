# Fluxo de Dados — AgroRisk AI

Este documento detalha o ciclo de vida dos dados dentro do ecossistema do **AgroRisk AI** na **Sprint 3**, descrevendo detalhadamente os processos de ingestão, validação, inferência e persistência das variáveis do projeto.

---

## 1. Origem e Estrutura dos Dados

O sistema consome dados gerados por simuladores IoT de telemetria das máquinas e sensores de campo, combinados com requisições climáticas automáticas (através da API Open-Meteo).

### Variáveis de Entrada (Features do Modelo):
As 11 variáveis de entrada fundamentais que alimentam nosso modelo preditivo são:

| Variável | Tipo | Descrição | Exemplo |
| :--- | :--- | :--- | :--- |
| `chuva_72h` | Numérico (int) | Acumulado de chuva em mm nas últimas 72 horas | `35` |
| `umidade_solo` | Numérico (int) | Percentual de umidade do solo (0 a 100%) | `65` |
| `declividade` | Numérico (int) | Inclinação do terreno em graus | `8` |
| `distancia_agua` | Numérico (int) | Distância em metros até o corpo d'água mais próximo | `150` |
| `temperatura` | Numérico (int) | Temperatura ambiente em °C | `28` |
| `tipo_solo` | Categórico (str) | Textura/Composição do solo | `'argiloso'`, `'arenoso'`, `'misto'` |
| `tipo_pneu` | Categórico (str) | Tipo de pneu/rodado do equipamento | `'comum'`, `'largo'`, `'esteira'` |
| `peso_equipamento` | Numérico (float) | Peso operacional do maquinário em toneladas | `14.5` |
| `hora_operacao` | Numérico (int) | Hora do dia programada para a operação (0 a 23h) | `14` |
| `historico_atolamentos` | Numérico (int) | Quantidade de atolamentos anteriores registrados na gleba | `2` |
| `equipamento` | Categórico (str) | Tipo de equipamento sendo utilizado | `'trator'`, `'colheitadeira'`, `'pulverizador'` |

---

## 2. Processo de Validação e Consistência (Integrante 3 e 4)

Antes de enviar as informações para o modelo preditivo ou banco de dados, os dados de telemetria passam por um pipeline de validação estrutural no backend (FastAPI):

```
[Simulador IoT] ────► [Schema Pydantic] ────► [Sanitização e Regras de Negócio] ────► [Sucesso / Erro]
```

1. **Validação Estrutural (Pydantic)**: Garante que os tipos de dados estão corretos (ex: `umidade_solo` deve ser um inteiro, `peso_equipamento` um float positivo).
2. **Sanitização**: Filtra strings para evitar injeções de scripts e formata variáveis categóricas para caracteres minúsculos (padronização).
3. **Regras de Negócio**:
   * O valor de `umidade_solo` deve estar entre `0` e `100`.
   * A `declividade` deve estar entre `0` e `45` graus (limites físicos operacionais).
   * Caso alguma restrição falhe, o backend rejeita a requisição e retorna um erro HTTP 400 descritivo.

---

## 3. Pipeline de Machine Learning e Cálculo do Score

Após a validação, os dados são passados para o submódulo de Inteligência Artificial para inferência em tempo real:

```
[Dados Validados]
      │
      ▼
[Label Encoding] ──────────► Transforma variáveis categóricas em numéricas (LabelEncoder)
      │
      ▼
[Standard Scaling] ────────► Normaliza os dados numéricos utilizando a média/desvio do dataset de treino
      │
      ▼
[Inferencia Random Forest] ─► Executa a classificação multiclasse retornando probabilidades
      │
      ▼
[Cálculo do Score de Risco] ─► Combina probabilidades das classes com pesos matemáticos
```

### O Algoritmo de Score Ponderado:
O modelo Random Forest classifica o risco em três níveis (`BAIXO`, `MEDIO`, `ALTO`), retornando um vetor de probabilidades (soma igual a 100%). Para fornecer um indicador contínuo e sensível para seguradoras e gestores, desenvolvemos o **Score AgroRisk de Risco (0 a 100)** usando uma ponderação linear:

$$\text{Score} = (P_{\text{BAIXO}} \times 0) + (P_{\text{MEDIO}} \times 0.5) + (P_{\text{ALTO}} \times 1.0)$$

* **Exemplo**: Se o modelo prevê `10% de probabilidade de Risco Baixo`, `60% de Risco Médio` e `30% de Risco Alto`, o Score gerado será:
  $$\text{Score} = (10\% \times 0) + (60\% \times 50) + (30\% \times 100) = 0 + 30 + 30 = 60.0$$
* Esse Score contínuo permite identificar se uma gleba classificada como "Médio" está mais próxima de se tornar "Alto" risco ou "Baixo" risco, gerando maior precisão analítica.

---

## 4. Estrutura de Persistência (Integrante 2)

Após o cálculo do risco e geração do Score, o backend cria um fluxo de persistência assíncrono para gravar os dados de entrada e saída no banco de dados **Oracle SQL** corporativo:

```mermaid
erDiagram
    SENSORES_OPERACAO ||--|| ALERTAS : "gera"
    SENSORES_OPERACAO }|--|| RISCO_OPERACIONAL : "agrega"

    SENSORES_OPERACAO {
        NUMBER id_operacao PK
        TIMESTAMP data_hora
        NUMBER chuva_72h
        NUMBER umidade_solo
        NUMBER declividade
        NUMBER distancia_agua
        NUMBER temperatura
        VARCHAR2 tipo_solo
        VARCHAR2 tipo_pneu
        NUMBER peso_equipamento
        NUMBER hora_operacao
        NUMBER historico_atolamentos
        VARCHAR2 equipamento
    }

    ALERTAS {
        NUMBER id_alerta PK
        NUMBER id_operacao FK
        NUMBER score_risco
        VARCHAR2 nivel_risco
        VARCHAR2 recomendacao
        NUMBER prob_baixo
        NUMBER prob_medio
        NUMBER prob_alto
    }

    RISCO_OPERACIONAL {
        NUMBER id_consolidado PK
        VARCHAR2 equipamento
        NUMBER media_score
        NUMBER total_alertas_altos
        TIMESTAMP ultima_atualizacao
    }
```

* **Rastreabilidade**: Ao isolar o input do sensor na tabela `SENSORES_OPERACAO` e os resultados analíticos em `ALERTAS`, o sistema garante conformidade regulatória e auditoria perfeita para fins de sinistralidade de seguro.
* **Integridade**: A tabela `RISCO_OPERACIONAL` funciona como um agregador estatístico em tempo real, permitindo ao dashboard Streamlit realizar consultas rápidas e performáticas sem precisar varrer milhões de registros históricos.
