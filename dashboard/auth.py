# -*- coding: utf-8 -*-
"""
Autenticação do dashboard AgroRisk-AI.

Usa `streamlit-authenticator`: senhas com hash bcrypt e sessão mantida
em cookie assinado — o usuário continua logado depois de um F5.

As credenciais ficam em `dashboard/config_auth.yaml`, que **não** vai para
o repositório. Crie o seu com `python setup_projeto.py --usuario`.

Atenção: a lib reescreve esse arquivo para registrar as tentativas falhas,
e a reescrita descarta comentários. Não guarde anotações nele.
"""

from __future__ import annotations

import os
import sys
import time
from typing import Any, Dict

import streamlit as st
import streamlit_authenticator as stauth
import yaml
from yaml.loader import SafeLoader

# Adicionar raiz do projeto ao path para imports
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from security.audit.logger import audit_logger, TipoEvento
from security.auth.rate_limiter import rate_limiter
from security.auth.jwt_handler import JWTHandler
from security.rbac.roles import Perfil, Permissao, usuario_tem_permissao
from backend.config import settings

AQUI = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(AQUI, "config_auth.yaml")
EXEMPLO_PATH = os.path.join(AQUI, "config_auth.example.yaml")

MAX_TENTATIVAS = 5


def _obter_ip_cliente() -> str:
    """
    IP de quem acessa o dashboard, para o limite de tentativas por IP.

    Atrás de um proxy, o Streamlit vê o IP do proxy; nesse caso todos os
    acessos dividem o mesmo limite.
    """
    try:
        ip = st.context.ip_address
    except Exception:
        ip = None
    if not isinstance(ip, str) or not ip:
        return st.session_state.get("client_ip", "unknown")
    return ip


def carregar_config(caminho: str | None = None) -> Dict[str, Any]:
    """Lê o YAML de credenciais e valida a estrutura mínima."""
    arquivo = caminho or CONFIG_PATH

    if not os.path.exists(arquivo):
        raise FileNotFoundError(
            f"Arquivo de credenciais não encontrado: {arquivo}\n"
            f"Copie {os.path.basename(EXEMPLO_PATH)} para "
            f"{os.path.basename(arquivo)} e defina os usuários."
        )

    with open(arquivo, encoding="utf-8") as fp:
        config = yaml.load(fp, Loader=SafeLoader)

    if not config or "credentials" not in config or "cookie" not in config:
        raise ValueError(
            f"{os.path.basename(arquivo)} precisa das seções "
            "`credentials` e `cookie`."
        )

    return config


def criar_authenticator(caminho: str | None = None) -> stauth.Authenticate:
    """
    Monta o objeto de autenticação.

    Passamos o *caminho* do arquivo, e não o dicionário de credenciais, de
    propósito: só com o caminho a lib persiste o contador de tentativas
    falhas no YAML. Como o Streamlit reexecuta o script inteiro a cada
    interação, um dicionário em memória seria recriado a cada tentativa e
    o limite de `MAX_TENTATIVAS` nunca chegaria a acumular.
    """
    arquivo = caminho or CONFIG_PATH
    cookie = carregar_config(arquivo)["cookie"]

    return stauth.Authenticate(
        arquivo,
        cookie["name"],
        cookie["key"],
        cookie.get("expiry_days", 1),
    )


def _usuario_da_sessao() -> Dict[str, Any]:
    return {
        "username": st.session_state.get("username"),
        "nome": st.session_state.get("name"),
        "email": st.session_state.get("email"),
        "papeis": st.session_state.get("roles") or [],
    }


def autenticar() -> tuple[stauth.Authenticate | None, Dict[str, Any] | None]:
    """
    Diz quem está logado nesta sessão, sem desenhar nada.

    Returns:
        O authenticator (para o botão Sair e para a tela de login) e o
        usuário logado, ou None quando ninguém entrou ainda. O
        authenticator vem None quando o `config_auth.yaml` está inválido;
        a tela de login explica o problema.
    """
    try:
        authenticator = criar_authenticator()
    except (FileNotFoundError, ValueError):
        return None, None

    if st.session_state.get("authentication_status"):
        return authenticator, _usuario_da_sessao()
    return authenticator, None


