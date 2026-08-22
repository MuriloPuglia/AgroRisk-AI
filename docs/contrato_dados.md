# Contrato de dados — camada de integração

Este documento define **como os dados chegam** ao AgroRisk AI e **em que
formato** alimentam o modelo preditivo. É o contrato entre a Pessoa 3
(integração), a Pessoa 1 (backend) e a Pessoa 2 (engenharia de dados).

## 1. Por que existe um contrato

O Random Forest foi treinado com 11 colunas de `data/dataset_agrorisk.csv`.
Se a Open-Meteo, o simulador IoT ou o formulário do dashboard usarem nomes
ou unidades diferentes, o score fica errado sem o código “quebrar”.

Toda fonte precisa desembarcar no schema abaixo **antes** de chamar o
backend ou o modelo.

## 2. Payload canônico (entrada do modelo)

| Campo | Tipo | Unidade | Origem típica | Faixa física | Faixa de treino |
|---|---|---|---|---|---|
| `chuva_72h` | float | mm | Open-Meteo (API) ou simulador | 0–200 | 0–100 |
| `umidade_solo` | float | % | sensor IoT | 0–100 | 0–100 |
| `declividade` | float | graus | inclinômetro IoT | 0–30 | 0–20 |
| `distancia_agua` | float | m | GPS | 1–2000 | 5–1000 |
| `temperatura` | float | °C | Open-Meteo ou IoT | 0–45 | 24–36 |
| `tipo_solo` | enum | — | cadastro da gleba | `argiloso`, `franco`, `arenoso` | idem |
| `tipo_pneu` | enum | — | telemetria / cadastro | `padrao`, `esteira`, `alta_flutuacao` | idem |
| `peso_equipamento` | int | kg | telemetria | 5000–15000 | ~7000–14918 |
| `hora_operacao` | int | h | relógio da operação | 6–18 | 8–16 |
| `historico_atolamentos` | int | ocorrências | cadastro da gleba | 0–20 | 0–6 |
| `equipamento` | enum | — | cadastro / telemetria | `Trator`, `Colheitadeira`, `Pulverizador` | idem |

Metadados (não entram no scaler, mas viajam com o payload):

| Campo | Valores | Uso |
|---|---|---|
| `fonte_dados` | `MANUAL`, `IOT`, `API` | coluna `SENSORES_OPERACAO.FONTE_DADOS` |
| `timestamp` | string | rastreio da leitura |
| `latitude` / `longitude` | float | gleba consultada |

Valor de `fonte_dados` neste sprint:

- `IOT` — operação 100% simulada
- `API` — clima veio da Open-Meteo (demais campos continuam IoT/cadastro)
- `MANUAL` — preenchimento direto no formulário, sem coletor

## 3. Como cada fonte chega

```text
                    ┌─────────────────────────┐
  Open-Meteo        │ chuva_72h, temperatura  │
  (API real)        └───────────┬─────────────┘
                                │
  Simulador IoT     ┌───────────▼─────────────┐
  umidade, decliv., │     ColetorFontes       │
  GPS, telemetria   │  validar_operacao()     │
                    └───────────┬─────────────┘
  Cadastro gleba    ┌───────────▼─────────────┐
  tipo_solo, hist.  │  11 features + fonte    │
                    └───────────┬─────────────┘
                                │
                    backend  →  SENSORES_OPERACAO  →  modelo  →  score
```

### 3.1 Open-Meteo (clima real)

- Endpoint: `GET https://api.open-meteo.com/v1/forecast`
- Sem chave. Retry (3x, backoff) e cache de 30 min.
- `past_days=3` + `hourly=precipitation` → soma das últimas 72 horas = `chuva_72h`
- `current.temperature_2m` → `temperatura`
- Geocoding em cliente separado (`geocoding-api.open-meteo.com`), para não
  concatenar URL absoluta na base do forecast — bug do rascunho inicial.

**Umidade do solo não vem da Open-Meteo.** A API devolve umidade volumétrica
em m³/m³ (`soil_moisture_0_to_1cm`), unidade incompatível com o 0–100% do
treino. Mapear isso direto no modelo inflaria ou esvaziaria o score.
`umidade_solo` permanece no sensor IoT.

Se a API falhar, o coletor usa o simulador e registra aviso. O MVP não para.

INMET ficou de fora do fluxo padrão: o cliente existe em
`integracao/apis/inmet.py`, mas `inmet.habilitado` é `false` em
`config/fontes.yaml`. A API pública exige código de estação, é instável
para demo ao vivo e não entrega chuva 72h no contrato do modelo.

### 3.2 Simulador IoT

Gera as 11 features de uma vez, em cenário `critico` / `moderado` / `seguro`
/ `aleatorio`, com ruído de sensor (±2% umidade, ±0.5° declividade, ~5 m GPS).

O dashboard chama `simular_leitura_iot(cenario)` — mesma assinatura da função
que existia dentro de `dashboard/app.py`.

### 3.3 Cadastro

Campos que sensores não medem sozinhos (`tipo_solo`, `historico_atolamentos`)
entram via formulário ou pelo argumento `cadastro=` do coletor.

## 4. Validação na porta

A integração valida **antes** do Oracle. O pipeline `data/pipeline/etl_validacao.py`
continua responsável pela integridade **já persistida**.

Regras:

1. As 11 features existem.
2. Enums batem com o treino (incluindo o acento de `padrao`, sem acento).
3. Faixas físicas: estouro → **erro**, payload recusado.
4. Fora da faixa de treino → **aviso**, payload segue.
5. Checagens agronômicas (ex.: solo arenoso com umidade > 70%) → **aviso**.

Exemplo recusado:

```json
{ "chuva_72h": -10, "umidade_solo": 55 }
```

Exemplo aceito com aviso: `chuva_72h = 150` (possível, mas fora do treino).

## 5. Exemplo de payload para o backend

```json
{
  "equipamento": "Colheitadeira",
  "peso_equipamento": 12040,
  "tipo_pneu": "padrao",
  "chuva_72h": 85.5,
  "temperatura": 28.0,
  "tipo_solo": "argiloso",
  "umidade_solo": 78.5,
  "declividade": 8.5,
  "distancia_agua": 150.0,
  "hora_operacao": 14,
  "historico_atolamentos": 3,
  "fonte_dados": "API"
}
```

Esse JSON é o retorno de `Coleta.para_backend()` e coincide com o schema
previsto em `backend/models/request.py`.

## 6. O que não faz parte desta camada

- Persistir no Oracle — Pessoa 2 / Pessoa 1
- Chamar o `.pkl` do Random Forest — Pessoa 1
- Autenticação JWT — Pessoa 4
- Layout do dashboard — Pessoa 5 (o dashboard só *consome* o simulador)
