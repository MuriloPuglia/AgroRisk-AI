# -*- coding: utf-8 -*-
"""Previsão de risco: o operador informa a operação e recebe o nível de risco."""

import html

import pandas as pd
import streamlit as st

from dashboard import ui
from dashboard.modelo import carregar_modelo, prever_risco
from integracao.coletor import ColetorFontes
from integracao.contrato import CIDADES_GLEBA, COORDENADAS_PADRAO, resolver_gleba
from integracao.simuladores.iot_sensores import simular_leitura_iot
from security.rbac.roles import Permissao, papeis_tem_permissao

NOMES_SOLO = {"argiloso": "Argiloso", "franco": "Franco", "arenoso": "Arenoso"}
NOMES_PNEU = {"padrao": "Padrão", "esteira": "Esteira", "alta_flutuacao": "Alta flutuação"}
NOMES_CENARIO = {
    "aleatorio": "Aleatório",
    "critico": "Crítico (alto risco)",
    "moderado": "Moderado",
    "seguro": "Seguro (baixo risco)",
}
RECOMENDACOES = {
    "ALTO": (
        "Suspenda a operação",
        "Solo saturado ou água muito próxima. Retome só depois que as condições melhorarem.",
    ),
    "MEDIO": (
        "Opere com cautela",
        "Monitore a umidade do solo e reduza a velocidade nas áreas inclinadas. "
        "Se puder, use pneu de esteira ou de alta flutuação.",
    ),
    "BAIXO": (
        "Condições favoráveis",
        "Mantenha o monitoramento padrão e confira o histórico da área antes de começar.",
    ),
}
_ALERTA = {"ALTO": st.error, "MEDIO": st.warning, "BAIXO": st.success}
_ICONE_ALERTA = {"ALTO": ":material/block:", "MEDIO": ":material/warning:", "BAIXO": ":material/check_circle:"}

usuario = ui.usuario_atual()

ui.cabecalho(
    "Previsão de risco de atolamento",
    "Informe as condições da operação. O modelo Random Forest devolve o nível de risco e o score em segundos.",
)

try:
    modelo, encoders, scaler = carregar_modelo()
except FileNotFoundError:
    ui.estado_vazio(
        "model_training",
        "O modelo ainda não foi treinado",
        "Os arquivos do Random Forest não estão na pasta <code>models/</code>. "
        "Treine o modelo uma vez e volte aqui.",
        comando="python python/modelo_ml.py",
    )
    st.stop()

# ─── Sensores e clima ──────────────────────────────────────────────────────────

with ui.cartao("sensores"):
    texto, cidade_col, cenario_col, ler_col, clima_col = st.columns(
        [2.0, 1.4, 1.4, 1.35, 1.2], vertical_alignment="bottom"
    )
    with texto:
        st.markdown(
            "**:material/sensors: Sensores e clima**  \n"
            "Preencha os fatores ambientais com o clima real da cidade ou com uma leitura simulada dos sensores."
        )
    with cidade_col:
        gleba_label = st.selectbox("Cidade da gleba", [item["label"] for item in CIDADES_GLEBA])
        gleba = resolver_gleba(gleba_label)
    with cenario_col:
        cenario_iot = st.selectbox(
            "Cenário do sensor",
            list(NOMES_CENARIO),
            format_func=NOMES_CENARIO.get,
        )
    with ler_col:
        ler_sensores = st.button("Ler sensores", icon=":material/memory:", width="stretch")
    with clima_col:
        buscar_clima = st.button("Clima real", icon=":material/cloud_download:", width="stretch")

if ler_sensores:
    st.session_state["iot"] = simular_leitura_iot(cenario_iot)
    st.session_state["clima_meta"] = {
        "origem_clima": "simulador",
        "cidade_ref": gleba["cidade"],
        "estado_ref": gleba["estado"],
        "latitude": gleba["latitude"],
        "longitude": gleba["longitude"],
    }
    st.session_state.pop("clima_avisos", None)

