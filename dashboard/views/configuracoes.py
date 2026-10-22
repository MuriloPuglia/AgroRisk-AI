# -*- coding: utf-8 -*-
"""
Configurações: como o sistema está montado agora.

Mostra os valores que o sistema usa de fato e o estado real das
integrações. Nada aqui é gravado pela tela: limiares e conexões vêm do
código e do `.env`, e mudar isso pela interface sem persistir seria
enganoso.
"""

import requests
import streamlit as st

from backend.config import settings
from dashboard import ui
from security.auth.rate_limiter import rate_limiter

CORTE_BAIXO = 30
CORTE_ALTO = 70


@st.cache_data(ttl=30, show_spinner=False)
def status_api(url: str) -> bool:
    try:
        return requests.get(f"{url.rstrip('/')}/health", timeout=2).ok
    except requests.RequestException:
        return False


def linha_status(nome: str, detalhe: str, estado: str, cor: str) -> None:
    texto, selo = st.columns([3, 1], vertical_alignment="center")
    texto.markdown(f"**{nome}**  \n:gray[{detalhe}]")
    with selo:
        st.badge(estado, color=cor)


ui.cabecalho(
    "Configurações",
    "Limiares de risco, integrações e regras de alerta em uso. "
    "Estes valores vêm do código e do arquivo .env do servidor.",
)

aba_limiares, aba_fontes, aba_regras = st.tabs(["Limiares de risco", "Fontes e APIs", "Regras de alerta"])

with aba_limiares, ui.cartao("limiares"):
    st.subheader("Faixas do score")
    st.markdown(
        f":gray[O score vai de 0 a 100. Até {CORTE_BAIXO} é risco baixo, acima de {CORTE_ALTO} é risco alto.]"
    )
    st.html(
        f"""
        <div style="display:flex;height:14px;border-radius:7px;overflow:hidden;margin:8px 0 6px">
          <div style="width:{CORTE_BAIXO}%;background:{ui.CORES_RISCO['BAIXO']}"></div>
          <div style="width:{CORTE_ALTO - CORTE_BAIXO}%;background:{ui.CORES_RISCO['MEDIO']}"></div>
          <div style="width:{100 - CORTE_ALTO}%;background:{ui.CORES_RISCO['ALTO']}"></div>
        </div>
        <div style="display:flex;justify-content:space-between;font-size:13px;color:{ui.TEXTO_APOIO}">
          <span>Baixo · 0 a {CORTE_BAIXO}</span>
          <span>Médio · {CORTE_BAIXO + 1} a {CORTE_ALTO}</span>
          <span>Alto · {CORTE_ALTO + 1} a 100</span>
        </div>
        """
    )
    st.caption(
        "Estes cortes classificam os relatórios por equipamento e região. Na Previsão, o nível "
        "vem direto da classe prevista pelo modelo; o score mostra a confiança."
    )

with aba_fontes, ui.cartao("fontes"):
    st.subheader("Integrações")
    api_ok = status_api(settings.api_base_url)
    linha_status("API AgroRisk", settings.api_base_url,
                 "Conectada" if api_ok else "Fora do ar", "green" if api_ok else "red")
    oracle_ok = bool(settings.oracle_dsn and settings.oracle_user)
    linha_status(
        "Banco Oracle",
        f"DSN {settings.oracle_dsn}" if oracle_ok else "sem ORACLE_DSN / ORACLE_USER no .env",
        "Configurado" if oracle_ok else "Não configurado",
        "green" if oracle_ok else "gray",
    )
    linha_status("Open-Meteo", "clima real por cidade, consultado sob demanda na Previsão", "Sob demanda", "gray")
    linha_status("Sensores IoT", "leituras simuladas nesta demonstração", "Simulado", "orange")
    if st.button("Verificar de novo", icon=":material/refresh:"):
        status_api.clear()
        st.rerun()

with aba_regras, ui.cartao("regras"):
    st.subheader("Regras em vigor")
    st.markdown(
        f"""
- **Alerta gerado** para toda operação classificada como risco alto.
- **Reconhecimento** de alerta só pelo perfil gestor, com usuário e horário gravados.
- **Bloqueio de login** depois de {rate_limiter.max_tentativas} tentativas erradas em
  {rate_limiter.janela_minutos} minutos, por IP.
- **Auditoria** de login, logout, previsões e acessos negados no arquivo `auditoria.log`.
"""
    )