def tela_login(authenticator: stauth.Authenticate | None) -> None:
    """
    Card de login centralizado. Também restaura a sessão pelo cookie:
    quem já entrou antes não vê o formulário, só um instante da marca.
    """
    from dashboard import ui

    ui.aplicar_estilo_login()
    _, meio, _ = st.columns([1, 0.9, 1])
    with meio:
        with st.container(horizontal_alignment="center"):
            st.image(ui.LOGO_ICONE, width=52)
        st.html(
            """
            <div class="ar-marca">
              <div class="ar-marca-nome">AgroRisk-AI</div>
              <div class="ar-marca-sub">Previsão de risco de atolamento em operações agrícolas</div>
            </div>
            """
        )
        card = ui.cartao("login")
        st.html(
            '<div class="ar-rodape-login">FIAP · Challenge Sompo Seguros · '
            "Ambiente de demonstração</div>"
        )

    with card:
        if authenticator is None:
            try:
                criar_authenticator()
            except (FileNotFoundError, ValueError) as erro:
                st.error(
                    f"**O acesso ao dashboard ainda não foi configurado.**\n\n{erro}",
                    icon=":material/settings:",
                )
            st.stop()

        ip_cliente = _obter_ip_cliente()
        if rate_limiter.esta_bloqueado(ip_cliente):
            minutos = max(1, rate_limiter.tempo_bloqueio_restante(ip_cliente))
            audit_logger.registrar_evento(
                tipo_evento=TipoEvento.RATE_LIMIT_EXCEDIDO,
                usuario_id=None,
                ip_origem=ip_cliente,
                recurso_acessado="dashboard/login",
                sucesso=False,
                detalhes={
                    "motivo": "IP bloqueado por muitas tentativas",
                    "minutos_restantes": minutos,
                },
            )
            st.subheader("Entrar")
            st.error(
                f"**Acesso bloqueado por {minutos} minuto(s).**\n\n"
                f"Foram {rate_limiter.max_tentativas} tentativas seguidas com senha errada. "
                "Se esqueceu a senha, fale com o administrador.",
                icon=":material/lock_clock:",
            )
            st.stop()

        try:
            authenticator.login(
                location="main",
                max_login_attempts=MAX_TENTATIVAS,
                clear_on_submit=True,
                fields={
                    "Form name": "Entrar",
                    "Username": "Usuário",
                    "Password": "Senha",
                    "Login": "Entrar",
                },
            )
        except stauth.LoginError:
            st.error(
                "**Esta conta foi bloqueada por excesso de tentativas.**\n\n"
                "Peça ao administrador para zerar o contador de falhas do usuário "
                "no `dashboard/config_auth.yaml`.",
                icon=":material/lock:",
            )
            st.stop()

        status = st.session_state.get("authentication_status")

        if status is False:
            username = st.session_state.get("username") or "desconhecido"
            audit_logger.registrar_evento(
                tipo_evento=TipoEvento.FALHA_AUTENTICACAO,
                usuario_id=username,
                ip_origem=ip_cliente,
                recurso_acessado="dashboard/login",
                sucesso=False,
                detalhes={"motivo": "Credenciais inválidas"},
            )
            rate_limiter.registrar_tentativa(ip_cliente)
            restantes = rate_limiter.tentativas_restantes(ip_cliente)
            aviso = (
                f"Você ainda tem {restantes} tentativa(s) antes do bloqueio de "
                f"{rate_limiter.janela_minutos} minutos."
                if restantes
                else "A próxima tentativa só será liberada depois do bloqueio."
            )
            st.error(f"**Usuário ou senha incorretos.**\n\n{aviso}", icon=":material/error:")
            return

        if status:
            # Login pelo formulário ou sessão restaurada pelo cookie.
            if not st.session_state.get("_login_auditado"):
                audit_logger.registrar_evento(
                    tipo_evento=TipoEvento.LOGIN,
                    usuario_id=st.session_state.get("username"),
                    ip_origem=ip_cliente,
                    recurso_acessado="dashboard/login",
                    sucesso=True,
                )
                st.session_state["_login_auditado"] = True
            rate_limiter.resetar_tentativas(ip_cliente)
            # No login pelo formulário a lib acabou de mandar o componente que
            # grava o cookie; um rerun imediato o descarta e o F5 seguinte pede
            # login de novo. Quem voltou pelo cookie não precisa esperar.
            nome_cookie = authenticator.cookie_controller.cookie_model.cookie_name
            if nome_cookie not in st.context.cookies:
                time.sleep(1)
            st.rerun()


def criar_token_api(usuario: Dict[str, Any], papel_requerido: str | None = None) -> str | None:
    """Assina no servidor um JWT baseado na sessão Streamlit autenticada."""
    username = usuario.get("username")
    papeis = {str(papel).strip().lower() for papel in usuario.get("papeis", [])}
    if not username:
        return None

    if papel_requerido is not None:
        papel = papel_requerido.strip().lower()
        if papel not in papeis:
            return None
        try:
            perfil = Perfil(papel)
        except ValueError:
            return None
        if papel == "gestor" and not usuario_tem_permissao(perfil, Permissao.RECONHECER_ALERTA):
            return None
    else:
        perfil = None
        for papel in papeis:
            try:
                candidato = Perfil(papel)
            except ValueError:
                continue
            if usuario_tem_permissao(candidato, Permissao.ACESSAR_DASHBOARD):
                perfil = candidato
                break
        if perfil is None:
            return None

    return JWTHandler(settings.jwt_secret_key).criar_access_token(
        {"sub": str(username), "role": perfil.value}
    )


def render_usuario_sidebar(
    authenticator: stauth.Authenticate,
    usuario: Dict[str, Any],
) -> None:
    """Rodapé do menu: avatar, nome, perfil e o botão Sair."""
    from dashboard import ui

    with st.sidebar:
        ui.bloco_usuario(usuario.get("nome") or usuario.get("username"), usuario.get("papeis") or [])

    if st.sidebar.button("Sair", icon=":material/logout:", width="stretch"):
        # Registrar logout em auditoria
        ip_cliente = _obter_ip_cliente()
        
        audit_logger.registrar_evento(
            tipo_evento=TipoEvento.LOGOUT,
            usuario_id=usuario.get("username"),
            ip_origem=ip_cliente,
            recurso_acessado="dashboard/logout",
            sucesso=True,
        )
        
        # "unrendered" encerra a sessão na hora e apaga o cookie. Os outros
        # modos só desenham um segundo botão, que nunca chega a ser clicado
        # porque este `if` já consumiu o clique.
        authenticator.logout(location="unrendered")
        for chave in ("usuario", "_login_auditado"):
            st.session_state.pop(chave, None)
        # O cookie só é apagado quando o navegador executa o componente que a
        # lib acabou de enviar. Um `st.rerun()` imediato o descarta e o F5
        # seguinte reautentica o usuário pelo cookie, então damos um instante.
        time.sleep(1)
        st.rerun()
