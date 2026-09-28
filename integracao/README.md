# Integração de fontes — AgroRisk AI

Camada responsável por **receber** dados de telemetria, ambiente e operação
(simulados ou reais), **validar** a consistência e **entregar** o payload
das 11 features que o modelo e o backend esperam.

```
Open-Meteo (clima) ─┐
Simulador IoT      ─┼─► ColetorFontes ─► validação ─► payload do modelo
Cadastro da gleba  ─┘
```

## O que entra e o que sai

O modelo (`python/modelo_ml.py`) não consome JSON aninhado de GPS/telemetria.
Ele consome exatamente:

`chuva_72h`, `umidade_solo`, `declividade`, `distancia_agua`, `temperatura`,
`tipo_solo`, `tipo_pneu`, `peso_equipamento`, `hora_operacao`,
`historico_atolamentos`, `equipamento`

Toda fonte é normalizada para esse contrato. Detalhes em
[`docs/contrato_dados.md`](../docs/contrato_dados.md).

### Persistência e retenção

Os dados persistidos em `SENSORES_OPERACAO` possuem retenção de 30 dias.
Registros de `ALERTAS` associados a operações removidas também são
eliminados durante a aplicação da retenção.

## Como executar

```bash
pip install -r integracao/requirements.txt
python -m integracao --cenario critico
python -m integracao --clima-real
python -m unittest tests.test_integracao
```

`--clima-real` consulta a Open-Meteo para Campinas/SP. Se a API cair, o
coletor faz fallback para o simulador e registra um aviso — o fluxo não para.

### Saúde e resiliência das APIs

O cliente Open-Meteo possui `health_check()`, que verifica a conectividade
com a API e retorna o status e a latência da chamada.

As chamadas HTTP possuem timeout, retry com backoff exponencial e cache TTL
para respostas GET.

## Como o dashboard usa (teste de ponta a ponta)

O front desta sprint é o Streamlit, não o Swagger.

- **Ler sensores** → `simular_leitura_iot()` (tudo simulado)
- **Clima real** → geocodifica a cidade escolhida e busca chuva/temperatura
  na Open-Meteo; o selo dos cards vira **API**

```bash
python -m unittest tests.test_integracao.TestContratoDashboard -v
python -m streamlit run dashboard/app.py
```

No dashboard: escolha um cenário → **Ler sensores** → os cards e os sliders
devem preencher sozinhos → **Calcular Risco**. Se um valor estourar o slider,
o teste `TestContratoDashboard` falha antes de abrir a UI.


## Módulos

Estrutura alinhada ao prompt da Pessoa 3:

| Caminho | Papel |
|---|---|
| `contrato.py` | Nomes, enums e faixas (fonte única de verdade) |
| `apis/base_client.py` | Timeout, retry com backoff |
| `apis/open_meteo.py` | Clima real: temperatura + chuva 72h |
| `apis/inmet.py` | Cliente opcional (desligado em `fontes.yaml`) |
| `cache/cache_manager.py` | Cache TTL das respostas GET |
| `config/fontes.yaml` | URLs, timeout, TTL e gleba padrão |
| `simuladores/iot_sensores.py` | Orquestra umidade, temperatura, solar, declividade, GPS e telemetria |
| `simuladores/gps_localizacao.py` | GPS com ruído de ~5 m |
| `simuladores/equipamentos.py` | Peso e tipo de pneu |
| `validadores/clima.py` | Chuva e temperatura |
| `validadores/solo.py` | Umidade, tipo, declividade, distância da água |
| `validadores/equipamento.py` | Máquina, pneu, peso, hora, histórico |
| `normalizacao/transformadores.py` | Open-Meteo/INMET → contrato |
| `normalizacao/unificador.py` | IoT + clima + cadastro |
| `coletor.py` | Junta as fontes e devolve `Coleta.para_backend()` |

## Uso no código

```python
from integracao import ColetorFontes

coleta = ColetorFontes().coletar(cenario="moderado", usar_clima_real=True)
if not coleta.validacao.valido:
    raise ValueError(coleta.validacao.erros)

payload = coleta.para_backend()  # POST /api/v1/previsao
```

O dashboard usa o seletor de **cidade** + **Clima real** para geocodificar
a gleba e buscar chuva/temperatura na Open-Meteo. **Ler sensores** continua
só com o simulador.