if buscar_clima:
    with st.spinner(f"Buscando a previsão do tempo em {gleba['label']}..."):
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
            f"**Clima de {gleba['label']} carregado.** "
            f"{coleta.operacao['temperatura']} °C e {coleta.operacao['chuva_72h']} mm de chuva nas últimas 72h.",
            icon=":material/cloud_done:",
        )
    else:
        st.warning(
            "**Open-Meteo indisponível.** Preenchi os campos com uma leitura simulada dos sensores.",
            icon=":material/cloud_off:",
        )

iot = st.session_state.get("iot") or {}
clima_meta = st.session_state.get("clima_meta") or {}
clima_real = clima_meta.get("origem_clima") == "open-meteo"

if iot:
    fonte_clima = "Open-Meteo" if clima_real else "IoT"
    leituras = [
        ("Umidade do solo", iot["umidade_solo"], "%", "IoT"),
        ("Temperatura", iot["temperatura"], "°C", fonte_clima),
        ("Chuva 72h", iot["chuva_72h"], "mm", fonte_clima),
        ("Distância da água", iot["distancia_agua"], "m", "GPS"),
        ("Declividade", iot["declividade"], "°", "IoT"),
    ]
    for coluna, (rotulo, valor, unidade, fonte) in zip(st.columns(5), leituras):
        coluna.metric(f"{rotulo} · {fonte}", f"{valor} {unidade}", border=True)

    origem = "Open-Meteo (clima real)" if clima_real else "simulador de sensores"
    cidade = clima_meta.get("cidade_ref", COORDENADAS_PADRAO["cidade"])
    estado = clima_meta.get("estado_ref", COORDENADAS_PADRAO["estado"])
    leitura_em = clima_meta.get("timestamp_clima") or iot.get("timestamp")
    detalhe = f"Origem: {origem} · {cidade}/{estado} · leitura de {leitura_em}"
    if clima_real and clima_meta.get("umidade_relativa") is not None:
        detalhe += f" · umidade do ar {clima_meta['umidade_relativa']}% (não entra no modelo)"
    st.caption(detalhe)
    for aviso in st.session_state.get("clima_avisos") or []:
        st.warning(aviso, icon=":material/info:")


def _slider(valor, minimo, maximo, padrao):
    try:
        numero = int(float(valor))
    except (TypeError, ValueError):
        return padrao
    return max(minimo, min(maximo, numero))


# ─── Formulário e resultado ────────────────────────────────────────────────────

col_form, col_resultado = st.columns(2, gap="large")

with col_form:
    with st.form("form_predicao"):
        st.subheader("Dados da operação")
        s1, s2, s3 = st.columns(3)
        equipamento = s1.selectbox("Equipamento", ["Trator", "Colheitadeira", "Pulverizador"])
        tipo_solo = s2.selectbox(
            "Tipo de solo", list(NOMES_SOLO), format_func=NOMES_SOLO.get,
            help="Argiloso aumenta o risco; arenoso reduz.",
        )
        tipo_pneu = s3.selectbox(
            "Tipo de pneu", list(NOMES_PNEU), format_func=NOMES_PNEU.get,
            help="Esteira e alta flutuação reduzem o risco.",
        )

        ui.rotulo("Fatores ambientais")
        c1, c2, c3 = st.columns(3)
        chuva = c1.slider("Chuva 72h (mm)", 0, 100, _slider(iot.get("chuva_72h"), 0, 100, 50))
        umidade = c2.slider("Umidade do solo (%)", 0, 100, _slider(iot.get("umidade_solo"), 0, 100, 55))
        dist_agua = c3.slider("Distância da água (m)", 5, 1000, _slider(iot.get("distancia_agua"), 5, 1000, 200))

        ui.rotulo("Terreno e operação")
        c4, c5 = st.columns(2)
        decliv = c4.slider("Declividade (°)", 0, 20, _slider(iot.get("declividade"), 0, 20, 8))
        temperatura = c5.slider("Temperatura (°C)", 10, 45, _slider(iot.get("temperatura"), 10, 45, 29))
        c6, c7 = st.columns(2)
        hora = c6.slider("Hora da operação", 8, 16, 12)
        historico = c7.slider("Atolamentos na área", 0, 6, 2)

        peso_col, _ = st.columns([1, 2])
        peso = peso_col.number_input("Peso do equipamento (kg)", 7000, 15000, 10000, step=500)

        if iot:
            st.caption(
                "Fatores ambientais preenchidos pelo "
                + ("clima real da Open-Meteo." if clima_real else "simulador de sensores.")
            )

        submitted = st.form_submit_button(
            "Calcular risco", icon=":material/calculate:", type="primary", width="stretch"
        )

