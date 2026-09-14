# Prompt Sprint 4 — Murilo Puglia Nunes (RM568778)
## Integração de Fontes & Validação da Coleta | Entrega: 28/09/2026

---

### 🎯 Missão
Validar e evidenciar que a camada de integração (Open-Meteo + simuladores IoT) funciona de forma consistente, confiável e rastreável. Garantir que nenhum dado se perca ou seja corrompido entre a coleta e a entrada no modelo. Expandir simuladores, cache e validadores para cobrir mais cenários realistas.

---

### 📋 Tarefas Obrigatórias (conforme requisitos da Sprint 4)

#### 1. Validação da Integração Open-Meteo
- Em `integracao/apis/open_meteo.py`:
  - Implementar **teste de conectividade periódico** (método `health_check()`) que retorna status + latência
  - Adicionar **timeout explícito** em todas as chamadas HTTP (10s connect + 30s read)
  - Implementar **retentativa com backoff exponencial** (2 tentativas extras) em caso de falha de rede
  - Validar que a resposta contenha campos esperados; se faltar, logar aviso e cair em fallback
- **Executar validação prática**:
  - Rodar 10 coletas reais para 10 cidades diferentes (Sorriso/MT, Londrina/PR, etc. — usar `CIDADES_GLEBA`)
  - Salvar o resultado em `integracao/evidencias/validacao_open_meteo.csv` com: cidade, lat, lon, status, temperatura, chuva_72h, tempo_resposta_ms, origem (open-meteo / fallback)
  - Garantir que mesmo com 1 ou 2 cidades offline, o processo completo não quebre (fallback simulador)

#### 2. Simuladores IoT Mais Realistas
- Em `integracao/simuladores/iot_sensores.py` e `integracao/simuladores/equipamentos.py`:
  - Adicionar **distribuições estatísticas** nas simulações (não mais valores fixos):
    - Chuva 72h: distribuição gama (parametrizada por cenário)
    - Umidade do solo: beta distribution (0–100%)
    - Declividade: Weibull (maior probabilidade de valores baixos)
  - Criar **cenário "borda" (edge case)** de transição:
    - Ex: chuva exatamente no limiar (70 mm), umidade 70%, distância água 98 m → testa limiares do modelo
  - Adicionar **campo "cidade/gleba" e coordenadas GPS** no payload simulado (para os relatórios por região)
  - Garantir que todos os valores gerados caibam **dentro dos limites dos sliders do dashboard** (0–100 chuva, etc.)

#### 3. Testes de Confiabilidade da Coleta
- Criar script `integracao/scripts/teste_confiabilidade_coleta.py` que:
  1. Roda 100 coletas (mix 50% simulado + 50% clima real)
  2. Verifica para cada coleta:
     - Todas as 11 features do modelo estão presentes
     - Valores dentro dos limites físicos
     - Timestamp válido
     - `metadata.origem_clima` preenchido corretamente
  3. Conta falhas/corrupções e gera relatório de taxa de sucesso (%)
- **Meta esperada**: ≥ 99% de sucesso nas 100 execuções. Se cair abaixo, diagnosticar e corrigir.
- Criar `integracao/scripts/teste_end_to_end.py` que percorre:
  `ColetorFontes.coletar() → validar_operacao() → para_backend() → POST /risco (requests) → conferir resposta`
  Rodar 5 vezes e salvar prints/logs como evidência.

#### 4. Cache e Rastreabilidade
- Em `integracao/cache/cache_manager.py`:
  - Implementar **TTL diferenciado**: clima real = cache 15 min (dados não mudam tão rápido), simulador = sem cache
  - Adicionar métricas básicas: `hits`, `misses`, `entradas_no_cache`
  - Criar endpoint ou função para limpar cache (`limpar_cache()`)
- Em `integracao/validadores/`:
  - Expandir `entrada.py` com validação de **correlações físicas**:
    - Se chuva_72h > 80 mm **e** distancia_agua < 100 m → **aviso de alto risco esperado**
    - Se tipo_solo = arenoso **e** umidade_solo > 80% → **aviso: dado suspeito** (arenoso não retém tanta água)
  - Criar `integracao/validadores/rastreabilidade.py` que gera um `coleta_id` (UUID) único e carimba todos os campos do metadata

#### 5. Evidências de Validação
- Criar a pasta `integracao/evidencias/` e salvar dentro dela:
  1. `validacao_open_meteo.csv` (10 cidades)
  2. `relatorio_confiabilidade_100_coletas.md` (tabela com taxa de sucesso, falhas, correções aplicadas)
  3. `prints_execucao_e2e/` (3–5 screenshots do terminal mostrando o teste end-to-end passando)
- Atualizar `integracao/README.md` com o passo-a-passo para reproduzir a validação.

---

### ✅ Critérios de Aceite
1. 10 coletas reais em cidades brasileiras → CSV de evidência preenchido
2. 100 coletas automatizadas → taxa de sucesso ≥ 99%
3. Teste end-to-end roda 5 vezes seguidas sem erro
4. Simulador IoT passa todos os testes existentes em `tests/test_integracao.py`
5. Cache com TTL diferenciado funciona e expõe métricas
6. Pasta `integracao/evidencias/` contém pelo menos 3 arquivos de prova

---

### 📁 Arquivos Alvo
- [integracao/coletor.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/integracao/coletor.py)
- [integracao/apis/open_meteo.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/integracao/apis/open_meteo.py)
- [integracao/simuladores/iot_sensores.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/integracao/simuladores/iot_sensores.py)
- [integracao/cache/cache_manager.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/integracao/cache/cache_manager.py)
- [integracao/validadores/entrada.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/integracao/validadores/entrada.py)
- [integracao/README.md](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/integracao/README.md)
- [tests/test_integracao.py](file:///g:/Meu%20Drive/01-Demandas/FIAP/Fase-5/Enterprise-Challenge-Sprint3-SOMPO/AgroRisk-AI/AgroRisk-AI/tests/test_integracao.py)
