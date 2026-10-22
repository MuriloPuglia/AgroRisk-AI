# -*- coding: utf-8 -*-
"""
Administração: usuários da API, trilha de auditoria e estatísticas de uso.

Tudo aqui é leitura dos dados reais (security/auth/users.yaml e
auditoria.log). Criar ou alterar usuários por esta tela não é seguro
ainda: a API guarda os usuários em memória e reescreveria o arquivo,
desfazendo a mudança. Isso precisa de um endpoint na API.
"""

import os
from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st

from dashboard import ui
from security.audit.log_query import LogQueryService
from security.auth.user_repository import UserRepository
from security.rbac.roles import Permissao, papeis_tem_permissao

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
USERS_PATH = os.path.join(ROOT, "security", "auth", "users.yaml")
AUDITORIA_PATH = os.path.join(ROOT, "auditoria.log")

NOMES_EVENTO = {
    "login": "Login",
    "logout": "Logout",
    "falha_autenticacao": "Falha de login",
    "token_emitido": "Token emitido",
    "token_expirado": "Token expirado",
    "token_invalido": "Token inválido",
    "token_revogado": "Token revogado",
    "previsao_executada": "Previsão",
    "alerta_reconhecido": "Alerta reconhecido",
    "dados_alterados": "Dados alterados",
    "acesso_api": "Acesso à API",
    "acesso_negado": "Acesso negado",
    "rate_limit_excedido": "Bloqueio por tentativas",
    "usuario_criado": "Usuário criado",
    "usuario_alterado": "Usuário alterado",
    "usuario_desativado": "Usuário desativado",
    "erro": "Erro",
    "estatisticas": "Estatísticas",
}

usuario = ui.usuario_atual()
if not papeis_tem_permissao(usuario["papeis"], Permissao.PAINEL_ADMIN):
    ui.cabecalho("Administração")
    st.error("Só perfis de administrador abrem esta página.", icon=":material/lock:")
    st.stop()

ui.cabecalho(
    "Administração",
    "Usuários da API, trilha de auditoria e estatísticas de uso, lidos dos arquivos do servidor.",
)

usuarios = pd.DataFrame(UserRepository(arquivo=USERS_PATH).listar_usuarios().values()) \
    if os.path.exists(USERS_PATH) else pd.DataFrame()
consulta = LogQueryService(arquivo=AUDITORIA_PATH)
logs = pd.DataFrame(consulta.consultar(page_size=100_000)["logs"])
if not logs.empty:
    logs["quando"] = pd.to_datetime(logs["timestamp"], errors="coerce", utc=True)

agora = datetime.now(timezone.utc)
ultimas_24h = logs[logs["quando"] >= agora - timedelta(hours=24)] if not logs.empty else logs
logins_24h = int((ultimas_24h["tipo_evento"] == "login").sum()) if not logs.empty else 0
falhas_24h = int(ultimas_24h["tipo_evento"].isin(["falha_autenticacao", "rate_limit_excedido"]).sum()) \
    if not logs.empty else 0

k1, k2, k3, k4 = st.columns(4)
ativos = int(usuarios["ativo"].fillna(False).astype(bool).sum()) if not usuarios.empty else 0
k1.metric("Usuários da API", len(usuarios), f"{ativos} ativo(s)", delta_color="off", delta_arrow="off", border=True)
gestao = int(usuarios["role"].isin(["admin", "gestor"]).sum()) if not usuarios.empty else 0
k2.metric("Admins e gestores", gestao, border=True)
k3.metric("Logins", logins_24h, "últimas 24h", delta_color="off", delta_arrow="off", border=True)
k4.metric("Falhas de login", falhas_24h, "últimas 24h", delta_color="off", delta_arrow="off", border=True)

aba_usuarios, aba_auditoria, aba_estatisticas = st.tabs(["Usuários", "Auditoria", "Estatísticas"])

