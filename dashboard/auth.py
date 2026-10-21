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
    Obtém o IP do cliente no contexto do Streamlit.
    
    Returns:
        IP do cliente ou 'unknown' se não disponível.
    """
    # Streamlit não expõe o IP diretamente, então usamos placeholder
    # Em produção, isso viria do proxy/load balancer
    return st.session_state.get("client_ip", "unknown")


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


def exigir_login() -> tuple[stauth.Authenticate, Dict[str, Any]]:
    """
    Bloqueia o script até o usuário autenticar.

    Renderiza o formulário de login e interrompe a execução (`st.stop()`)
    enquanto a autenticação não for bem-sucedida. Só retorna para quem
    passou pelo login.

    Implementa rate limiting e auditoria de eventos de login.

    Returns:
        Tupla com o authenticator (necessário para o botão de logout) e
        os dados do usuário logado.
    """
    ip_cliente = _obter_ip_cliente()
    
    # Verificar rate limiting ANTES de tentar autenticar
    if rate_limiter.esta_bloqueado(ip_cliente):
        tempo_restante = rate_limiter.tempo_bloqueio_restante(ip_cliente)
        
        audit_logger.registrar_evento(
            tipo_evento=TipoEvento.RATE_LIMIT_EXCEDIDO,
            usuario_id=None,
            ip_origem=ip_cliente,
            recurso_acessado="dashboard/login",
            sucesso=False,
            detalhes={
                "motivo": "IP bloqueado por muitas tentativas",
                "minutos_restantes": tempo_restante,
            }
        )
        
        st.error(
            f"⚠️ Muitas tentativas de login. "
            f"Tente novamente em {tempo_restante} minutos."
        )
        st.stop()

    try:
        authenticator = criar_authenticator()
    except (FileNotFoundError, ValueError) as erro:
        st.error(f"Configuração de acesso inválida.\n\n{erro}")
        st.stop()

    authenticator.login(
        location="main",
        max_login_attempts=MAX_TENTATIVAS,
        clear_on_submit=True,
        fields={
            "Form name": "AgroRisk-AI · Acesso",
            "Username": "Usuário",
            "Password": "Senha",
            "Login": "Entrar",
        },
    )

    status = st.session_state.get("authentication_status")

    if status is False:
        # Registrar falha de autenticação
        username = st.session_state.get("username", "unknown")
        
        audit_logger.registrar_evento(
            tipo_evento=TipoEvento.FALHA_AUTENTICACAO,
            usuario_id=username,
            ip_origem=ip_cliente,
            recurso_acessado="dashboard/login",
            sucesso=False,
            detalhes={"motivo": "Credenciais inválidas"}
        )
        
        # Registrar tentativa no rate limiter
        rate_limiter.registrar_tentativa(ip_cliente)
        
        st.error("Usuário ou senha incorretos.")
        st.stop()

    if status is None:
        st.info("Informe suas credenciais para acessar o dashboard.")
        st.stop()
    
    # Login bem-sucedido
    username = st.session_state.get("username", "unknown")
    
    audit_logger.registrar_evento(
        tipo_evento=TipoEvento.LOGIN,
        usuario_id=username,
        ip_origem=ip_cliente,
        recurso_acessado="dashboard/login",
        sucesso=True,
    )
    
    # Resetar rate limiter após sucesso
    rate_limiter.resetar_tentativas(ip_cliente)

    return authenticator, {
        "username": st.session_state.get("username"),
        "nome": st.session_state.get("name"),
        "email": st.session_state.get("email"),
        "papeis": st.session_state.get("roles") or [],
    }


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
    """Mostra o usuário logado e o botão de sair na barra lateral."""
    papeis = ", ".join(usuario["papeis"]) if usuario["papeis"] else "sem papel"

    st.sidebar.markdown(f"**{usuario['nome']}**")
    st.sidebar.caption(f"{usuario['username']} · {papeis}")
    
    # Botão de logout
    if st.sidebar.button("Sair", use_container_width=True):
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
        # O cookie só é apagado quando o navegador executa o componente que a
        # lib acabou de enviar. Um `st.rerun()` imediato o descarta e o F5
        # seguinte reautentica o usuário pelo cookie, então damos um instante.
        time.sleep(1)
        st.rerun()
