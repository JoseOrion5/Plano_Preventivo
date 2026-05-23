from __future__ import annotations

import flet as ft

from componentes.badge_status import badge_status
from componentes.tema_scada import CoresScada
from servicos.estado_app import EstadoApp


COLUNAS = ["Pendente", "Em análise", "Aprovado", "Reprovado"]


def construir(page: ft.Page, estado: EstadoApp, navegar, atualizar) -> ft.Control:
    por_status: dict[str, list[dict]] = {s: [] for s in COLUNAS}
    for p in estado.pareceres:
        por_status.setdefault(str(p.get("Status", "Pendente")), []).append(p)

    colunas_ui: list[ft.Control] = []
    for status in COLUNAS:
        cards = [_card_parecer(page, estado, parecer, atualizar) for parecer in por_status.get(status, [])]
        if not cards:
            cards = [
                ft.Container(
                    content=ft.Text("Sem itens", color=CoresScada.TEXTO_SUAVE, size=12),
                    padding=12,
                    bgcolor=CoresScada.PAINEL,
                    border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
                    border_radius=10,
                )
            ]

        colunas_ui.append(
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Text(status, color=CoresScada.TEXTO, weight=ft.FontWeight.W_700),
                                ft.Container(expand=True),
                                badge_status(str(len(por_status.get(status, []))), status),
                            ],
                            vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        ft.Column(controls=cards, spacing=10, scroll=ft.ScrollMode.AUTO, height=520),
                    ],
                    spacing=10,
                ),
                bgcolor=CoresScada.CARTAO,
                border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
                border_radius=10,
                padding=12,
                width=300,
            )
        )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Parecer de Engenharia", color=CoresScada.TEXTO, size=18, weight=ft.FontWeight.W_700),
                        ft.Container(expand=True),
                        ft.OutlinedButton(
                            "Ir para Alertas",
                            on_click=lambda _: navegar("/alertas"),
                            style=ft.ButtonStyle(color=CoresScada.TEXTO),
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Row(controls=colunas_ui, spacing=12, scroll=ft.ScrollMode.AUTO),
            ],
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=16,
        expand=True,
    )


def _card_parecer(page: ft.Page, estado: EstadoApp, parecer: dict, atualizar) -> ft.Control:
    status = str(parecer.get("Status", "Pendente"))

    def abrir(_: ft.ControlEvent) -> None:
        _dialogo_editar(page, estado, parecer, atualizar)

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(str(parecer.get("Componente", "")), color=CoresScada.TEXTO, size=12, expand=True),
                        badge_status(status, status),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Text(str(parecer.get("Motivo", "")), color=CoresScada.TEXTO_SUAVE, size=12),
                ft.Row(
                    controls=[
                        ft.Text(f'Resp.: {parecer.get("Responsável", "")}', color=CoresScada.TEXTO_SUAVE, size=11),
                        ft.Container(expand=True),
                        ft.Text(f'Prazo: {parecer.get("Prazo", "")}', color=CoresScada.TEXTO_SUAVE, size=11),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.TextButton("Abrir", on_click=abrir),
            ],
            spacing=8,
        ),
        bgcolor=CoresScada.PAINEL,
        border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
        border_radius=10,
        padding=12,
    )


def _dialogo_editar(page: ft.Page, estado: EstadoApp, parecer: dict, atualizar) -> None:
    parecer_id = str(parecer.get("ParecerID", ""))
    campo_status = ft.Dropdown(
        label="Status",
        options=[ft.dropdown.Option(s) for s in COLUNAS],
        value=str(parecer.get("Status", "Pendente")),
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_conclusao = ft.TextField(
        label="Conclusão (mock)",
        value=str(parecer.get("Conclusão", "")),
        multiline=True,
        min_lines=3,
        max_lines=6,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )

    def salvar(_: ft.ControlEvent) -> None:
        estado.atualizar_parecer(parecer_id, str(campo_status.value), str(campo_conclusao.value or ""))
        page.dialog.open = False
        page.snack_bar = ft.SnackBar(ft.Text("Parecer atualizado (mock).", color=CoresScada.TEXTO))
        page.snack_bar.bgcolor = CoresScada.INFO
        page.snack_bar.open = True
        atualizar()

    page.dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text(f"Parecer {parecer_id}", color=CoresScada.TEXTO),
        content=ft.Column(
            controls=[
                ft.Text(str(parecer.get("Componente", "")), color=CoresScada.TEXTO_SUAVE, size=12),
                ft.Text(str(parecer.get("Motivo", "")), color=CoresScada.TEXTO_SUAVE, size=12),
                campo_status,
                campo_conclusao,
            ],
            tight=True,
            width=560,
        ),
        actions=[
            ft.TextButton("Cancelar", on_click=lambda _: _fechar_dialogo(page)),
            ft.ElevatedButton("Salvar", on_click=salvar, style=ft.ButtonStyle(bgcolor=CoresScada.INFO, color=CoresScada.FUNDO)),
        ],
        bgcolor=CoresScada.CARTAO,
    )
    page.dialog.open = True
    page.update()


def _fechar_dialogo(page: ft.Page) -> None:
    if page.dialog:
        page.dialog.open = False
        page.update()