with aba_usuarios, ui.cartao("usuarios"):
    st.subheader("Usuários da API")
    if usuarios.empty:
        st.info("**Nenhum usuário cadastrado na API.** Crie os perfis padrão com o comando abaixo.",
                icon=":material/group_off:")
        st.code("python security/auth/criar_usuarios_padrao.py", language="bash")
    else:
        busca_col, perfil_col = st.columns([2, 1])
        busca = busca_col.text_input("Buscar por nome, login ou e-mail", placeholder="Ex.: gestor")
        perfis = sorted(usuarios["role"].dropna().unique())
        perfil = perfil_col.selectbox("Perfil", ["Todos"] + perfis,
                                      format_func=lambda p: p if p == "Todos" else ui.NOMES_PAPEL.get(p, p))
        tabela = usuarios.copy()
        if busca:
            alvo = tabela[["nome", "login", "email"]].astype(str).apply(
                lambda col: col.str.contains(busca, case=False, regex=False))
            tabela = tabela[alvo.any(axis=1)]
        if perfil != "Todos":
            tabela = tabela[tabela["role"] == perfil]
        st.dataframe(
            pd.DataFrame({
                "Nome": tabela["nome"],
                "Login": tabela["login"],
                "E-mail": tabela["email"],
                "Perfil": tabela["role"].map(lambda p: ui.NOMES_PAPEL.get(p, p)),
                "Status": tabela["ativo"].map({True: "Ativo", False: "Inativo"}),
                "Criado em": pd.to_datetime(tabela["criado_em"], errors="coerce").dt.strftime("%d/%m/%Y"),
            }),
            hide_index=True,
            width="stretch",
        )
        st.caption(
            "Somente leitura. Criar ou alterar usuários por aqui seria desfeito pela API, que mantém "
            "os usuários em memória; isso depende de um endpoint de gestão na API."
        )

with aba_auditoria, ui.cartao("auditoria"):
    st.subheader("Trilha de auditoria")
    if logs.empty:
        st.info("**Ainda não há eventos de auditoria.** Eles aparecem aqui assim que alguém entrar no sistema.",
                icon=":material/receipt_long:")
    else:
        f1, f2, f3 = st.columns([1.2, 1.2, 1])
        tipos = sorted(logs["tipo_evento"].dropna().unique())
        tipo = f1.selectbox("Tipo de evento", ["Todos"] + tipos,
                            format_func=lambda t: t if t == "Todos" else NOMES_EVENTO.get(t, t))
        quem = f2.text_input("Usuário", placeholder="login ou id")
        resultado = f3.selectbox("Resultado", ["Todos", "Sucesso", "Falha"])
        filtrado = logs
        if tipo != "Todos":
            filtrado = filtrado[filtrado["tipo_evento"] == tipo]
        if quem:
            filtrado = filtrado[filtrado["usuario_id"].astype(str).str.contains(quem, case=False, regex=False)]
        if resultado != "Todos":
            filtrado = filtrado[filtrado["sucesso"] == (resultado == "Sucesso")]
        recentes = filtrado.head(200)
        st.dataframe(
            pd.DataFrame({
                "Quando": recentes["quando"].dt.tz_convert("America/Sao_Paulo").dt.strftime("%d/%m %H:%M:%S"),
                "Evento": recentes["tipo_evento"].map(lambda t: NOMES_EVENTO.get(t, t)),
                "Usuário": recentes["usuario_id"].fillna("—"),
                "Recurso": recentes["recurso_acessado"].fillna(""),
                "IP": recentes["ip_origem"].fillna(""),
                "Resultado": recentes["sucesso"].map({True: "Sucesso", False: "Falha"}),
            }),
            hide_index=True,
            width="stretch",
            height=420,
        )
        st.caption(f"Mostrando {len(recentes)} de {len(filtrado)} evento(s), do mais recente para o mais antigo.")

with aba_estatisticas, ui.cartao("estatisticas"):
    st.subheader("Eventos por tipo")
    if logs.empty:
        st.caption("Sem eventos registrados ainda.")
    else:
        resumo = consulta.estatisticas()
        por_tipo = (
            pd.Series(resumo["por_tipo"], name="Eventos")
            .rename(index=lambda t: NOMES_EVENTO.get(t, t))
            .sort_values(ascending=False)
        )
        s1, s2, s3 = st.columns(3)
        s1.metric("Eventos registrados", resumo["total_eventos"])
        s2.metric("Com falha", resumo["por_resultado"]["falha"])
        s3.metric("Usuários distintos", resumo["usuarios_ativos"])
        st.bar_chart(por_tipo, horizontal=True, color=ui.VERDE, height=360)
