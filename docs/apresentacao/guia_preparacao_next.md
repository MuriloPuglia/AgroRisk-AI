# AgroRisk AI — Guia de Engenharia e Boas Práticas para o Festival NEXT (FIAP 2026)

<p align="center">
  <strong>Manual Operacional de Estande, Estratégia de Demonstração e Prompts de Vídeo</strong><br>
  Challenge Sompo Seguros · Festival NEXT 2026
</p>

---

## 🧭 Visão do Engenheiro de Sistemas

O reconhecimento do **AgroRisk AI** como finalista do **Festival NEXT** valida a maturidade técnica da solução construída ao longo das quatro sprints. Como destacado no feedback oficial da banca:
* O fluxo ponta a ponta é robusto (sensores IoT simulados + clima real Open-Meteo + Random Forest + recomendações prescritivas);
* A consistência estatística (100 coletas sem falha, 85 testes automatizados, recall de 100% na classe ALTO);
* A segurança e conformidade (RBAC, JWT, Bcrypt e trilha de auditoria no Oracle SQL);
* A honestidade técnica (transparência ao tratar ausência de dados sem alucinação).

No formato de **Estande (Stand Demo)**, o objetivo não é apenas mostrar que o código funciona, mas demonstrar de forma visual, rápida e impactante o **valor de negócio para a Sompo Seguros** e **quais User Stories cada tela atende**.

---

## 📋 PARTE 1: Guia de Boas Práticas para o Dia do Evento

### 1.1 Infraestrutura Técnica do Estande ("Zero Failure")

Em feiras de tecnologia como o Festival NEXT, a rede Wi-Fi do local é o primeiro ponto de saturação. Todo sistema deve operar com redundância de missão crítica.

| Item | Especificação Recomendada | Ação de Mitigação |
|---|---|---|
| **Conectividade Primária** | Wi-Fi do evento + Hotspot 4G/5G dedicado (celular no estande) | Ter roteador móvel ou celular configurado para compartilhar rede caso o Wi-Fi caia |
| **Plano Offline (Fallback)** | Fallback de dados climáticos e sensores | Manter cache local / modo simulação ativo caso a API Open-Meteo demore ou fique inacessível |
| **Dispositivos no Estande** | 1 Notebook Principal + 1 Notebook Reserva + 1 Tablet | Tablet na bancada simulando a cabine do operador (UX realista); Notebook reserva espelhando o dashboard |
| **Energia** | Extensão tripolar (filtro de linha) de 3 a 5 metros + adaptadores | Nunca depender de uma única tomada próxima; manter baterias carregadas a 100% |
| **Inicialização Rápida** | Script `start_demo.bat` | Subir FastAPI e Streamlit com um duplo clique sem digitar comandos no terminal na frente da banca |

#### Script de Inicialização 1-Click (`start_demo.bat`)
Criar na raiz do projeto para subir a aplicação instantaneamente:
```bat
@echo off
title AgroRisk AI - Stand Runner
echo [INFO] Iniciando Backend FastAPI...
start cmd /k "python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000"
timeout /t 3 > nul
echo [INFO] Iniciando Dashboard Streamlit...
start cmd /k "streamlit run dashboard/app.py --server.port 8501"
echo [INFO] AgroRisk AI pronto para demonstracao!
```

---

### 1.2 Mapeamento Cirúrgico de User Stories (Atendendo ao Feedback da Banca)

Para responder diretamente à recomendação da banca (*"vale mostrar quais User Stories cada funcionalidade atende"*), posicione identificadores visuais no estande ou cartões explicativos na bancada relacionando cada persona ao seu ganho:

```mermaid
graph TD
    A[Persona: Operador de Máquina] -->|US-01: Avaliação Imediata de Talhão| B(Dashboard: Previsão de Risco com Clima Real + IoT)
    B -->|Valor Gerado| C[Prevenção de Danos a Máquinas de R$ 2M+]

    D[Persona: Gestor Agrícola] -->|US-02: Monitoramento Consolidado de Frotas| E(Dashboard: Visão Geral e Alertas por Faixa)
    E -->|Valor Gerado| F[Otimização de Janela Operacional e Rotas]

    G[Persona: Analista da Sompo Seguros] -->|US-03: Auditoria de Sinistros e Calibração Atuarial| H(Dashboard: Histórico e Trilha de Auditoria no Oracle)
    H -->|Valor Gerado| I[Redução de Sinistralidade e Precificação Precisa]

    J[Persona: Administrador de TI / Segurança] -->|US-04: Governança, RBAC e LGPD| K(Dashboard: Gestão de Acessos e Logs)
    K -->|Valor Gerado| L[Conformidade Regulatória e Proteção de Dados]
```

#### Rastreabilidade Detalhada para Apresentação Verbal:

