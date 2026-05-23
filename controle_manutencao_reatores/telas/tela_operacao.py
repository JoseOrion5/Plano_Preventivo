from __future__ import annotations

import flet as ft

from componentes.tema_scada import CoresScada
from componentes.tabela_dados import tabela_dados
from servicos.estado_app import EstadoApp


def construir(page: ft.Page, estado: EstadoApp, navegar, atualizar) -> ft.Control:
    reator_id = estado.reator_selecionado_id

    def render_eventos() -> ft.Control:
        eventos = estado.listar_eventos_reator(reator_id)
        colunas = [
            ("EventoID", "EventoID"),
            ("Início", "Início"),
            ("Fim", "Fim"),
            ("Potência média", "Potência média"),
            ("Horas", "Horas"),
            ("kWh", "kWh"),
            ("Operador", "Operador"),
        ]
        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Eventos (manual)", color=CoresScada.TEXTO_SUAVE, size=12),
                        ft.Container(expand=True),
                        ft.ElevatedButton(
                            "Novo Evento",
                            on_click=lambda _: _dialogo_novo_evento(page, estado, atualizar),
                            style=ft.ButtonStyle(bgcolor=CoresScada.INFO, color=CoresScada.FUNDO),
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                tabela_dados(colunas=colunas, linhas=eventos, altura_max=420),
            ],
            spacing=10,
        )

    def render_leituras() -> ft.Control:
        leituras = [l for l in estado.leituras if l.get("ReatorID") == reator_id] if reator_id else []
        colunas = [("Timestamp", "Timestamp"), ("Potência", "Potência")]
        return ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Leituras (importação)", color=CoresScada.TEXTO_SUAVE, size=12),
                        ft.Container(expand=True),
                        ft.ElevatedButton(
                            "Importar CSV (mock)",
                            on_click=lambda _: _importar_csv_mock(page, estado, atualizar),
                            style=ft.ButtonStyle(bgcolor=CoresScada.INFO, color=CoresScada.FUNDO),
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                tabela_dados(colunas=colunas, linhas=leituras, altura_max=420),
            ],
            spacing=10,
        )

    conteudo_aba = ft.Container()
    seletor_abas = ft.SegmentedButton(
        segments=[
            ft.Segment("eventos", label="Eventos (manual)"),
            ft.Segment("leituras", label="Leituras (importação)"),
        ],
        selected=["eventos"],
        allow_empty_selection=False,
        allow_multiple_selection=False,
        on_change=lambda _: _atualizar_aba(seletor_abas, conteudo_aba, render_eventos, render_leituras),
    )
    _atualizar_aba(seletor_abas, conteudo_aba, render_eventos, render_leituras)

    horas, kwh = estado.totais_oficiais(reator_id)

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Operação", color=CoresScada.TEXTO, size=18, weight=ft.FontWeight.W_700),
                        ft.Container(expand=True),
                        ft.Text(f"Horas (cálculo): {horas:.2f} h", color=CoresScada.TEXTO_SUAVE, size=12),
                        ft.Text(f"kWh (cálculo): {kwh:.2f} kWh", color=CoresScada.TEXTO_SUAVE, size=12),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(
                    content=ft.Column(
                        controls=[
                            seletor_abas,
                            ft.Container(height=10),
                            conteudo_aba,
                        ],
                        spacing=0,
                    ),
                    bgcolor=CoresScada.CARTAO,
                    border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
                    border_radius=10,
                    padding=12,
                ),
            ],
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=16,
        expand=True,
    )


def _dialogo_novo_evento(page: ft.Page, estado: EstadoApp, atualizar) -> None:
    reator_id = estado.reator_selecionado_id or "R-001"
    campo_inicio = ft.TextField(
        label="Início (YYYY-MM-DD HH:MM)",
        value="",
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_fim = ft.TextField(
        label="Fim (YYYY-MM-DD HH:MM)",
        value="",
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_potencia = ft.TextField(
        label="Potência média (kW)",
        value="50",
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_operador = ft.TextField(
        label="Operador",
        value="Operador Demo",
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )

    def salvar(_: ft.ControlEvent) -> None:
        erros = False
        for c in [campo_inicio, campo_fim]:
            c.error_text = None
            if not str(c.value or "").strip():
                c.error_text = "Obrigatório"
                erros = True
        try:
            potencia = float(str(campo_potencia.value or "0").replace(",", "."))
        except ValueError:
            potencia = 0.0
        if erros:
            page.update()
            return

        estado.adicionar_evento(
            {
                "ReatorID": reator_id,
                "Início": str(campo_inicio.value).strip(),
                "Fim": str(campo_fim.value).strip(),
                "Potência média": potencia,
                "Operador": str(campo_operador.value or "").strip(),
            }
        )
        page.dialog.open = False
        page.snack_bar = ft.SnackBar(ft.Text("Evento adicionado (mock).", color=CoresScada.TEXTO))
        page.snack_bar.bgcolor = CoresScada.INFO
        page.snack_bar.open = True
        atualizar()

    page.dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text("Novo Evento", color=CoresScada.TEXTO),
        content=ft.Column(
            controls=[campo_inicio, campo_fim, campo_potencia, campo_operador],
            tight=True,
            width=520,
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


def _importar_csv_mock(page: ft.Page, estado: EstadoApp, atualizar) -> None:
    estado.adicionar_leituras_mock(quantidade=10)
    page.snack_bar = ft.SnackBar(ft.Text("Leituras importadas (mock).", color=CoresScada.TEXTO))
    page.snack_bar.bgcolor = CoresScada.INFO
    page.snack_bar.open = True
    atualizar()


def _atualizar_aba(seletor: ft.SegmentedButton, conteudo: ft.Container, render_eventos, render_leituras) -> None:
    valor = (seletor.selected[0] if seletor.selected else "eventos").strip()
    conteudo.content = render_leituras() if valor == "leituras" else render_eventos()
