from __future__ import annotations

import flet as ft

from componentes.badge_status import badge_status
from componentes.cartao_kpi import cartao_kpi
from componentes.tema_scada import CoresScada
from servicos.estado_app import EstadoApp


def construir(page: ft.Page, estado: EstadoApp, navegar, atualizar) -> ft.Control:
    reator_id = estado.reator_selecionado_id
    horas, kwh = estado.totais_oficiais(reator_id)
    alertas = estado.gerar_alertas(reator_id)
    qtd_atencao = sum(1 for a in alertas if a.get("Nível") == "ATENÇÃO")
    qtd_vencido = sum(1 for a in alertas if a.get("Nível") == "VENCIDO")
    qtd_parecer_pendente = estado.contagem_pareceres_pendentes()

    dropdown_reator = ft.Dropdown(
        options=[ft.dropdown.Option(r.get("ReatorID")) for r in estado.listar_reatores()],
        value=reator_id,
        width=180,
        content_padding=10,
        border_color=CoresScada.CARTAO_BORDA,
        bgcolor=CoresScada.PAINEL,
        color=CoresScada.TEXTO,
        on_select=lambda e: _selecionar_reator(estado, str(e.control.value), atualizar),
    )

    topo_alertas = alertas[:5]
    itens_alertas: list[ft.Control] = []
    for a in topo_alertas:
        nivel = str(a.get("Nível"))
        itens_alertas.append(
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Text(str(a.get("Componente")), color=CoresScada.TEXTO, size=12, expand=True),
                        badge_status(nivel, nivel),
                        ft.Text(f'{a.get("Percentual consumo", 0)}%', color=CoresScada.TEXTO_SUAVE, size=12),
                        ft.OutlinedButton(
                            "Abrir",
                            on_click=lambda _, alerta=a: _abrir_alerta(estado, alerta, navegar),
                            style=ft.ButtonStyle(color=CoresScada.TEXTO),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                bgcolor=CoresScada.PAINEL,
                border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
                border_radius=10,
                padding=12,
            )
        )

    if not itens_alertas:
        itens_alertas.append(
            ft.Container(
                content=ft.Text("Sem alertas (mock)", color=CoresScada.TEXTO_SUAVE),
                bgcolor=CoresScada.PAINEL,
                border=ft.Border.all(1, CoresScada.CARTAO_BORDA),
                border_radius=10,
                padding=16,
            )
        )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text("Painel", color=CoresScada.TEXTO, size=18, weight=ft.FontWeight.W_700),
                        ft.Container(expand=True),
                        ft.Text("Reator (Painel):", color=CoresScada.TEXTO_SUAVE, size=12),
                        dropdown_reator,
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Row(
                    controls=[
                        cartao_kpi("Horas oficiais", f"{horas:.2f} h", CoresScada.INFO, ft.Icons.TIMER_OUTLINED),
                        cartao_kpi("kWh oficiais", f"{kwh:.2f} kWh", CoresScada.INFO, ft.Icons.BOLT_OUTLINED),
                        cartao_kpi("Alertas Atenção", str(qtd_atencao), CoresScada.ATENCAO, ft.Icons.WARNING_AMBER_OUTLINED),
                        cartao_kpi("Alertas Vencido", str(qtd_vencido), CoresScada.VENCIDO, ft.Icons.ERROR_OUTLINE),
                        cartao_kpi("Pareceres Pendente", str(qtd_parecer_pendente), CoresScada.ATENCAO, ft.Icons.ASSIGNMENT_LATE_OUTLINED),
                    ],
                    wrap=True,
                    spacing=12,
                    run_spacing=12,
                ),
                ft.Container(height=8),
                ft.Text("Top alertas", color=CoresScada.TEXTO_SUAVE, size=12),
                ft.Column(controls=itens_alertas, spacing=10),
            ],
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
        ),
        padding=16,
        expand=True,
    )


def _selecionar_reator(estado: EstadoApp, reator_id: str, atualizar) -> None:
    estado.reator_selecionado_id = reator_id
    atualizar()


def _abrir_alerta(estado: EstadoApp, alerta: dict, navegar) -> None:
    estado.componente_selecionado_id = str(alerta.get("ComponenteID", "")).strip() or None
    navegar("/alertas")
