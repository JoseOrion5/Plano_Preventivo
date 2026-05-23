from __future__ import annotations

import flet as ft


class CoresScada:
    FUNDO = "#0B0F14"
    PAINEL = "#121A24"
    CARTAO = "#162231"
    CARTAO_BORDA = "#223247"
    TEXTO = "#E6EEF7"
    TEXTO_SUAVE = "#A9B7C6"

    OK = "#2ECC71"
    ATENCAO = "#F1C40F"
    VENCIDO = "#E74C3C"
    INFO = "#3498DB"


def aplicar_tema_scada(page: ft.Page) -> None:
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = CoresScada.FUNDO
    page.padding = 0
    page.spacing = 0
    page.window_min_width = 1100
    page.window_min_height = 720

