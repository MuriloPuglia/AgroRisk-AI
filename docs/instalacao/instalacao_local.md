# Guia de Instalação e Configuração Local — AgroRisk AI

Este guia descreve os passos necessários para configurar o ambiente de desenvolvimento local e executar o **AgroRisk AI** (Dashboard Streamlit + Backend FastAPI + Banco de Dados Oracle XE).

---

## 1. Pré-requisitos do Sistema

Antes de iniciar, certifique-se de ter instalado em sua máquina:
* **Python**: Versão 3.9, 3.10 ou 3.11 — [Download](https://www.python.org/downloads/)
* **Git**: Para controle de versão e clone do repositório — [Download](https://git-scm.com/)
* **Oracle Database (XE ou Cloud)**: Caso queira utilizar persistência real localmente, ou acesso ao banco da FIAP via VPN — [Oracle Instant Client](https://www.oracle.com/database/technologies/instant-client.html)

---

## 2. Passo a Passo de Instalação e Setup

### Passo 1: Clone do Repositório
Abra o seu terminal (Prompt de Comando ou PowerShell) e clone o repositório do projeto:
```bash
git clone https://github.com/MuriloPuglia/AgroRisk-AI.git
cd AgroRisk-AI
```

### Passo 2: Configuração do Ambiente Virtual (`venv`)
É fortemente recomendado utilizar um ambiente virtual isolado para evitar conflitos de versões de pacotes:

**No Windows (PowerShell):**
```bash
python -m venv venv
.\venv\Scripts\Activate
```

**No Linux ou macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Passo 3: Instalação de Dependências
Instale todas as bibliotecas necessárias listadas no `requirements.txt`:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 3. Configuração do Banco de Dados Oracle

Para integrar a camada de persistência de dados:

1. Acesse o seu gerenciador de banco de dados (ex: **SQL Developer** ou **DBeaver**).
2. Execute o script contido em `sql/create_tables.sql` para criar as tabelas estruturadas do projeto (`SENSORES_OPERACAO`, `ALERTAS` e `RISCO_OPERACIONAL`).
   Para atualizar um schema Oracle existente, execute também `sql/07_migracao_reconhecimento_alertas.sql` com o usuário dono das tabelas. A migração pode ser reaplicada.
3. (Opcional) Execute o script `sql/inserts_dados.sql` para preencher as tabelas com 300 dados históricos simulados e balanceados para que o dashboard já exiba gráficos analíticos completos.

### Configuração das Variáveis de Ambiente (`.env`):
Crie um arquivo chamado `.env` na raiz do projeto para armazenar com segurança as credenciais de banco e chaves de API. Exemplo:
```env
# Configurações do Banco de Dados Oracle
DB_USER=seu_usuario_fiap
DB_PASSWORD=sua_senha
DB_DSN=oracle.fiap.com.br:1521/orcl

# Configurações de Segurança da API
JWT_SECRET_KEY=sua_chave_secreta_jwt_aqui
ACCESS_TOKEN_EXPIRE_MINUTES=30
API_BASE_URL=http://127.0.0.1:8000
```

---

## 4. Executando as Aplicações

O ecossistema do MVP do AgroRisk AI possui dois servidores que devem rodar simultaneamente em terminais separados.

### Terminal 1: Backend & API (FastAPI)
O backend gerencia as predições de risco, autenticação e banco de dados. Inicie-o com:
```bash
# Ative a venv primeiro
.\venv\Scripts\Activate

# Execute o servidor FastAPI com recarregamento automático (hot reload)
uvicorn python.app:app --host 127.0.0.1 --port 8000 --reload
```
* A documentação interativa da API (Swagger UI) ficará acessível em: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Terminal 2: Dashboard Interativo (Streamlit)
A interface visual consome a API FastAPI e apresenta os dados de forma amigável ao usuário. Inicie com:
```bash
# Ative a venv primeiro em um novo terminal
.\venv\Scripts\Activate

# Execute o Streamlit
streamlit run dashboard/app.py
```
* O dashboard será aberto automaticamente no seu navegador padrão em: [http://localhost:8501](http://localhost:8501)

---

## 5. Resolução de Problemas Comuns (Troubleshooting)

* **Erro de conexão com o Oracle (`oracledb.exceptions.DatabaseError`)**:
  * Verifique se as credenciais no arquivo `.env` estão corretas.
  * Se estiver acessando o banco da FIAP a partir de casa, certifique-se de que a **VPN da FIAP** está conectada e ativa.
  * Certifique-se de que a biblioteca instalada está configurada em modo "Thin" (padrão do `oracledb`), que dispensa a instalação completa do Oracle Client pesado.
* **Erro de módulo não encontrado (`ModuleNotFoundError`)**:
  * Verifique se o seu ambiente virtual (`venv`) está ativo antes de executar o FastAPI ou Streamlit. O terminal deve exibir `(venv)` no início da linha de comando.
