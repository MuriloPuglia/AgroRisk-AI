# Exemplos Práticos de Uso da API — AgroRisk AI

Este documento contém snippets de código e exemplos prontos para consumo da API do **AgroRisk AI** em diferentes linguagens de programação e ferramentas de linha de comando.

---

## 1. Chamada via cURL (Terminal / Bash)

### Cenário de Risco Alto (Solo Encharcado)
```bash
curl -X POST "http://localhost:8000/risco" \
  -H "Content-Type: application/json" \
  -d '{
    "equipamento": "Colheitadeira",
    "peso_equipamento": 14000.0,
    "tipo_pneu": "padrao",
    "chuva_72h": 92.0,
    "temperatura": 24.5,
    "tipo_solo": "argiloso",
    "umidade_solo": 88.0,
    "declividade": 14.0,
    "distancia_agua": 60.0,
    "hora_operacao": 15,
    "historico_atolamentos": 4,
    "fonte_dados": "IOT"
  }'
```

### Cenário de Risco Baixo (Condições Ideais)
```bash
curl -X POST "http://localhost:8000/risco" \
  -H "Content-Type: application/json" \
  -d '{
    "equipamento": "Trator",
    "peso_equipamento": 8500.0,
    "tipo_pneu": "esteira",
    "chuva_72h": 5.0,
    "temperatura": 29.0,
    "tipo_solo": "arenoso",
    "umidade_solo": 22.0,
    "declividade": 2.0,
    "distancia_agua": 750.0,
    "hora_operacao": 10,
    "historico_atolamentos": 0,
    "fonte_dados": "MANUAL"
  }'
```

---

## 2. Integração em Python (`requests`)

```python
import requests

API_URL = "http://localhost:8000/risco"

payload = {
    "equipamento": "Pulverizador",
    "peso_equipamento": 9500.0,
    "tipo_pneu": "alta_flutuacao",
    "chuva_72h": 45.0,
    "temperatura": 27.0,
    "tipo_solo": "franco",
    "umidade_solo": 52.0,
    "declividade": 6.0,
    "distancia_agua": 220.0,
    "hora_operacao": 11,
    "historico_atolamentos": 1,
    "fonte_dados": "API_OPENMETEO"
}

response = requests.post(API_URL, json=payload, timeout=5)

if response.status_code == 200:
    dados = response.json()
    previsao = dados["previsao"]
    print(f"✅ Operação ID: {dados['operacao_id']}")
    print(f"📊 Nível de Risco: {previsao['nivel_risco']} (Score: {previsao['score']})")
    print(f"💡 Recomendação: {previsao['recomendacao']}")
else:
    print(f"❌ Erro {response.status_code}: {response.text}")
```

---

## 3. Integração em JavaScript / TypeScript (Node.js / Frontend)

```javascript
async function consultarRiscoOperacional() {
  const payload = {
    equipamento: "Colheitadeira",
    peso_equipamento: 12000,
    tipo_pneu: "padrao",
    chuva_72h: 80,
    temperatura: 26,
    tipo_solo: "argiloso",
    umidade_solo: 75,
    declividade: 10,
    distancia_agua: 120,
    hora_operacao: 14,
    historico_atolamentos: 2,
    fonte_dados: "IOT"
  };

  try {
    const res = await fetch("http://localhost:8000/risco", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await res.json();
    console.log("Score de Risco:", data.previsao.score);
    console.log("Nível:", data.previsao.nivel_risco);
  } catch (err) {
    console.error("Falha ao comunicar com a API AgroRisk:", err);
  }
}

consultarRiscoOperacional();
```

---

## 4. Tratamento de Erros e Validação de Entrada

### Erro 422 - Entrada Inválida (Validação Pydantic)
Se enviar tipos incompatíveis (ex: texto onde se espera número):
```json
{
  "detail": [
    {
      "type": "float_parsing",
      "loc": ["body", "umidade_solo"],
      "msg": "Input should be a valid number, unable to parse string as an number",
      "input": "muito_molhado"
    }
  ]
}
```
