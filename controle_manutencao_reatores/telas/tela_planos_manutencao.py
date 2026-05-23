from __future__ import annotations

import flet as ft

from componentes.tema_scada import CoresScada
from componentes.tabela_dados import tabela_dados
from servicos.estado_app import EstadoApp


def construir(page: ft.Page, estado: EstadoApp, navegar, atualizar) -> ft.Control:
    plano_em_edicao: dict = {}

    campo_plano_id = ft.TextField(
        label="PlanoID",
        value="",
        read_only=True,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_componente_id = ft.Dropdown(
        label="ComponenteID",
        options=[ft.dropdown.Option(c.get("ComponenteID")) for c in estado.componentes],
        value=estado.componente_selecionado_id,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_criterio = ft.Dropdown(
        label="Critério",
        options=[ft.dropdown.Option("Horas"), ft.dropdown.Option("kWh"), ft.dropdown.Option("Condição"), ft.dropdown.Option("Todos")],
        value="Horas",
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_limite_horas = ft.TextField(
        label="Limite horas",
        value="",
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_limite_kwh = ft.TextField(
        label="Limite kWh",
        value="",
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_antecedencia = ft.TextField(
        label="Antecedência %",
        value="10",
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )

    def limpar_formulario() -> None:
        plano_em_edicao.clear()
        campo_plano_id.value = ""
        campo_componente_id.value = estado.componente_selecionado_id
        campo_criterio.value = "Horas"
        campo_limite_horas.value = ""
        campo_limite_kwh.value = ""
        campo_antecedencia.value = "10"
        for c in [campo_componente_id, campo_criterio, campo_limite_horas, campo_limite_kwh]:
            c.error_text = None
        page.update()

    def carregar_para_edicao(item: dict) -> None:
        plano_id = str(item.get("PlanoID", "")).strip()
        plano = next((p for p in estado.planos if p.get("PlanoID") == plano_id), None)
        if plano is None:
            return
        plano_em_edicao.clear()
        plano_em_edicao.update(plano)
        campo_plano_id.value = str(plano.get("PlanoID", ""))
        campo_componente_id.value = str(plano.get("ComponenteID", ""))
        campo_criterio.value = str(plano.get("Critério", "Horas"))
        campo_limite_horas.value = str(plano.get("Limite horas", ""))
        campo_limite_kwh.value = str(plano.get("Limite kWh", ""))
        campo_antecedencia.value = str(plano.get("Antecedência %", "10"))
        page.update()

    def salvar(_: ft.ControlEvent) -> None:
        for c in [campo_componente_id, campo_criterio, campo_limite_horas, campo_limite_kwh]:
            c.error_text = None

        erros = False
        componente_id = str(campo_componente_id.value or "").strip()
        criterio = str(campo_criterio.value or "").strip()

        if not componente_id:
            campo_componente_id.error_text = "Obrigatório"
            erros = True
        if not criterio:
            campo_criterio.error_text = "Obrigatório"
            erros = True

        def fnum(texto: str) -> float:
            try:
                return float(str(texto or "0").replace(",", "."))
            except ValueError:
                return 0.0

        limite_horas = fnum(str(campo_limite_horas.value or "0"))
        limite_kwh = fnum(str(campo_limite_kwh.value or "0"))
        antecedencia = fnum(str(campo_antecedencia.value or "10"))

        if criterio in {"Horas", "Todos"} and limite_horas <= 0:
            campo_limite_horas.error_text = "Obrigatório"
            erros = True
        if criterio in {"kWh", "Todos"} and limite_kwh <= 0:
            campo_limite_kwh.error_text = "Obrigatório"
            erros = True

        if erros:
            page.update()
            return

        dados = {
            "PlanoID": str(campo_plano_id.value or "").strip(),
            "ComponenteID": componente_id,
            "Critério": criterio,
            "Limite horas": limite_horas,
            "Limite kWh": limite_kwh,
            "Antecedência %": max(0.0, min(50.0, antecedencia)),
        }

        estado.adicionar_ou_editar_plano(dados)
        page.snack_bar = ft.SnackBar(ft.Text("Plano salvo (mock).", color=CoresScada.TEXTO))
        page.snack_bar.bgcolor = CoresScada.INFO
        page.snack_bar.open = True
        estado.componente_selecionado_id = None
        atualizar()

    linhas = [
        {
            "PlanoID": p.get("PlanoID"),
            "ComponenteID": p.get("ComponenteID"),
            "Critério": p.get("Critério"),
            "Limite horas": p.get("Limite horas"),
            "Limite kWh": p.get("Limite kWh"),
            "Antecedência %": p.get("Antecedência %"),
        }
        for p in estado.planos
    ]

    colunas = [
        ("PlanoID", "PlanoID"),
        ("ComponenteID", "ComponenteID"),
        ("Critério", "Critério"),
        ("Limite horas", "Limite horas"),
        ("Limite kWh", "Limite kWh"),
        ("Antecedência %", "Antecedência %"),
    ]

    formulario = ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("Criar/Editar plano", color=CoresScada.TEXTO_SUAVE, size=12),
                campo_plano_id,
                campo_componente_id,
                campo_criterio,
                ft.Row([campo_limite_horas, campo_limite_kwh], spacing=12),
                campo_antecedencia,
                ft.Row(
                    controls=[
                        ft.ElevatedButton(
                            "Salvar",
                            on_click=salvar,
                            style=ft.ButtonStyle(bgcolor=CoresScada.INFO, color=CoresScada.FUNDO),
                        ),
                        ft.OutlinedButton(
                            "Novo",
                            on_click=lambda _: limpar_formulario(),
                            style=ft.ButtonStyle(color=CoresScada.TEXTO),
                        ),
                        ft.OutlinedButton(
                            "Ver alertas",
                            on_click=lambda _: navegar("/alertas"),
                            style=ft.ButtonStyle(color=CoresScada.TEXTO),
                        ),
                    ],
                    spacing=10,
                ),
            ],
            spacing=10,
        ),
        bgcolor=CoresScada.CARTAO,
        border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
        border_radius=10,
        padding=16,
        width=360,
    )

    tabela = ft.Column(
        controls=[
            ft.Text("Planos de Manutenção", color=CoresScada.TEXTO, size=18, weight=ft.FontWeight.W_700),
            tabela_dados(colunas=colunas, linhas=linhas, on_abrir=carregar_para_edicao, altura_max=520),
            ft.Text("Clique em um plano para carregar no formulário.", color=CoresScada.TEXTO_SUAVE, size=12),
        ],
        spacing=12,
        expand=True,
    )

    return ft.Container(
        content=ft.Row(
            controls=[tabela, formulario],
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
        padding=16,
        expand=True,
    )
