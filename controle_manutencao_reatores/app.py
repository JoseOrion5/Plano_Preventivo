from __future__ import annotations

import os
import sys

import flet as ft

sys.path.append(os.path.dirname(__file__))

from componentes.barra_lateral import barra_lateral
from componentes.cabecalho import cabecalho
from componentes.tema_scada import CoresScada, aplicar_tema_scada
from dados_mock.dados_exemplo import popular_dados_iniciais
from servicos.estado_app import EstadoApp
from telas.tela_alertas import construir as tela_alertas
from telas.tela_cadastro_reator import construir as tela_cadastro_reator
from telas.tela_componentes import construir as tela_componentes
from telas.tela_operacao import construir as tela_operacao
from telas.tela_painel import construir as tela_painel
from telas.tela_parecer_engenharia import construir as tela_parecer
from telas.tela_planos_manutencao import construir as tela_planos
from telas.tela_relatorios import construir as tela_relatorios


ROTAS = {
    "/painel": tela_painel,
    "/cadastro-reator": tela_cadastro_reator,
    "/operacao": tela_operacao,
    "/componentes": tela_componentes,
    "/planos": tela_planos,
    "/alertas": tela_alertas,
    "/parecer": tela_parecer,
    "/relatorios": tela_relatorios,
}


def main(page: ft.Page) -> None:
    aplicar_tema_scada(page)

    estado = EstadoApp()
    popular_dados_iniciais(estado)

    if page.route not in ROTAS:
        page.route = "/painel"

    def navegar(rota: str) -> None:
        page.go(rota)

    def mudar_reator(reator_id: str) -> None:
        estado.reator_selecionado_id = reator_id
        renderizar()

    def renderizar() -> None:
        rota = page.route if page.route in ROTAS else "/painel"
        page.clean()

        header = cabecalho(estado, on_mudar_reator=mudar_reator)
        sidebar = barra_lateral(rota, on_navegar=navegar)
        try:
            corpo = ROTAS[rota](page, estado, navegar, renderizar)
        except Exception as exc:
            page.snack_bar = ft.SnackBar(ft.Text(f"Falha ao carregar a tela: {exc}", color=CoresScada.TEXTO))
            page.snack_bar.bgcolor = CoresScada.VENCIDO
            page.snack_bar.open = True
            corpo = ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("Falha ao carregar conteúdo", color=CoresScada.TEXTO, size=18, weight=ft.FontWeight.W_700),
                        ft.Text(str(exc), color=CoresScada.TEXTO_SUAVE, size=12, selectable=True),
                        ft.Row(
                            controls=[
                                ft.ElevatedButton(
                                    "Voltar ao Painel",
                                    on_click=lambda _: navegar("/painel"),
                                    style=ft.ButtonStyle(bgcolor=CoresScada.INFO, color=CoresScada.FUNDO),
                                ),
                                ft.OutlinedButton(
                                    "Tentar novamente",
                                    on_click=lambda _: renderizar(),
                                    style=ft.ButtonStyle(color=CoresScada.TEXTO),
                                ),
                            ],
                            spacing=12,
                        ),
                    ],
                    spacing=12,
                ),
                bgcolor=CoresScada.CARTAO,
                border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
                border_radius=10,
                padding=16,
                expand=True,
            )

        conteudo = ft.Container(content=corpo, bgcolor=CoresScada.FUNDO, expand=True)

        page.add(
            ft.Column(
                controls=[
                    header,
                    ft.Row(
                        controls=[sidebar, conteudo],
                        expand=True,
                        spacing=0,
                        vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                    ),
                ],
                expand=True,
                spacing=0,
            )
        )
        page.update()

    def on_route_change(_: ft.RouteChangeEvent) -> None:
        renderizar()

    page.on_route_change = on_route_change
    renderizar()


if __name__ == "__main__":
    ft.run(main)
