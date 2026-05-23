from __future__ import annotations

from typing import Any, Callable

import flet as ft

from componentes.tema_scada import CoresScada


def tabela_dados(
    colunas: list[tuple[str, str]],
    linhas: list[dict[str, Any]],
    on_abrir: Callable[[dict[str, Any]], None] | None = None,
    altura_max: int | None = None,
) -> ft.Control:
    def criar_linha(item: dict[str, Any]) -> ft.DataRow:
        celulas: list[ft.DataCell] = []
        for _, chave in colunas:
            valor = item.get(chave, "")
            texto = "" if valor is None else str(valor)
            celulas.append(ft.DataCell(ft.Text(texto, color=CoresScada.TEXTO, size=12)))

        if on_abrir is None:
            return ft.DataRow(cells=celulas)

        return ft.DataRow(
            cells=celulas,
            on_select_change=lambda _: on_abrir(item),
        )

    tabela = ft.DataTable(
        columns=[ft.DataColumn(ft.Text(titulo, color=CoresScada.TEXTO_SUAVE, size=12)) for titulo, _ in colunas],
        rows=[criar_linha(l) for l in linhas],
        heading_row_color=CoresScada.PAINEL,
        data_row_color={"hovered": CoresScada.CARTAO},
        border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
        divider_thickness=0.2,
        column_spacing=18,
        horizontal_margin=12,
        show_checkbox_column=False,
    )

    conteudo: ft.Control = tabela
    if altura_max is not None:
        conteudo = ft.Container(content=ft.Column([tabela], scroll=ft.ScrollMode.AUTO), height=altura_max)

    return ft.Container(
        content=conteudo,
        bgcolor=CoresScada.PAINEL,
        border_radius=10,
        padding=10,
    )
