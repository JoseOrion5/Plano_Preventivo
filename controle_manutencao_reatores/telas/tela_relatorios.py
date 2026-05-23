from __future__ import annotations

import flet as ft

from componentes.tema_scada import CoresScada
from servicos.estado_app import EstadoApp


def construir(page: ft.Page, estado: EstadoApp, navegar, atualizar) -> ft.Control:
    def gerar_alertas(_: ft.ControlEvent) -> None:
        reator_id = estado.reator_selecionado_id
        alertas = estado.gerar_alertas(reator_id)
        linhas = []
        for a in alertas[:8]:
            linhas.append(
                f'- {a.get("Componente")} | {a.get("Nível")} | {a.get("Percentual consumo", 0)}% | {a.get("Ação sugerida")}'
            )
        texto = "\n".join(
            [
                "RELATÓRIO DE ALERTAS (mock)",
                f"Reator: {reator_id}",
                f"Total de alertas: {len(alertas)}",
                "",
                "Top itens:",
                *linhas,
            ]
        )
        _dialogo_relatorio(page, "Relatório gerado (mock)", texto)

    def gerar_mensal(_: ft.ControlEvent) -> None:
        reator_id = estado.reator_selecionado_id
        horas, kwh = estado.totais_oficiais(reator_id)
        eventos = estado.listar_eventos_reator(reator_id)
        pareceres = len(estado.pareceres)
        texto = "\n".join(
            [
                "RELATÓRIO MENSAL (mock)",
                f"Reator: {reator_id}",
                "",
                f"Eventos registrados: {len(eventos)}",
                f"Horas oficiais: {horas:.2f} h",
                f"kWh oficiais: {kwh:.2f} kWh",
                f"Pareceres (total): {pareceres}",
                "",
                "Observação: sem back-end, dados em memória (demo).",
            ]
        )
        _dialogo_relatorio(page, "Relatório gerado (mock)", texto)

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("Relatórios (mock)", color=CoresScada.TEXTO, size=18, weight=ft.FontWeight.W_700),
                ft.Container(height=6),
                ft.Row(
                    controls=[
                        ft.ElevatedButton(
                            "Gerar relatório de alertas",
                            on_click=gerar_alertas,
                            style=ft.ButtonStyle(bgcolor=CoresScada.INFO, color=CoresScada.FUNDO),
                        ),
                        ft.ElevatedButton(
                            "Gerar relatório mensal",
                            on_click=gerar_mensal,
                            style=ft.ButtonStyle(bgcolor=CoresScada.INFO, color=CoresScada.FUNDO),
                        ),
                    ],
                    spacing=12,
                ),
                ft.Container(
                    content=ft.Text(
                        "Para demo: os botões abrem um modal com prévia textual.",
                        color=CoresScada.TEXTO_SUAVE,
                        size=12,
                    ),
                    bgcolor=CoresScada.CARTAO,
                    border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
                    border_radius=10,
                    padding=16,
                ),
            ],
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=16,
        expand=True,
    )


def _dialogo_relatorio(page: ft.Page, titulo: str, texto: str) -> None:
    conteudo = ft.Container(
        content=ft.Text(texto, color=CoresScada.TEXTO, selectable=True),
        bgcolor=CoresScada.PAINEL,
        border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
        border_radius=10,
        padding=12,
    )
    page.dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text(titulo, color=CoresScada.TEXTO),
        content=ft.Column([conteudo], tight=True, width=700),
        actions=[ft.TextButton("Fechar", on_click=lambda _: _fechar_dialogo(page))],
        bgcolor=CoresScada.CARTAO,
    )
    page.dialog.open = True
    page.update()


def _fechar_dialogo(page: ft.Page) -> None:
    if page.dialog:
        page.dialog.open = False
        page.update()
