# AgroRisk AI — Central de Documentação Técnica e de Usuário

<p align="center">
  <strong>Índice Unificado da Documentação do Projeto (Sprint 3)</strong><br>
  Challenge FIAP 2026 · Sompo Seguros
</p>

---

## 📚 Estrutura da Documentação

Abaixo você encontra os links diretos para cada seção técnica e operacional do AgroRisk AI:

### 1. 🏗️ Arquitetura e Engenharia
* [Arquitetura Geral da Solução](arquitetura/arquitetura_geral.md) — Visão geral da arquitetura de integração do MVP e desenho de escala serverless no Google Cloud Platform (GCP).
* [Fluxo de Dados & Score](arquitetura/fluxo_dados.md) — Ciclo de vida dos dados, variáveis de entrada, pipeline de ML e fórmula do Score AgroRisk.
* [Dicionário de Dados](dicionario_dados.md) — Descrição detalhada dos campos, tipos e regras de validação.
* [Modelo Relacional (Oracle)](modelo_relacional.md) — Estrutura de tabelas, PKs, FKs e restrições de integridade no banco de dados.
* [Contrato de Dados](contrato_dados.md) — Esquema de integração entre simuladores IoT, API e serviços.
* [Queries de Uso Comum](queries_uso_comum.md) — Consultas SQL e views analíticas para extração de relatórios.

---

### 2. 🔌 API REST & Integrações
* [Documentação dos Endpoints](api/endpoints.md) — Especificação detalhada de todas as rotas HTTP, métodos, headers e formatos de resposta.
* [Exemplos Práticos de Uso](api/exemplos_uso.md) — Exemplos prontos para cURL, Python (`requests`) e JavaScript.
* [Coleção Postman](api/postman_collection.json) — Arquivo JSON importável no Postman com todas as requisições configuradas.

---

### 3. 📖 Manuais do Usuário
* [Manual do Operador](manuais/manual_operador.md) — Guia prático passo a passo para motoristas e maquinistas no campo.
* [Manual do Gestor](manuais/manual_gestor.md) — Guia de exploração de dashboards, análise de dados e regulação de sinistros para a Sompo.
* [Manual do Administrador](manuais/manual_admin.md) — Gestão de usuários, papéis RBAC e auditoria de logs.
* [Guia Rápido (Quick Start)](manuais/guia_rapido.md) — Início rápido em 2 minutos para execução local.

---

### 4. 📦 Instalação e Deploy
* [Requisitos do Sistema](instalacao/requisitos.md) — Pré-requisitos de hardware, sistema operacional e bibliotecas.
* [Instalação Local](instalacao/instalacao_local.md) — Passo a passo para configurar e rodar o projeto localmente.
* [Deploy em Produção](instalacao/instalacao_producao.md) — Guia de conteinerização Docker e implantação no GCP Cloud Run.
* [Resolução de Problemas (Troubleshooting)](instalacao/troubleshooting.md) — Soluções para erros frequentes de banco, rede e ambiente.

---

### 5. 🎯 Casos de Uso
* [Caso de Uso 01](casos_uso/caso_uso_01.md) — Operador consulta risco antes de entrar em gleba úmida.
* [Caso de Uso 02](casos_uso/caso_uso_02.md) — Gestor e Seguradora analisam métricas consolidadas da safra.
* [Caso de Uso 03](casos_uso/caso_uso_03.md) — Administrador gerencia usuários, perfis RBAC e audita segurança.

---

### 6. 🎬 Apresentação e Demonstração
* [Roteiro do Vídeo (5 minutos)](apresentacao/video_script.md) — Roteiro cronometrado e falas estruturadas para a apresentação final.
* [Roteiro de Demonstração (Live Demo)](apresentacao/demonstracao.md) — Guia prático de simulação de cenários ao vivo.
