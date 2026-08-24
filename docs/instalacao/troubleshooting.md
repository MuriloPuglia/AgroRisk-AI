# Guia de Resolução de Problemas (Troubleshooting) — AgroRisk AI

Este guia fornece diagnósticos e soluções imediatas para os problemas técnicos mais frequentes durante a instalação, execução e integração do **AgroRisk AI**.

---

## 1. Problemas com Banco de Dados Oracle

### ❌ Erro: `oracledb.exceptions.DatabaseError: DPY-4011 / DPI-1047: Cannot locate a 64-bit Oracle Client library`
* **Causa**: O driver está tentando rodar em modo "Thick" sem os binários C do Oracle Instant Client instalados.
* **Solução**:
  * O projeto utiliza a versão moderna do pacote `oracledb` em **Modo Thin** por padrão, que não requer instalação externa do Instant Client.
  * Certifique-se de que a conexão no código utiliza `oracledb.connect(...)` sem chamar explicitamente `oracledb.init_oracle_client()`.

### ❌ Erro: `ORA-12170: TNS:Connect timeout occurred`
* **Causa**: A máquina não consegue alcançar o servidor do banco Oracle (geralmente `oracle.fiap.com.br`).
* **Solução**:
  1. Verifique se a **VPN da FIAP** está conectada e autenticada.
  2. Teste o ping ou telnet na porta: `Test-NetConnection -ComputerName oracle.fiap.com.br -Port 1521` (Windows PowerShell).

---

## 2. Problemas com o Dashboard Streamlit

### ❌ Erro: `Configuração de acesso inválida. Arquivo de credenciais não encontrado: config_auth.yaml`
* **Causa**: O arquivo de credenciais locais não foi gerado.
* **Solução**:
  Execute o script de setup interativo para criar o usuário e gerar os hashes bcrypt:
  ```bash
  python setup_projeto.py --usuario
  ```

### ❌ Erro: `Port 8501 is already in use`
* **Causa**: Uma instância anterior do Streamlit ainda está em execução em segundo plano.
* **Solução**:
  * No Windows: `Get-Process python | Stop-Process` ou rode em outra porta: `streamlit run dashboard/app.py --server.port 8502`.
  * No Linux/macOS: `pkill -f streamlit`.

---

## 3. Problemas com Modelo de Machine Learning (`models/`)

### ❌ Erro: `FileNotFoundError: models/random_forest_agrorisk.pkl`
* **Causa**: Os arquivos binários do modelo ainda não foram gerados no ambiente local.
* **Solução**:
  Execute o pipeline de treinamento para criar o classificador, scaler e label encoders:
  ```bash
  python python/modelo_ml.py
  ```

---

## 4. Problemas com a API FastAPI

### ❌ Erro: `422 Unprocessable Entity` ao enviar requisições
* **Causa**: Tipos incompatíveis nos campos JSON (ex: enviar `"peso_equipamento": "dez toneladas"` em vez de número `10000.0`).
* **Solução**:
  Acesse a documentação interativa em [http://localhost:8000/docs](http://localhost:8000/docs) e use a ferramenta "Try it out" para testar com o schema Pydantic oficial.
