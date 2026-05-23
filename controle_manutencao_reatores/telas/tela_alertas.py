from __future__ import annotations

import flet as ft

from componentes.badge_status import badge_status
from componentes.tema_scada import CoresScada
from servicos.estado_app import EstadoApp


def construir(page: ft.Page, estado: EstadoApp, navegar, atualizar) -> ft.Control:
    reator_id = estado.reator_selecionado_id
    filtro_status = ft.Dropdown(
        label="Status",
        options=[ft.dropdown.Option("Todos"), ft.dropdown.Option("OK"), ft.dropdown.Option("ATENÇÃO"), ft.dropdown.Option("VENCIDO")],
        value="Todos",
        width=170,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    filtro_tipo = ft.Dropdown(
        label="Tipo",
        options=[ft.dropdown.Option("Todos"), ft.dropdown.Option("Mecânico"), ft.dropdown.Option("Elétrico")],
        value="Todos",
        width=170,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )

    tabela_container = ft.Container()

    def aplicar_filtros() -> None:
        alertas = estado.gerar_alertas(reator_id)
        status = str(filtro_status.value or "Todos")
        tipo = str(filtro_tipo.value or "Todos")

        if estado.componente_selecionado_id:
            alertas = [a for a in alertas if a.get("ComponenteID") == estado.componente_selecionado_id]

        if status != "Todos":
            alertas = [a for a in alertas if a.get("Nível") == status]
        if tipo != "Todos":
            alertas = [a for a in alertas if a.get("Tipo") == tipo]

        tabela_container.content = _tabela_alertas(page, estado, alertas, navegar, atualizar)
        page.update()

    def limpar_foco_componente(_: ft.ControlEvent) -> None:
        estado.componente_selecionado_id = None
        aplicar_filtros()

    filtro_status.on_select = lambda _: aplicar_filtros()
    filtro_tipo.on_select = lambda _: aplicar_filtros()

    aplicar_filtros()

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Alertas", color=CoresScada.TEXTO, size=18, weight=ft.FontWeight.W_700),
                        ft.Container(expand=True),
                        filtro_status,
                        filtro_tipo,
                        ft.OutlinedButton(
                            "Limpar foco",
                            on_click=limpar_foco_componente,
                            style=ft.ButtonStyle(color=CoresScada.TEXTO),
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                tabela_container,
                ft.Text("A lógica é mock: baseada em horas/kWh oficiais, marcos e limites do plano.", color=CoresScada.TEXTO_SUAVE, size=12),
            ],
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=16,
        expand=True,
    )


def _tabela_alertas(page: ft.Page, estado: EstadoApp, alertas: list[dict], navegar, atualizar) -> ft.Control:
    def abrir_parecer(alerta: dict) -> None:
        estado.abrir_parecer_a_partir_alerta(alerta)
        navegar("/parecer")

    colunas = [
        ft.DataColumn(ft.Text("Componente", color=CoresScada.TEXTO_SUAVE, size=12)),
        ft.DataColumn(ft.Text("Critério", color=CoresScada.TEXTO_SUAVE, size=12)),
        ft.DataColumn(ft.Text("% consumo", color=CoresScada.TEXTO_SUAVE, size=12)),
        ft.DataColumn(ft.Text("Nível", color=CoresScada.TEXTO_SUAVE, size=12)),
        ft.DataColumn(ft.Text("Ação sugerida", color=CoresScada.TEXTO_SUAVE, size=12)),
        ft.DataColumn(ft.Text("Ações", color=CoresScada.TEXTO_SUAVE, size=12)),
    ]

    linhas = []
    for a in alertas:
        nivel = str(a.get("Nível"))
        pode_abrir = nivel in {"ATENÇÃO", "VENCIDO"}
        btn = ft.ElevatedButton(
            "Abrir parecer",
            disabled=not pode_abrir,
            on_click=(lambda _, alerta=a: abrir_parecer(alerta)) if pode_abrir else None,
            style=ft.ButtonStyle(bgcolor=CoresScada.INFO, color=CoresScada.FUNDO),
        )
        linhas.append(
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(str(a.get("Componente")), color=CoresScada.TEXTO, size=12)),
                    ft.DataCell(ft.Text(str(a.get("Critério")), color=CoresScada.TEXTO, size=12)),
                    ft.DataCell(ft.Text(f'{a.get("Percentual consumo", 0)}%', color=CoresScada.TEXTO, size=12)),
                    ft.DataCell(badge_status(nivel, nivel)),
                    ft.DataCell(ft.Text(str(a.get("Ação sugerida")), color=CoresScada.TEXTO, size=12)),
                    ft.DataCell(btn),
                ]
            )
        )

    tabela = ft.DataTable(
        columns=colunas,
        rows=linhas,
        heading_row_color=CoresScada.PAINEL,
        data_row_color={"hovered": CoresScada.CARTAO},
        border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
        divider_thickness=0.2,
        column_spacing=18,
        horizontal_margin=12,
        show_checkbox_column=False,
    )

    if not alertas:
        return ft.Container(
            content=ft.Text("Nenhum alerta para os filtros atuais.", color=CoresScada.TEXTO_SUAVE),
            bgcolor=CoresScada.PAINEL,
            border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
            border_radius=10,
            padding=16,
        )

    return ft.Container(
        content=ft.Column([tabela], scroll=ft.ScrollMode.AUTO),
        height=560,
        bgcolor=CoresScada.PAINEL,
        border_radius=10,
        padding=10,
    )

