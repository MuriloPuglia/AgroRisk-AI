# Guia Rápido de Início (Quick Start) — AgroRisk AI

Suba o ambiente e realize sua primeira previsão de risco em menos de 2 minutos!

---

## ⚡ 1. Executando a Solução em 3 Comandos

Abra seu terminal na raiz do projeto:

```bash
# 1. Ative o ambiente virtual
source venv/bin/activate       # No Linux/macOS
.\venv\Scripts\Activate        # No Windows (PowerShell)

# 2. Inicie a API de Inferência (Terminal 1)
uvicorn backend.main:app --reload --port 8000

# 3. Inicie o Dashboard Interativo (Terminal 2)
streamlit run dashboard/app.py
```

---

## 🚀 2. Primeiro Acesso

1. Acesse o Dashboard em: **http://localhost:8501**
2. Caso solicitado, faça login com um usuário cadastrado via `python setup_projeto.py --usuario` (ou use a conta padrão `admin`).
3. Na tela **"Previsão de Risco"**:
   * Clique em **"⛅ Clima Real"** (ou escolha o cenário *Crítico* no seletor IoT).
   * Clique em **"Calcular Risco"**.
4. Observe o score calculado e a recomendação de segurança imediata!

---

## 🔗 Links Rápidos
* **Swagger API UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
* **Dashboard Streamlit**: [http://localhost:8501](http://localhost:8501)
* **Manual Completo do Operador**: [manual_operador.md](manual_operador.md)
* **Resolução de Problemas**: [troubleshooting.md](../instalacao/troubleshooting.md)
