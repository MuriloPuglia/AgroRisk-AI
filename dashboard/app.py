# -*- coding: utf-8 -*-
"""
app.py — AgroRisk-AI Dashboard
-------------------------------
Dashboard interativo para previsão de risco de atolamento em operações agrícolas.

Páginas:
  1. Previsão de Risco   — operador insere dados e recebe alerta em tempo real
  2. Visão Geral         — gestor visualiza o dataset e distribuição de riscos
  3. Métricas do Modelo  — validação estatística do Random Forest

Executar com:
  python -m streamlit run dashboard/app.py
"""

import os
import pickle
import sys
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from sklearn.metrics import (
    confusion_matrix, classification_report,
    accuracy_score, ConfusionMatrixDisplay
)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.preprocessing import LabelEncoder

# ─── Caminhos ──────────────────────────────────────────────────────────────────

ROOT       = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH  = os.path.join(ROOT, "data",   "dataset_agrorisk.csv")
MODEL_PATH = os.path.join(ROOT, "models", "random_forest_agrorisk.pkl")
ENC_PATH   = os.path.join(ROOT, "models", "label_encoders.pkl")
SCL_PATH   = os.path.join(ROOT, "models", "scaler.pkl")

if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from dashboard.auth import exigir_login, render_usuario_sidebar
from security.rbac.roles import Permissao, papeis_tem_permissao
from integracao.contrato import CIDADES_GLEBA, COORDENADAS_PADRAO, resolver_gleba
from integracao.coletor import ColetorFontes
from integracao.simuladores.iot_sensores import simular_leitura_iot

# ─── Constantes ────────────────────────────────────────────────────────────────

CORES  = {"ALTO": "#e74c3c", "MEDIO": "#f39c12", "BAIXO": "#27ae60"}
ICONES = {"ALTO": "🔴", "MEDIO": "🟡", "BAIXO": "🟢"}

FEATURES = [
    "chuva_72h", "umidade_solo", "declividade", "distancia_agua",
    "temperatura", "tipo_solo", "tipo_pneu", "peso_equipamento",
    "hora_operacao", "historico_atolamentos", "equipamento"
]

# ─── Recursos (cacheados) ──────────────────────────────────────────────────────

@st.cache_resource
def carregar_modelo():
    with open(MODEL_PATH,  "rb") as f: modelo   = pickle.load(f)
    with open(ENC_PATH,    "rb") as f: encoders = pickle.load(f)
    with open(SCL_PATH,    "rb") as f: scaler   = pickle.load(f)
    return modelo, encoders, scaler

@st.cache_data
def carregar_dataset():
    return pd.read_csv(DATA_PATH)

# ─── Predição ──────────────────────────────────────────────────────────────────

def prever_risco(modelo, scaler, encoders, entrada: dict) -> dict:
    le_target = encoders["nivel_risco"]
    row = {
        "chuva_72h":             entrada["chuva_72h"],
        "umidade_solo":          entrada["umidade_solo"],
        "declividade":           entrada["declividade"],
        "distancia_agua":        entrada["distancia_agua"],
        "temperatura":           entrada["temperatura"],
        "tipo_solo":             encoders["tipo_solo"].transform([entrada["tipo_solo"]])[0],
        "tipo_pneu":             encoders["tipo_pneu"].transform([entrada["tipo_pneu"]])[0],
        "peso_equipamento":      entrada["peso_equipamento"],
        "hora_operacao":         entrada["hora_operacao"],
        "historico_atolamentos": entrada["historico_atolamentos"],
        "equipamento":           encoders["equipamento"].transform([entrada["equipamento"]])[0],
    }
    X          = scaler.transform([[row[f] for f in FEATURES]])
    classe_enc = modelo.predict(X)[0]
    proba      = modelo.predict_proba(X)[0]
    nivel      = le_target.inverse_transform([classe_enc])[0]
    probs      = {le_target.inverse_transform([i])[0]: round(float(p)*100, 1)
                  for i, p in enumerate(proba)}
    pesos      = {"BAIXO": 0, "MEDIO": 50, "ALTO": 100}
    score      = round(sum(probs[k]/100 * pesos[k] for k in probs), 1)
    return {"nivel": nivel, "score": score, "probs": probs}

