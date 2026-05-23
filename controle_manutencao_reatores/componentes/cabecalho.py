from __future__ import annotations

from typing import Callable

import flet as ft

from componentes.badge_status import badge_status
from componentes.tema_scada import CoresScada
from servicos.estado_app import EstadoApp


def cabecalho(
    estado: EstadoApp,
    on_mudar_reator: Callable[[str], None],
) -> ft.Control:
    opcoes = [ft.dropdown.Option(r.get("ReatorID", "")) for r in estado.listar_reatores()]
    valor = estado.reator_selecionado_id or (opcoes[0].key if opcoes else None)

    seletor = ft.Dropdown(
        options=opcoes,
        value=valor,
        width=180,
        content_padding=10,
        border_color=CoresScada.CARTAO_BORDA,
        bgcolor=CoresScada.PAINEL,
        color=CoresScada.TEXTO,
        on_select=lambda e: on_mudar_reator(str(e.control.value)),
    )

    return ft.Container(
        content=ft.Row(
            controls=[
                ft.Text(
                    "Controle de Manutenção de Reatores",
                    color=CoresScada.TEXTO,
                    size=18,
                    weight=ft.FontWeight.W_700,
                ),
                ft.Container(expand=True),
                ft.Text("Reator:", color=CoresScada.TEXTO_SUAVE, size=12),
                seletor,
                badge_status("Sistema Online (demo)", "Aprovado"),
            ],
            alignment=ft.MainAxisAlignment.START,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
        ),
        bgcolor=CoresScada.PAINEL,
        padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        border=ft.Border.only(bottom=ft.BorderSide(1, CoresScada.CARTAO_BORDA)),
    )