1. **User Story 01 — Operador de Campo (Tratorista / Maquinista)**:
   > *"Como operador de máquinas pesadas, quero consultar o risco de atolamento em tempo real antes de entrar numa gleba úmida, para não comprometer a colheitadeira de 14 toneladas nem paralisar a operação."*
   > * **Tela**: `Previsão de Risco` (`dashboard/pages/previsao.py`)
   > * **Funcionalidades**: Coleta climática Open-Meteo (72h), telemetria IoT simulada, classificação Random Forest em 3 faixas semafóricas e recomendação clara.

2. **User Story 02 — Gestor de Operações Agrícolas**:
   > *"Como gestor de safra, quero visualizar indicadores agregados de risco por talhão e equipamento, para remanejar maquinário para solos mais firmes e garantir a produtividade."*
   > * **Tela**: `Visão Geral` (`dashboard/pages/visao_geral.py`)
   > * **Funcionalidades**: Dispersão chuva vs. umidade, volumetria por nível de risco e métricas consolidadas.

3. **User Story 03 — Analista Atuarial & Perito da Sompo Seguros**:
   > *"Como seguradora parceira, quero auditar o histórico de cada decisão e os dados meteorológicos reais do momento do evento, para fundamentar a regulação de sinistros e calibrar apólices rurais."*
   > * **Tela**: `Histórico & Auditoria` (`dashboard/pages/historico.py`)
   > * **Funcionalidades**: Registro imutável de predições no Oracle SQL, filtros por data e equipamento, e relatório auditável para laudos atuariais.

4. **User Story 04 — Administrador de Sistemas & Segurança**:
   > *"Como responsável de segurança da informação, quero autenticar usuários por níveis de permissão (RBAC) e auditar acessos, assegurando integridade e conformidade LGPD."*
   > * **Tela**: `Painel Administrativo` (`dashboard/pages/admin.py`)
   > * **Funcionalidades**: Perfis `admin`, `gestor` e `operador`, senhas com Bcrypt e logs de eventos.

---

### 1.3 Estratégia de Demonstração em Estande (Pitch Modular)

Em estandes, o tempo de atenção varia drasticamente. O time deve estar calibrado para três níveis de pitch:

#### Nível 1: Hook de Impacto (30 segundos — Visitante parando na bancada)
> *"Você sabia que resgatar uma colheitadeira de R$ 2,5 milhões atolada pode custar mais de R$ 80 mil entre guincho especial, safra perdida e danos mecânicos? O AgroRisk AI é uma inteligência artificial desenvolvida com a Sompo Seguros que prevê o atolamento antes da máquina ligar a esteira, cruzando dados de solo e satélite em tempo real."*

#### Nível 2: Caminho Dourado (2 a 3 minutos — Avaliador da Sompo ou jurado do NEXT)
1. **Passo 1 (Cenário de Crise / Alto Risco)**:
   - Abra a aba `Previsão de Risco`.
   - Clique em **"⛅ Clima Real"** (ex: Ribeirão Preto com 88mm de chuva acumulada).
   - Clique em **"📡 Ler Sensores"** (Umidade 82%, distância de lago 75m).
   - Clique em **"Calcular Risco"**.
   - Mostre o veredito na tela: **🔴 ALTO (Score 94.2/100)** e a recomendação acionável de paralisação e desvio de rota.
2. **Passo 2 (Cenário de Eficiência / Baixo Risco)**:
   - Altere para solo arenoso, clima seco (0mm chuva), solo firme (25% umidade).
   - Execute o cálculo: **🟢 BAIXO (Score 15/100)** -> Operação liberada, janela operacional maximizada.
3. **Passo 3 (Auditoria para a Seguradora)**:
   - Abra a aba `Histórico` e mostre o registro que acabou de ser gerado, auditado e gravado no banco Oracle, provando o valor atuarial para a Sompo.

#### Nível 3: Deep Dive Técnico (5 a 7 minutos — Jurado técnico da FIAP)
- Destaque os **85 testes automatizados** passando sem falhas.
- Destaque o **Recall de 100% na classe ALTO**: para seguro agrícola, um falso negativo (dizer que está seguro quando vai atolar) é inaceitável. O modelo foi otimizado para tolerância zero a atolamentos não previstos.
- Demonstre a separação estrita de camadas (FastAPI isolado de Streamlit via contrato Pydantic).

---

## 📌 Checklist Rápido para a Véspera do Evento

- [ ] Clonar repositório limpo no notebook reserva e rodar `pytest tests/` (garantir os 85 testes passando).
- [ ] Rodar `start_demo.bat` sem internet para validar se o fluxo de fallback não quebra.
- [ ] Gerar os 4 vídeos no Google Veo/VideoFX, salvar em pasta local (`assets/videos_apresentacao/`) e colocar em loop em tela secundária/tablet.
- [ ] Imprimir 5 cópias da matriz de User Stories plastificadas para a bancada do estande.
- [ ] Levar filtro de linha com 5 tomadas e cabo HDMI reserva.
