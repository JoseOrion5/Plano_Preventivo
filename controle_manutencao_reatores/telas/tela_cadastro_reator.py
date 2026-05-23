from __future__ import annotations

import flet as ft

from componentes.tema_scada import CoresScada
from servicos.estado_app import EstadoApp


def construir(page: ft.Page, estado: EstadoApp, navegar, atualizar) -> ft.Control:
    reator_atual = estado.obter_reator(estado.reator_selecionado_id or "") if estado.reator_selecionado_id else None
    dados = reator_atual or {"ReatorID": estado.reator_selecionado_id or "R-001"}

    campo_reator_id = ft.TextField(
        label="ReatorID",
        value=str(dados.get("ReatorID", "")),
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_nome = ft.TextField(
        label="Nome",
        value=str(dados.get("Nome", "")),
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_potencia = ft.TextField(
        label="Potência nominal (kW)",
        value=str(dados.get("Potência nominal (kW)", "")),
        keyboard_type=ft.KeyboardType.NUMBER,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_local = ft.TextField(
        label="Local",
        value=str(dados.get("Local", "")),
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_fabricante = ft.TextField(
        label="Fabricante",
        value=str(dados.get("Fabricante", "")),
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_modelo = ft.TextField(
        label="Modelo",
        value=str(dados.get("Modelo", "")),
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )
    campo_obs = ft.TextField(
        label="Observações",
        value=str(dados.get("Observações", "")),
        multiline=True,
        min_lines=3,
        max_lines=5,
        bgcolor=CoresScada.PAINEL,
        border_color=CoresScada.CARTAO_BORDA,
        color=CoresScada.TEXTO,
        label_style=ft.TextStyle(color=CoresScada.TEXTO_SUAVE),
    )

    def salvar(_: ft.ControlEvent) -> None:
        try:
            potencia = float(str(campo_potencia.value or "0").replace(",", "."))
        except ValueError:
            potencia = 0.0

        estado.adicionar_ou_editar_reator(
            {
                "ReatorID": str(campo_reator_id.value or "").strip(),
                "Nome": str(campo_nome.value or "").strip(),
                "Potência nominal (kW)": potencia,
                "Local": str(campo_local.value or "").strip(),
                "Fabricante": str(campo_fabricante.value or "").strip(),
                "Modelo": str(campo_modelo.value or "").strip(),
                "Observações": str(campo_obs.value or "").strip(),
            }
        )
        estado.reator_selecionado_id = str(campo_reator_id.value or "").strip() or estado.reator_selecionado_id
        page.snack_bar = ft.SnackBar(ft.Text("Reator salvo no estado (mock).", color=CoresScada.TEXTO))
        page.snack_bar.bgcolor = CoresScada.INFO
        page.snack_bar.open = True
        atualizar()

    formulario = ft.Container(
        content=ft.Column(
            controls=[
                ft.Text("Cadastro do Reator", color=CoresScada.TEXTO, size=18, weight=ft.FontWeight.W_700),
                ft.Row([campo_reator_id, campo_nome], spacing=12),
                ft.Row([campo_potencia, campo_local], spacing=12),
                ft.Row([campo_fabricante, campo_modelo], spacing=12),
                campo_obs,
                ft.Row(
                    controls=[
                        ft.ElevatedButton(
                            "Salvar",
                            on_click=salvar,
                            style=ft.ButtonStyle(
                                bgcolor=CoresScada.INFO,
                                color=CoresScada.FUNDO,
                                padding=ft.Padding.symmetric(horizontal=18, vertical=12),
                            ),
                        ),
                        ft.OutlinedButton(
                            "Ir para Operação",
                            on_click=lambda _: navegar("/operacao"),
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
        width=860,
    )

    return ft.Container(
        content=ft.Column(controls=[formulario], scroll=ft.ScrollMode.AUTO),
        padding=16,
        expand=True,
    )
