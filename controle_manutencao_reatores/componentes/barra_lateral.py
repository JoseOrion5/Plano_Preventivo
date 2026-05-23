from __future__ import annotations

from typing import Callable

import flet as ft

from componentes.tema_scada import CoresScada


ROTAS = [
    ("/painel", "Painel", ft.Icons.DASHBOARD_OUTLINED),
    ("/cadastro-reator", "Cadastro", ft.Icons.EDIT_NOTE_OUTLINED),
    ("/operacao", "Operação", ft.Icons.SETTINGS_INPUT_COMPONENT_OUTLINED),
    ("/componentes", "Componentes", ft.Icons.DEVICE_HUB_OUTLINED),
    ("/planos", "Planos", ft.Icons.RULE_FOLDER_OUTLINED),
    ("/alertas", "Alertas", ft.Icons.NOTIFICATIONS_ACTIVE_OUTLINED),
    ("/parecer", "Parecer", ft.Icons.VERIFIED_OUTLINED),
    ("/relatorios", "Relatórios", ft.Icons.ASSESSMENT_OUTLINED),
]


def barra_lateral(rota_atual: str, on_navegar: Callable[[str], None]) -> ft.Control:
    indice = 0
    for i, (rota, _, _) in enumerate(ROTAS):
        if rota == rota_atual:
            indice = i
            break

    rail = ft.NavigationRail(
        selected_index=indice,
        label_type=ft.NavigationRailLabelType.ALL,
        min_width=92,
        min_extended_width=210,
        group_alignment=-1.0,
        bgcolor=CoresScada.PAINEL,
        destinations=[
            ft.NavigationRailDestination(
                icon=ft.Icon(icone, color=CoresScada.TEXTO_SUAVE),
                selected_icon=ft.Icon(icone, color=CoresScada.INFO),
                label=titulo,
            )
            for _, titulo, icone in ROTAS
        ],
        on_change=lambda e: on_navegar(ROTAS[int(e.control.selected_index)][0]),
    )

    return ft.Container(
        content=rail,
        border=ft.Border.only(right=ft.BorderSide(1, CoresScada.CARTAO_BORDA)),
    )
