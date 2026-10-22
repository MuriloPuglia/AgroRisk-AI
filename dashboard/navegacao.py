# -*- coding: utf-8 -*-
"""
Menu lateral do dashboard e quem pode ver cada página.

Módulo sem efeitos colaterais: o roteador (`app.py`) monta as páginas a
partir daqui, e os testes conferem o menu de cada perfil sem subir o app.
"""

from __future__ import annotations

import os

from security.rbac.roles import Permissao, papeis_tem_permissao

VIEWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "views")

# Cada grupo do menu: (título, páginas). Cada página: (arquivo em views/,
# título, ícone Material, permissão exigida).
MENU = [
    ("Operação", [
        ("previsao.py", "Previsão de risco", "insights", Permissao.EXECUTAR_PREVISAO),
        ("alertas.py", "Alertas", "notifications_active", Permissao.ACESSAR_DASHBOARD),
        ("historico.py", "Histórico", "history", Permissao.ACESSAR_DASHBOARD),
    ]),
    ("Análise", [
        ("visao_geral.py", "Visão geral", "dashboard", Permissao.ACESSAR_DASHBOARD),
        ("metricas_modelo.py", "Desempenho do modelo", "model_training", Permissao.ACESSAR_DASHBOARD),
        ("equipamentos.py", "Equipamentos", "agriculture", Permissao.ACESSAR_DASHBOARD),
        ("regioes.py", "Regiões", "map", Permissao.ACESSAR_DASHBOARD),
    ]),
    ("Sistema", [
        ("configuracoes.py", "Configurações", "tune", Permissao.PAINEL_ADMIN),
        ("admin.py", "Administração", "admin_panel_settings", Permissao.PAINEL_ADMIN),
    ]),
]


def menu_do_perfil(papeis: list[str]) -> dict[str, list[tuple[str, str, str]]]:
    """
    Páginas que os papéis podem abrir, por grupo: {grupo: [(arquivo, título,
    ícone)]}. Grupos sem nenhuma página permitida ficam de fora.
    """
    menu = {}
    for grupo, paginas in MENU:
        visiveis = [
            (arquivo, titulo, icone)
            for arquivo, titulo, icone, permissao in paginas
            if papeis_tem_permissao(papeis, permissao)
        ]
        if visiveis:
            menu[grupo] = visiveis
    return menu


def url_paths() -> list[str]:
    """Endereço de cada página (o nome do arquivo sem .py)."""
    return [os.path.splitext(arquivo)[0] for _, paginas in MENU for arquivo, *_ in paginas]
