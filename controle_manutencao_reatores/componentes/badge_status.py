from __future__ import annotations

import flet as ft

from componentes.tema_scada import CoresScada


def badge_status(texto: str, nivel: str) -> ft.Control:
    cor = CoresScada.OK
    if nivel == "ATENÇÃO":
        cor = CoresScada.ATENCAO
    elif nivel == "VENCIDO":
        cor = CoresScada.VENCIDO
    elif nivel == "Pendente":
        cor = CoresScada.ATENCAO
    elif nivel == "Em análise":
        cor = CoresScada.INFO
    elif nivel in {"Aprovado", "Reprovado"}:
        cor = CoresScada.OK if nivel == "Aprovado" else CoresScada.VENCIDO

    return ft.Container(
        content=ft.Text(texto, color=CoresScada.FUNDO, size=12, weight=ft.FontWeight.W_600),
        bgcolor=cor,
        padding=ft.Padding.symmetric(horizontal=10, vertical=6),
        border_radius=999,
    )
