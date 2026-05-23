import os
import sys
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from servicos.estado_app import EstadoApp


class TestEstadoApp(unittest.TestCase):
    def test_totais_oficiais_por_eventos(self):
        estado = EstadoApp()
        estado.adicionar_ou_editar_reator({"ReatorID": "R-001", "Nome": "Reator"})
        estado.reator_selecionado_id = "R-001"

        estado.adicionar_evento(
            {
                "EventoID": "EV-001",
                "ReatorID": "R-001",
                "Início": "2026-01-01 10:00",
                "Fim": "2026-01-01 12:00",
                "Potência média": 50,
                "Operador": "Op",
            }
        )

        horas, kwh = estado.totais_oficiais("R-001")
        self.assertAlmostEqual(horas, 2.0, places=2)
        self.assertAlmostEqual(kwh, 100.0, places=2)

    def test_alertas_nivel_atencao_e_vencido(self):
        estado = EstadoApp()
        estado.adicionar_ou_editar_reator({"ReatorID": "R-001", "Nome": "Reator"})
        estado.reator_selecionado_id = "R-001"

        estado.adicionar_evento(
            {
                "EventoID": "EV-001",
                "ReatorID": "R-001",
                "Início": "2026-01-01 00:00",
                "Fim": "2026-01-01 09:00",
                "Potência média": 10,
                "Operador": "Op",
            }
        )

        estado.adicionar_ou_editar_componente(
            {
                "ComponenteID": "C-001",
                "ReatorID": "R-001",
                "Nome": "Componente",
                "Tipo": "Mecânico",
                "Criticidade": 3,
                "Última troca horas": 0.0,
                "Última troca kWh": 0.0,
                "Condição %": 0.0,
            }
        )
        estado.adicionar_ou_editar_plano(
            {
                "PlanoID": "PL-001",
                "ComponenteID": "C-001",
                "Critério": "Horas",
                "Limite horas": 10.0,
                "Limite kWh": 0.0,
                "Antecedência %": 10.0,
            }
        )

        alertas = estado.gerar_alertas("R-001")
        self.assertEqual(len(alertas), 1)
        self.assertEqual(alertas[0]["Nível"], "ATENÇÃO")

        estado.adicionar_evento(
            {
                "EventoID": "EV-002",
                "ReatorID": "R-001",
                "Início": "2026-01-01 09:00",
                "Fim": "2026-01-01 10:00",
                "Potência média": 10,
                "Operador": "Op",
            }
        )

        alertas = estado.gerar_alertas("R-001")
        self.assertEqual(alertas[0]["Nível"], "VENCIDO")

    def test_abrir_parecer_a_partir_alerta_reutiliza_pendente(self):
        estado = EstadoApp()
        estado.adicionar_ou_editar_reator({"ReatorID": "R-001", "Nome": "Reator"})
        estado.reator_selecionado_id = "R-001"

        alerta = {
            "ComponenteID": "C-001",
            "Componente": "Componente",
            "Nível": "ATENÇÃO",
            "Percentual consumo": 95.0,
        }
        p1 = estado.abrir_parecer_a_partir_alerta(alerta)
        p2 = estado.abrir_parecer_a_partir_alerta(alerta)
        self.assertEqual(p1["ParecerID"], p2["ParecerID"])


if __name__ == "__main__":
    unittest.main()

