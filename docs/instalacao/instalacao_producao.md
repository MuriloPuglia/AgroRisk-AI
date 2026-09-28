# Guia de Deploy em Produção — AgroRisk AI

Este guia descreve os procedimentos recomendados para implantação corporativa do **AgroRisk AI** utilizando conteinerização com **Docker** e serviços em nuvem gerenciados na **Google Cloud Platform (GCP)**.

---

## 🐳 1. Conteinerização com Docker

A solução foi projetada para ser implantada em contêineres independentes (Microserviços) para o Backend FastAPI e o Frontend Streamlit.

### Exemplo de `Dockerfile` para a API FastAPI:
```dockerfile
FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

### Orquestração com `docker-compose.yml`:
```yaml
version: '3.8'

services:
  agrorisk-api:
    build:
      context: .
      dockerfile: Dockerfile.api
    ports:
      - "8000:8000"
    env_file:
      - .env
    restart: always

  agrorisk-dashboard:
    build:
      context: .
      dockerfile: Dockerfile.dashboard
    ports:
      - "8501:8501"
    depends_on:
      - agrorisk-api
    restart: always
```

---

## ☁️ 2. Deploy Serverless na Google Cloud Platform (GCP)

Para produção escalável, propõe-se a utilização do **Google Cloud Run**:

1. **Build da Imagem no Artifact Registry**:
```bash
gcloud builds submit --tag gcr.io/seu-projeto-gcp/agrorisk-api:v1.0
```

2. **Deploy no Cloud Run com Escala Automática**:
```bash
gcloud run deploy agrorisk-api \
  --image gcr.io/seu-projeto-gcp/agrorisk-api:v1.0 \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --min-instances 0 \
  --max-instances 10 \
  --memory 1Gi
```

---

## 🛡️ 3. Boas Práticas de Produção

### API e reconhecimento de alertas

Antes de habilitar o reconhecimento, aplique `sql/07_migracao_reconhecimento_alertas.sql` no schema Oracle. Configure `API_BASE_URL` no serviço Streamlit com a URL privada alcançável da API e use o mesmo valor `JWT_SECRET_KEY` nos dois serviços. Mantenha o segredo apenas no servidor; ele não deve ser exposto ao navegador.

1. **Gestão de Segredos**: Utilize o **GCP Secret Manager** ou **HashiCorp Vault** para injetar as credenciais do Oracle Database e `SECRET_KEY` do JWT sem armazená-las no contêiner.
2. **HTTPS / TLS**: Ative certificados SSL/TLS automáticos na camada de Ingress / Load Balancer.
3. **Monitoramento e Logs**: Integre a saída padrão com o **Google Cloud Logging** e **Prometheus** para monitorar a latência de inferência e a taxa de requisições de risco alto.