# ─── Configuração da página ────────────────────────────────────────────────────

st.set_page_config(
    page_title="AgroRisk-AI",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS global ────────────────────────────────────────────────────────────────

st.markdown("""
<style>
    .metric-card {
        background: #1e1e2e;
        border-radius: 12px;
        padding: 20px 24px;
        margin-bottom: 12px;
    }
    .risk-badge-alto  { background:#e74c3c; color:white; padding:6px 16px;
                        border-radius:20px; font-weight:700; font-size:1.1rem; }
    .risk-badge-medio { background:#f39c12; color:white; padding:6px 16px;
                        border-radius:20px; font-weight:700; font-size:1.1rem; }
    .risk-badge-baixo { background:#27ae60; color:white; padding:6px 16px;
                        border-radius:20px; font-weight:700; font-size:1.1rem; }
    .score-number { font-size:3.5rem; font-weight:800; line-height:1; }
    .section-title { font-size:1.1rem; font-weight:600;
                     color:#aaa; text-transform:uppercase;
                     letter-spacing:1px; margin-bottom:8px; }
    div[data-testid="stSidebar"] { background:#111827; }

    /* Botão primário azul */
    div[data-testid="stFormSubmitButton"] > button,
    button[kind="primary"] {
        background-color: #3b82f6 !important;
        border-color: #3b82f6 !important;
        color: white !important;
    }
    div[data-testid="stFormSubmitButton"] > button:hover,
    button[kind="primary"]:hover {
        background-color: #2563eb !important;
        border-color: #2563eb !important;
    }

    .fonte-badge {
        display: inline-block;
        font-size: 0.65rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        padding: 2px 7px;
        border-radius: 4px;
        margin-bottom: 4px;
    }
</style>
""", unsafe_allow_html=True)

# ─── Login ─────────────────────────────────────────────────────────────────────
# Nada abaixo desta linha executa para quem não está autenticado:
# exigir_login() renderiza o formulário e chama st.stop().

authenticator, usuario = exigir_login()

# ─── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## AgroRisk-AI")
    st.markdown("*Previsão de risco de atolamento em operações agrícolas*")
    st.divider()

    pagina = st.radio(
        "Navegação",
        ["Previsão de Risco", "Visão Geral", "Métricas do Modelo"],
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("""
    **Níveis de risco:**
    - 🔴 **ALTO** — Operação suspensa
    - 🟡 **MÉDIO** — Cautela necessária
    - 🟢 **BAIXO** — Condições normais
    """)
    st.divider()
    st.caption("FIAP · Challenge Sompo · Sprint 2")
    st.divider()

render_usuario_sidebar(authenticator, usuario)

# ─── Carregamento ──────────────────────────────────────────────────────────────

try:
    modelo, encoders, scaler = carregar_modelo()
    df = carregar_dataset()
except FileNotFoundError:
    st.error("Modelo não encontrado. Execute primeiro: `python python/modelo_ml.py`")
    st.stop()

# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA 1 — PREVISÃO DE RISCO
# ══════════════════════════════════════════════════════════════════════════════

if pagina == "Previsão de Risco":

    st.title("Previsão de Risco de Atolamento")
    st.markdown(
        "Preencha os dados da operação para receber uma previsão de risco "
        "gerada pelo modelo de Machine Learning."
    )
    st.divider()

    # ── Painel IoT ─────────────────────────────────────────────────────────────
    st.markdown('<p class="section-title">Sensores IoT</p>', unsafe_allow_html=True)

    iot_col1, iot_col2, iot_col3, iot_col4, iot_col5 = st.columns([1.8, 1.6, 1.4, 1.1, 1.2])
    with iot_col1:
        st.markdown(
            "Escolha a **cidade da gleba** e busque o clima real na Open-Meteo, "
            "ou simule os sensores de campo."
        )
    with iot_col2:
        gleba_label = st.selectbox(
            "Cidade",
            [item["label"] for item in CIDADES_GLEBA],
            label_visibility="collapsed",
        )
        gleba = resolver_gleba(gleba_label)
    with iot_col3:
        cenario_iot = st.selectbox(
            "Cenário",
            ["aleatorio", "critico", "moderado", "seguro"],
            format_func=lambda x: {
                "aleatorio": "Aleatório",
                "critico":   "Crítico (alto risco)",
                "moderado":  "Moderado",
                "seguro":    "Seguro (baixo risco)",
            }[x],
            label_visibility="collapsed",
        )
    with iot_col4:
        if st.button("Ler sensores", type="secondary", use_container_width=True):
            st.session_state["iot"] = simular_leitura_iot(cenario_iot)
            st.session_state["clima_meta"] = {
                "origem_clima": "simulador",
                "cidade_ref": gleba["cidade"],
                "estado_ref": gleba["estado"],
                "latitude": gleba["latitude"],
                "longitude": gleba["longitude"],
            }
    with iot_col5:
        if st.button("Clima real", type="primary", use_container_width=True):
            with st.spinner(f"Buscando previsão em {gleba['label']}..."):
                coleta = ColetorFontes().coletar(
                    cenario=cenario_iot,
                    usar_clima_real=True,
                    cidade=gleba["cidade"],
                    estado=gleba["estado"],
                    latitude=gleba["latitude"],
                    longitude=gleba["longitude"],
                )
            iot_payload = dict(coleta.operacao)
            iot_payload["timestamp"] = coleta.metadata.get("timestamp")
            iot_payload["latitude"] = coleta.metadata.get("latitude")
            iot_payload["longitude"] = coleta.metadata.get("longitude")
            st.session_state["iot"] = iot_payload
            st.session_state["clima_meta"] = coleta.metadata
            st.session_state["clima_avisos"] = coleta.validacao.avisos
            if coleta.metadata.get("origem_clima") == "open-meteo":
                st.success(
                    f"Previsão de {gleba['label']}: "
                    f"{coleta.operacao['temperatura']}°C, "
                    f"chuva 72h {coleta.operacao['chuva_72h']} mm."
                )
            else:
                st.warning("Open-Meteo indisponível. Usando simulador (fallback).")

    iot = st.session_state.get("iot", None)
    clima_meta = st.session_state.get("clima_meta") or {}
    clima_real = clima_meta.get("origem_clima") == "open-meteo"
    fonte_clima = "API" if clima_real else "IoT"

    if iot:
        st.markdown("<br>", unsafe_allow_html=True)
        ic1, ic2, ic3, ic4, ic5 = st.columns(5)

        def sensor_card(col, label, valor, unidade, fonte):
            cor = {"IoT": "#3b82f6", "API": "#8b5cf6", "GPS": "#10b981"}[fonte]
            col.markdown(f"""
            <div style="border:1px solid {cor}; border-radius:10px;
                        padding:12px 16px; border-bottom:4px solid {cor};
                        display:flex; align-items:center; justify-content:space-between; gap:12px;">
                <div style="flex:1; min-width:0;">
                    <span style="display:inline-block; font-size:0.6rem; font-weight:700;
                                 text-transform:uppercase; letter-spacing:0.8px;
                                 padding:2px 6px; border-radius:4px;
                                 background:{cor}22; color:{cor}; margin-bottom:4px;">{fonte}</span>
                    <div style="font-size:0.78rem; color:#9ca3af; white-space:nowrap;
                                overflow:hidden; text-overflow:ellipsis;">{label}</div>
                </div>
                <div style="font-size:2rem; font-weight:800; color:#f9fafb;
                            line-height:1; white-space:nowrap;">
                    {valor}<span style="font-size:0.9rem; color:#6b7280; font-weight:400;"> {unidade}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        sensor_card(ic1, "Umidade do solo",  iot["umidade_solo"],   "%",  "IoT")
        sensor_card(ic2, "Temperatura",       iot["temperatura"],    "°C", fonte_clima)
        sensor_card(ic3, "Chuva 72h",         iot["chuva_72h"],      "mm", fonte_clima)
        sensor_card(ic4, "Dist. da água",     iot["distancia_agua"], "m",  "GPS")
        sensor_card(ic5, "Declividade",       iot["declividade"],    "°",  "IoT")

        origem = "Open-Meteo (clima real)" if clima_real else "simulador IoT"
        cidade = clima_meta.get("cidade_ref", COORDENADAS_PADRAO["cidade"])
        estado = clima_meta.get("estado_ref", COORDENADAS_PADRAO["estado"])
        ts_clima = clima_meta.get("timestamp_clima") or iot.get("timestamp")
        st.caption(
            f"Origem: **{origem}** · {cidade}/{estado} · "
            f"chuva 72h {iot['chuva_72h']} mm · {iot['temperatura']}°C · "
            f"leitura {ts_clima}"
        )
        if clima_real and clima_meta.get("umidade_relativa") is not None:
            st.caption(
                f"Umidade relativa do ar (Open-Meteo, não entra no modelo): "
                f"{clima_meta['umidade_relativa']}%"
            )
        for aviso in st.session_state.get("clima_avisos") or []:
            st.warning(aviso)

    st.divider()

    # ── Formulário + Resultado ─────────────────────────────────────────────────
    col_form, col_resultado = st.columns([1, 1], gap="large")

    with col_form:
        st.markdown('<p class="section-title">Dados da operação</p>', unsafe_allow_html=True)
        iot = st.session_state.get("iot", {})
        clima_real = (st.session_state.get("clima_meta") or {}).get("origem_clima") == "open-meteo"

        def _slider(valor, minimo, maximo, padrao):
            try:
                numero = int(float(valor))
            except (TypeError, ValueError):
                return padrao
            return max(minimo, min(maximo, numero))

        with st.form("form_predicao"):

            # ── Linha 1: seletores categóricos ──────────────────────────────
            s1, s2, s3 = st.columns(3)
            with s1:
                st.markdown("<span style='font-size:0.78rem; color:#9ca3af;'>Equipamento</span>", unsafe_allow_html=True)
                equipamento = st.selectbox("Equipamento", ["Trator", "Colheitadeira", "Pulverizador"], label_visibility="collapsed")
            with s2:
                st.markdown("<span style='font-size:0.78rem; color:#9ca3af;'>Tipo de solo</span>", unsafe_allow_html=True)
                tipo_solo = st.selectbox("Tipo de solo", ["argiloso", "franco", "arenoso"], label_visibility="collapsed", help="Argiloso = maior risco | Arenoso = menor risco")
            with s3:
                st.markdown("<span style='font-size:0.78rem; color:#9ca3af;'>Tipo de pneu</span>", unsafe_allow_html=True)
                tipo_pneu = st.selectbox("Tipo de pneu", ["padrao", "esteira", "alta_flutuacao"], label_visibility="collapsed", help="Esteira e alta flutuação reduzem o risco")

            st.markdown("<div style='margin-top:4px'></div>", unsafe_allow_html=True)

            # ── Linha 2: sliders ambientais (alto impacto) ───────────────────
            st.markdown("<span style='font-size:0.68rem; font-weight:600; text-transform:uppercase; letter-spacing:0.8px; color:#9ca3af;'>Fatores ambientais</span>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            with c1:
                chuva   = st.slider("Chuva 72h (mm)",    0, 100, _slider(iot.get("chuva_72h"), 0, 100, 50))
            with c2:
                umidade = st.slider("Umidade do solo (%)", 0, 100, _slider(iot.get("umidade_solo"), 0, 100, 55))
            with c3:
                dist_agua = st.slider("Dist. da água (m)", 5, 1000, _slider(iot.get("distancia_agua"), 5, 1000, 200))

            # ── Linha 3: sliders de terreno e operação ───────────────────────
            st.markdown("<span style='font-size:0.68rem; font-weight:600; text-transform:uppercase; letter-spacing:0.8px; color:#9ca3af;'>Terreno e operação</span>", unsafe_allow_html=True)
            c4, c5, c6, c7 = st.columns(4)
            with c4:
                decliv      = st.slider("Declividade (°)",  0,  20, _slider(iot.get("declividade"), 0, 20, 8))
            with c5:
                temperatura = st.slider("Temperatura (°C)", 10,  45, _slider(iot.get("temperatura"), 10, 45, 29))
            with c6:
                hora        = st.slider("Hora da operação",         8,  16, 12)
            with c7:
                historico   = st.slider("Histórico atolamentos",    0,   6,  2)

            # ── Linha 4: peso ────────────────────────────────────────────────
            pc1, pc2 = st.columns([1, 2])
            with pc1:
                peso = st.number_input("Peso do equipamento (kg)", 7000, 15000, 10000, step=500)

            if iot:
                origem_form = "Open-Meteo" if clima_real else "sensores simulados"
                st.caption(f"Sliders preenchidos por {origem_form}.")

            submitted = st.form_submit_button("Calcular Risco", use_container_width=True, type="primary")

    with col_resultado:
        st.markdown('<p class="section-title">Resultado da análise</p>', unsafe_allow_html=True)

        if submitted:
            if not papeis_tem_permissao(
                usuario["papeis"],
                Permissao.EXECUTAR_PREVISAO,
            ):
                st.error("Você não possui permissão para executar previsões.")
                st.stop()

            resultado = prever_risco(modelo, scaler, encoders, {
                "chuva_72h": chuva, "umidade_solo": umidade, "declividade": decliv,
                "distancia_agua": dist_agua, "temperatura": temperatura,
                "tipo_solo": tipo_solo, "tipo_pneu": tipo_pneu, "peso_equipamento": peso,
                "hora_operacao": hora, "historico_atolamentos": historico,
                "equipamento": equipamento,
            })
            nivel = resultado["nivel"]
            score = resultado["score"]
            probs = resultado["probs"]
            cor   = CORES[nivel]

            st.markdown(f"""
            <div style="background:{cor}22; border:2px solid {cor};
                        border-radius:16px; padding:24px; text-align:center;
                        margin-bottom:20px;">
                <div style="font-size:1.8rem; font-weight:800;
                            color:{cor}; margin:8px 0;">RISCO {nivel}</div>
                <div style="font-size:4rem; font-weight:900;
                            color:{cor}; line-height:1;">{score}</div>
                <div style="color:#aaa; font-size:0.9rem;">score de risco (0–100)</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("**Probabilidade por classe:**")
            for classe in ["ALTO", "MEDIO", "BAIXO"]:
                p = probs.get(classe, 0)
                st.progress(int(p), text=f"{ICONES[classe]} {classe}: {p}%")

            st.markdown("**Recomendação:**")
            recomendacoes = {
                "ALTO":  "**Operação não recomendada.** Solo saturado e/ou proximidade crítica de corpos d'água. Suspenda as atividades até melhora das condições climáticas.",
                "MEDIO": "**Prossiga com cautela.** Monitore a umidade do solo e reduza a velocidade em áreas inclinadas. Prefira pneus de esteira ou alta flutuação.",
                "BAIXO": "**Condições favoráveis para operação.** Mantenha monitoramento padrão e verifique o histórico da área antes de iniciar.",
            }
            bg_rec = {"ALTO": "#e74c3c22", "MEDIO": "#f39c1222", "BAIXO": "#27ae6022"}
            st.markdown(
                f'<div style="background:{bg_rec[nivel]}; border-radius:10px; '
                f'padding:14px 18px; margin-top:10px;">{recomendacoes[nivel]}</div>',
                unsafe_allow_html=True
            )

            if iot:
                st.markdown("---")
                st.caption(f"Análise gerada com dados dos sensores IoT ({iot['timestamp']}) + entrada manual.")

        else:
            st.info("Preencha os dados ao lado e clique em **Calcular Risco**.")
            st.markdown("---")
            st.markdown("**Referência rápida dos fatores de risco:**")
            ref = pd.DataFrame({
                "Variável":    ["Chuva 72h", "Umidade solo", "Dist. da água", "Declividade", "Tipo de solo"],
                "Baixo risco": ["0–40 mm",   "0–40%",  "> 400 m",  "0–5°",  "Arenoso"],
                "Risco médio": ["40–70 mm",  "40–70%", "100–400 m","5–12°", "Franco"],
                "Alto risco":  ["> 70 mm",   "> 70%",  "< 100 m",  "> 12°", "Argiloso"],
            })
            st.dataframe(ref, hide_index=True, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA 2 — VISÃO GERAL
# ══════════════════════════════════════════════════════════════════════════════

elif pagina == "Visão Geral":

    st.title("Visão Geral do Dataset")
    st.markdown(
        "Análise exploratória dos dados operacionais coletados. "
        f"**{len(df)} registros** com **{len(df.columns)} variáveis**."
    )
    st.divider()

    k1, k2, k3, k4 = st.columns(4)
    contagem = df["nivel_risco"].value_counts()
    k1.metric("Total de registros", len(df))
    k2.metric("🔴 Risco Alto",   contagem.get("ALTO",  0), delta=f"{contagem.get('ALTO', 0)/len(df)*100:.0f}%")
    k3.metric("🟡 Risco Médio",  contagem.get("MEDIO", 0), delta=f"{contagem.get('MEDIO',0)/len(df)*100:.0f}%")
    k4.metric("🟢 Risco Baixo",  contagem.get("BAIXO", 0), delta=f"{contagem.get('BAIXO',0)/len(df)*100:.0f}%")

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Distribuição por nível de risco")
        fig, ax = plt.subplots(figsize=(5, 3.5))
        ordem = ["ALTO", "MEDIO", "BAIXO"]
        vals  = [contagem.get(n, 0) for n in ordem]
        bars  = ax.bar(ordem, vals, color=[CORES[n] for n in ordem],
                       edgecolor="white", linewidth=1.5, width=0.5)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
                    str(v), ha="center", va="bottom", fontweight="bold")
        ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
        ax.tick_params(colors="white"); ax.spines[:].set_color("#333")
        ax.set_ylabel("Quantidade", color="white")
        st.pyplot(fig, use_container_width=True); plt.close()

    with col2:
        st.markdown("#### Umidade do solo por nível de risco")
        fig, ax = plt.subplots(figsize=(5, 3.5))
        grupos = [df[df["nivel_risco"]==n]["umidade_solo"].values for n in ["BAIXO","MEDIO","ALTO"]]
        bp = ax.boxplot(grupos, labels=["BAIXO","MEDIO","ALTO"],
                        patch_artist=True, medianprops={"color":"white","lw":2})
        for patch, cor in zip(bp["boxes"], [CORES["BAIXO"],CORES["MEDIO"],CORES["ALTO"]]):
            patch.set_facecolor(cor); patch.set_alpha(0.7)
        ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
        ax.tick_params(colors="white"); ax.spines[:].set_color("#333")
        ax.set_ylabel("Umidade do solo (%)", color="white")
        st.pyplot(fig, use_container_width=True); plt.close()

    col3, col4 = st.columns(2)

    with col3:
        st.markdown("#### Risco por tipo de solo")
        pivot = pd.crosstab(df["tipo_solo"], df["nivel_risco"])[["ALTO","MEDIO","BAIXO"]]
        fig, ax = plt.subplots(figsize=(5, 3.5))
        pivot.plot(kind="bar", ax=ax, stacked=True,
                   color=[CORES["ALTO"],CORES["MEDIO"],CORES["BAIXO"]],
                   edgecolor="white", linewidth=0.5)
        ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
        ax.tick_params(colors="white", axis="both"); ax.spines[:].set_color("#333")
        ax.set_ylabel("Qtd registros", color="white"); ax.set_xlabel("")
        ax.tick_params(axis="x", rotation=0)
        leg = ax.legend(title="Risco", facecolor="#1e1e2e", labelcolor="white", title_fontsize=9)
        leg.get_title().set_color("white")
        st.pyplot(fig, use_container_width=True); plt.close()

    with col4:
        st.markdown("#### Chuva vs. Distância da água")
        fig, ax = plt.subplots(figsize=(5, 3.5))
        for nivel in ["BAIXO","MEDIO","ALTO"]:
            sub = df[df["nivel_risco"]==nivel]
            ax.scatter(sub["distancia_agua"], sub["chuva_72h"],
                       c=CORES[nivel], label=nivel, alpha=0.6, s=30)
        ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
        ax.tick_params(colors="white"); ax.spines[:].set_color("#333")
        ax.set_xlabel("Distância da água (m)", color="white")
        ax.set_ylabel("Chuva 72h (mm)", color="white")
        leg = ax.legend(facecolor="#1e1e2e", labelcolor="white")
        st.pyplot(fig, use_container_width=True); plt.close()

    st.divider()

    with st.expander("Ver dados brutos"):
        filtro = st.multiselect(
            "Filtrar por nível de risco", ["ALTO","MEDIO","BAIXO"],
            default=["ALTO","MEDIO","BAIXO"]
        )
        df_filtrado = df[df["nivel_risco"].isin(filtro)]
        st.dataframe(
            df_filtrado.style.apply(
                lambda row: [f"background-color:{CORES.get(row['nivel_risco'],'')}33"]*len(row),
                axis=1
            ),
            use_container_width=True, height=350
        )
        st.caption(f"{len(df_filtrado)} registros exibidos")


# ══════════════════════════════════════════════════════════════════════════════
# PÁGINA 3 — MÉTRICAS DO MODELO
# ══════════════════════════════════════════════════════════════════════════════

elif pagina == "Métricas do Modelo":

    st.title("Validação do Modelo — Random Forest")
    st.markdown(
        "Avaliação estatística do modelo preditivo treinado. "
        "Métricas calculadas com divisão **80% treino / 20% teste** e "
        "**validação cruzada de 5 folds**."
    )
    st.divider()

    df_proc = df.copy()
    df_proc["tipo_solo"]   = encoders["tipo_solo"].transform(df_proc["tipo_solo"].astype(str))
    df_proc["tipo_pneu"]   = encoders["tipo_pneu"].transform(df_proc["tipo_pneu"].astype(str))
    df_proc["equipamento"] = encoders["equipamento"].transform(df_proc["equipamento"].astype(str))
    le_tgt = encoders["nivel_risco"]

    X = df_proc[FEATURES]
    y = le_tgt.transform(df_proc["nivel_risco"])

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    X_train_sc = encoders.get("_scaler_cache_", scaler.transform(X_train))
    X_test_sc  = scaler.transform(X_test)
    X_train_sc = scaler.transform(X_train)

    y_pred   = modelo.predict(X_test_sc)
    acuracia = accuracy_score(y_test, y_pred)
    labels   = le_tgt.classes_

    scores_cv = cross_val_score(modelo, X_train_sc, y_train, cv=5, scoring="accuracy")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Acurácia no teste",   f"{acuracia*100:.1f}%")
    m2.metric("Média CV (5-fold)",   f"{scores_cv.mean()*100:.1f}%")
    m3.metric("Desvio padrão CV",    f"± {scores_cv.std()*100:.1f}%")
    m4.metric("Registros de treino", X_train.shape[0])

    st.divider()

    col_cm, col_imp = st.columns(2)

    with col_cm:
        st.markdown("#### Matriz de Confusão")
        cm  = confusion_matrix(y_test, y_pred)
        fig, ax = plt.subplots(figsize=(5, 4))
        disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=labels)
        disp.plot(ax=ax, cmap="Blues", colorbar=False)
        ax.set_title(f"Acurácia: {acuracia*100:.1f}%", color="white", pad=12)
        ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
        ax.tick_params(colors="white")
        ax.xaxis.label.set_color("white"); ax.yaxis.label.set_color("white")
        ax.spines[:].set_color("#333")
        plt.setp(ax.get_xticklabels(), color="white")
        plt.setp(ax.get_yticklabels(), color="white")
        for text in ax.texts: text.set_color("black")
        st.pyplot(fig, use_container_width=True); plt.close()
        st.markdown("_Diagonal principal = acertos | Fora da diagonal = erros do modelo_")

    with col_imp:
        st.markdown("#### Importância das Variáveis")
        importancias = pd.Series(modelo.feature_importances_, index=FEATURES).sort_values(ascending=True)
        fig, ax = plt.subplots(figsize=(5, 4))
        cores_imp = [CORES["ALTO"] if v > 0.10 else "#3498db" for v in importancias.values]
        importancias.plot(kind="barh", ax=ax, color=cores_imp)
        ax.axvline(0.10, color="white", linestyle="--", alpha=0.4, lw=1)
        ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
        ax.tick_params(colors="white"); ax.spines[:].set_color("#333")
        ax.set_xlabel("Importância relativa", color="white")
        ax.set_title("Vermelho = acima de 10%", color="#aaa", fontsize=9)
        st.pyplot(fig, use_container_width=True); plt.close()

        top3 = importancias.sort_values(ascending=False).head(3)
        st.markdown("**Top 3 variáveis mais relevantes:**")
        for i, (feat, val) in enumerate(top3.items(), 1):
            st.markdown(f"{i}. **{feat}** — `{val*100:.1f}%` de importância")

    st.divider()

    st.markdown("#### Relatório de Classificação Completo")
    report_dict = classification_report(y_test, y_pred, target_names=labels, output_dict=True)
    report_df   = pd.DataFrame(report_dict).T.drop(index=["accuracy"], errors="ignore")
    report_df   = report_df[["precision","recall","f1-score","support"]].round(3)
    report_df["support"] = report_df["support"].astype(int, errors="ignore")

    def colorir_linha(row):
        if row.name in CORES:
            return [f"background-color:{CORES[row.name]}33"] * len(row)
        return [""] * len(row)

    st.dataframe(report_df.style.apply(colorir_linha, axis=1).format("{:.3f}"),
                 use_container_width=True)

    st.divider()

    st.markdown("#### Validação Cruzada (5-fold)")
    fig, ax = plt.subplots(figsize=(8, 2.8))
    cores_fold = [CORES["BAIXO"] if s >= 0.90 else CORES["MEDIO"] if s >= 0.80 else CORES["ALTO"]
                  for s in scores_cv]
    bars = ax.bar([f"Fold {i+1}" for i in range(5)], scores_cv,
                  color=cores_fold, edgecolor="white", linewidth=1, width=0.5)
    ax.axhline(scores_cv.mean(), color="white", linestyle="--", lw=1.5,
               label=f"Média: {scores_cv.mean()*100:.1f}%")
    ax.set_ylim(0.7, 1.05)
    for bar, s in zip(bars, scores_cv):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.005,
                f"{s*100:.1f}%", ha="center", va="bottom",
                color="white", fontsize=9, fontweight="bold")
    ax.set_facecolor("#0e1117"); fig.patch.set_facecolor("#0e1117")
    ax.tick_params(colors="white"); ax.spines[:].set_color("#333")
    ax.set_ylabel("Acurácia", color="white")
    leg = ax.legend(facecolor="#1e1e2e", labelcolor="white")
    st.pyplot(fig, use_container_width=True); plt.close()

    c1, c2, c3 = st.columns(3)
    c1.metric("Melhor fold",  f"{scores_cv.max()*100:.1f}%")
    c2.metric("Pior fold",    f"{scores_cv.min()*100:.1f}%")
    c3.metric("Variação",     f"{(scores_cv.max()-scores_cv.min())*100:.1f} pp")
