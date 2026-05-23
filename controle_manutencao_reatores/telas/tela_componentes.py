from __future__ import annotations

import flet as ft

from componentes.tema_scada import CoresScada
from componentes.tabela_dados import tabela_dados
from servicos.estado_app import EstadoApp


def construir(page: ft.Page, estado: EstadoApp, navegar, atualizar) -> ft.Control:
    reator_id = estado.reator_selecionado_id
    componentes = [c for c in estado.componentes if (reator_id is None or c.get("ReatorID") == reator_id)]

    linhas = []
    for c in componentes:
        linhas.append(
            {
                "ComponenteID": c.get("ComponenteID"),
                "Nome": c.get("Nome"),
                "Tipo": c.get("Tipo"),
                "Criticidade": c.get("Criticidade"),
                "Última troca": f'{c.get("Última troca horas", 0)} h / {c.get("Última troca kWh", 0)} kWh',
            }
        )

    def abrir(item: dict) -> None:
        componente_id = str(item.get("ComponenteID", "")).strip()
        componente = next((c for c in estado.componentes if c.get("ComponenteID") == componente_id), None)
        if componente is None:
            return
        _dialogo_detalhe(page, estado, componente, navegar, atualizar)

    colunas = [
        ("ComponenteID", "ComponenteID"),
        ("Nome", "Nome"),
        ("Tipo", "Tipo"),
        ("Criticidade", "Criticidade"),
        ("Última troca", "Última troca"),
    ]

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Componentes", color=CoresScada.TEXTO, size=18, weight=ft.FontWeight.W_700),
                        ft.Container(expand=True),
                        ft.ElevatedButton(
                            "Novo Componente",
                            on_click=lambda _: _dialogo_novo_componente(page, estado, atualizar),
                            style=ft.ButtonStyle(bgcolor=CoresScada.INFO, color=CoresScada.FUNDO),
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                tabela_dados(colunas=colunas, linhas=linhas, on_abrir=abrir, altura_max=520),
                ft.Text("Clique em uma linha para abrir o detalhe.", color=CoresScada.TEXTO_SUAVE, size=12),
            ],
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=16,
        expand=True,
    )


def _dialogo_detalhe(page: ft.Page, estado: EstadoApp, componente: dict, navegar, atualizar) -> None:
    conteudo = ft.Column(
        controls=[
            ft.Text(f'Componente: {componente.get("Nome")}', color=CoresScada.TEXTO, weight=ft.FontWeight.W_700),
            ft.Text(f'ID: {componente.get("ComponenteID")}', color=CoresScada.TEXTO_SUAVE, size=12),
            ft.Text(f'Tipo: {componente.get("Tipo")}', color=CoresScada.TEXTO_SUAVE, size=12),
            ft.Text(f'Criticidade: {componente.get("Criticidade")}', color=CoresScada.TEXTO_SUAVE, size=12),
            ft.Text(
                f'Última troca: {componente.get("Última troca horas", 0)} h / {componente.get("Última troca kWh", 0)} kWh',
                color=CoresScada.TEXTO_SUAVE,
                size=12,
            ),
        ],
        tight=True,
        width=520,
        spacing=8,
    )

    def criar_plano(_: ft.ControlEvent) -> None:
        estado.componente_selecionado_id = str(componente.get("ComponenteID", "")).strip() or None
        page.dialog.open = False
        atualizar()
        navegar("/planos")

    page.dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text("Detalhe do componente", color=CoresScada.TEXTO),
        content=conteudo,
        actions=[
            ft.TextButton("Fechar", on_click=lambda _: _fechar_dialogo(page)),
            ft.ElevatedButton("Criar plano", on_click=criar_plano, style=ft.ButtonStyle(bgcolor=CoresScada.INFO, color=CoresScada.FUNDO)),
        ],
        bgcolor=CoresScada.CARTAO,
    )
    page.dialog.open = True
    page.update()


def _dialogo_novo_componente(page: ft.Page, estado: EstadoApp, atualizar) -> None:
    campo_id = ft.TextField(
        label="ComponenteID",
        value=f"C-{len(estado.componentes)+1:03d}",
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_nome = ft.TextField(
        label="Nome",
        value="Componente Demo",
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_tipo = ft.Dropdown(
        label="Tipo",
        options=[ft.dropdown.Option("Mecânico"), ft.dropdown.Option("Elétrico")],
        value="Mecânico",
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_criticidade = ft.TextField(
        label="Criticidade (1-5)",
        value="3",
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_marco_horas = ft.TextField(
        label="Última troca horas (marco)",
        value="0",
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_marco_kwh = ft.TextField(
        label="Última troca kWh (marco)",
        value="0",
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )

    def salvar(_: ft.ControlEvent) -> None:
        campo_id.error_text = None
        if not str(campo_id.value or "").strip():
            campo_id.error_text = "Obrigatório"
            page.update()
            return
        try:
            criticidade = int(str(campo_criticidade.value or "1"))
        except ValueError:
            criticidade = 1
        try:
            marco_horas = float(str(campo_marco_horas.value or "0").replace(",", "."))
        except ValueError:
            marco_horas = 0.0
        try:
            marco_kwh = float(str(campo_marco_kwh.value or "0").replace(",", "."))
        except ValueError:
            marco_kwh = 0.0

        estado.adicionar_ou_editar_componente(
            {
                "ComponenteID": str(campo_id.value or "").strip(),
                "ReatorID": estado.reator_selecionado_id or "R-001",
                "Nome": str(campo_nome.value or "").strip(),
                "Tipo": str(campo_tipo.value or "Mecânico"),
                "Criticidade": max(1, min(5, criticidade)),
                "Última troca horas": marco_horas,
                "Última troca kWh": marco_kwh,
                "Condição %": 0.0,
            }
        )
        page.dialog.open = False
        page.snack_bar = ft.SnackBar(ft.Text("Componente adicionado (mock).", color=CoresScada.TEXTO))
        page.snack_bar.bgcolor = CoresScada.INFO
        page.snack_bar.open = True
        atualizar()

    page.dialog = ft.AlertDialog(
        modal=True,
        title=ft.Text("Novo Componente", color=CoresScada.TEXTO),
        content=ft.Column(
            controls=[campo_id, campo_nome, campo_tipo, campo_criticidade, campo_marco_horas, campo_marco_kwh],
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