with col_resultado:
    with ui.cartao("resultado"):
        if submitted and not papeis_tem_permissao(usuario["papeis"], Permissao.EXECUTAR_PREVISAO):
            st.subheader("Resultado")
            st.error("Seu perfil não pode executar previsões.", icon=":material/lock:")
            st.stop()

        if submitted:
            resultado = prever_risco(modelo, scaler, encoders, {
                "chuva_72h": chuva, "umidade_solo": umidade, "declividade": decliv,
                "distancia_agua": dist_agua, "temperatura": temperatura,
                "tipo_solo": tipo_solo, "tipo_pneu": tipo_pneu, "peso_equipamento": peso,
                "hora_operacao": hora, "historico_atolamentos": historico,
                "equipamento": equipamento,
            })
            nivel = ui.normalizar_nivel(resultado["nivel"])
            score = resultado["score"]
            probs = resultado["probs"]

            titulo, selo = st.columns([3, 1], vertical_alignment="center")
            titulo.subheader("Resultado")
            with selo:
                ui.badge_risco(nivel)

            inteiro, _, decimal = f"{score:.1f}".partition(".")
            barras = "".join(
                f"""
                <div style="display:flex;align-items:center;gap:10px;font-size:13px;margin:6px 0">
                  <span style="width:52px;color:{ui.TEXTO_APOIO}">{ui.NOMES_RISCO[classe]}</span>
                  <div style="flex:1;height:8px;border-radius:4px;background:#EEF2EC;overflow:hidden">
                    <div style="width:{probs.get(classe, 0)}%;height:100%;background:{ui.CORES_RISCO[classe]}"></div>
                  </div>
                  <span style="width:48px;text-align:right;font-weight:600">{probs.get(classe, 0):.0f}%</span>
                </div>"""
                for classe in ("ALTO", "MEDIO", "BAIXO")
            )
            st.html(
                f"""
                <div style="display:flex;align-items:flex-end;gap:16px;margin:4px 0 14px">
                  <div style="font-size:56px;font-weight:600;line-height:1;font-variant-numeric:tabular-nums">
                    {html.escape(inteiro)}<span style="font-size:22px;color:{ui.TEXTO_APOIO};font-weight:500">,{html.escape(decimal)}</span>
                  </div>
                  <div style="font-size:13px;color:{ui.TEXTO_APOIO};padding-bottom:8px">score de 0 a 100</div>
                </div>
                {barras}
                """
            )
            cabeca, corpo = RECOMENDACOES[nivel]
            _ALERTA[nivel](f"**{cabeca}.** {corpo}", icon=_ICONE_ALERTA[nivel])
            if iot:
                st.caption(f"Análise com a leitura dos sensores de {iot.get('timestamp')} e os dados informados.")
        else:
            st.subheader("Resultado")
            st.info(
                "Preencha os dados da operação e clique em **Calcular risco**.",
                icon=":material/arrow_back:",
            )

    with st.expander("Faixas de referência dos fatores de risco", expanded=not submitted):
        referencia = pd.DataFrame({
            "Fator": ["Chuva 72h", "Umidade do solo", "Distância da água", "Declividade", "Tipo de solo"],
            "Baixo": ["0 a 40 mm", "0 a 40%", "mais de 400 m", "0 a 5°", "Arenoso"],
            "Médio": ["40 a 70 mm", "40 a 70%", "100 a 400 m", "5 a 12°", "Franco"],
            "Alto": ["acima de 70 mm", "acima de 70%", "menos de 100 m", "acima de 12°", "Argiloso"],
        })
        st.dataframe(referencia, hide_index=True, width="stretch")
