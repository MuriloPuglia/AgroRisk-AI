# Requisitos do Sistema — AgroRisk AI

Este documento detalha os requisitos mínimos e recomendados de hardware, software, rede e banco de dados para a execução da solução **AgroRisk AI** nos ambientes de desenvolvimento, homologação e produção.

---

## 💻 1. Requisitos de Hardware

| Componente | Ambiente de Desenvolvimento (Mínimo) | Ambiente de Produção / Cloud (Recomendado) |
| :--- | :--- | :--- |
| **Processador (CPU)** | 2 núcleos (2.0 GHz ou superior) | 4 núcleos vCPU (GCP e2-standard-4) |
| **Memória RAM** | 4 GB | 8 GB ou superior |
| **Armazenamento** | 2 GB de espaço livre em disco (SSD) | 20 GB SSD para logs e cache de modelos |
| **Vídeo** | Monitor com resolução mínima 1366x768 | Não aplicável (Serverless / Headless) |

---

## 🖥️ 2. Requisitos de Software

* **Sistema Operacional**:
  * Windows 10/11 (64-bit) com PowerShell 5.1+
  * Linux (Ubuntu 20.04 LTS ou superior / Debian 11+)
  * macOS 12 Monterey ou superior
* **Ambiente de Execução**:
  * **Python**: Versão 3.9, 3.10, 3.11 ou 3.12 (64-bit)
  * **Gerenciador de Pacotes**: `pip` versão 23.0+
  * **Git**: Versão 2.30+ para versionamento
* **Docker** (Opcional para deploy conteinerizado):
  * Docker Engine 24.0+ e Docker Compose v2.0+

---

## 🗄️ 3. Requisitos de Banco de Dados

* **SGBD Suportado**: Oracle Database 19c, 21c ou Oracle Database Express Edition (XE).
* **Modo de Conexão**: Oracle Instant Client (driver Python `oracledb` em modo Thin ou Thick).
* **Porta Padrão**: TCP 1521 aberta para tráfego local ou via VPN FIAP (`oracle.fiap.com.br`).

---

## 🌐 4. Requisitos de Rede e Acesso Externo

* Conectividade com a internet (porta TCP 443 HTTPS) para chamadas à API da **Open-Meteo** (`https://api.open-meteo.com/v1/forecast`).
* Portas locais livres:
  * **TCP 8000**: API FastAPI Backend
  * **TCP 8501**: Dashboard Streamlit
