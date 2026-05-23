from __future__ import annotations

import flet as ft

from componentes.tema_scada import CoresScada


def cartao_kpi(titulo: str, valor: str, cor_destaque: str, icone: str | None = None) -> ft.Control:
    cabecalho = ft.Row(
        controls=[
            ft.Icon(icone, color=cor_destaque, size=18) if icone else ft.Container(width=18, height=18),
            ft.Text(titulo, color=CoresScada.TEXTO_SUAVE, size=12),
        ],
        spacing=8,
        alignment=ft.MainAxisAlignment.START,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    return ft.Container(
        content=ft.Column(
            controls=[
                cabecalho,
                ft.Text(valor, color=CoresScada.TEXTO, size=26, weight=ft.FontWeight.W_700),
            ],
            spacing=8,
        ),
        bgcolor=CoresScada.CARTAO,
        border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
        border_radius=10,
        padding=16,
        width=220,
        height=105,
    )
