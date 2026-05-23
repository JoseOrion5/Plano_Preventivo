import os
import sys
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)


class TestIntegracaoImports(unittest.TestCase):
    def test_importa_modulos_principais(self):
        import componentes.barra_lateral
        import componentes.cabecalho
        import componentes.cartao_kpi
        import componentes.tabela_dados
        import componentes.badge_status
        import componentes.tema_scada
        import dados_mock.dados_exemplo
        import servicos.estado_app
        import telas.tela_painel
        import telas.tela_cadastro_reator
        import telas.tela_operacao
        import telas.tela_componentes
        import telas.tela_planos_manutencao
        import telas.tela_alertas
        import telas.tela_parecer_engenharia
        import telas.tela_relatorios

    def test_rotas_mapeiam_telas_distintas(self):
        import app
        import telas.tela_painel

        self.assertIn("/painel", app.ROTAS)
        self.assertGreaterEqual(len(app.ROTAS), 6)

        valores = list(app.ROTAS.values())
        self.assertEqual(len(set(map(id, valores))), len(valores))
        self.assertIs(app.ROTAS["/painel"], telas.tela_painel.construir)
        for rota, func in app.ROTAS.items():
            if rota == "/painel":
                continue
            self.assertIsNot(func, telas.tela_painel.construir)


if __name__ == "__main__":
    unittest.main()
