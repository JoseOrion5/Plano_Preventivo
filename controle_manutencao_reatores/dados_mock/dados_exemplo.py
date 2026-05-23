from __future__ import annotations

from datetime import datetime, timedelta

from servicos.estado_app import EstadoApp


def popular_dados_iniciais(estado: EstadoApp) -> None:
    estado.adicionar_ou_editar_reator(
        {
            "ReatorID": "R-001",
            "Nome": "Reator Principal",
            "Potência nominal (kW)": 60,
            "Local": "Área 1",
            "Fabricante": "DemoTech",
            "Modelo": "DTX-60",
            "Observações": "Protótipo SCADA (demo)",
        }
    )

    agora = datetime.now().replace(second=0, microsecond=0)
    evento_1_inicio = (agora - timedelta(hours=6)).strftime("%Y-%m-%d %H:%M")
    evento_1_fim = (agora - timedelta(hours=4)).strftime("%Y-%m-%d %H:%M")
    evento_2_inicio = (agora - timedelta(hours=3)).strftime("%Y-%m-%d %H:%M")
    evento_2_fim = (agora - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M")

    estado.adicionar_evento(
        {
            "EventoID": "EV-001",
            "ReatorID": "R-001",
            "Início": evento_1_inicio,
            "Fim": evento_1_fim,
            "Potência média": 48,
            "Operador": "Operador A",
        }
    )
    estado.adicionar_evento(
        {
            "EventoID": "EV-002",
            "ReatorID": "R-001",
            "Início": evento_2_inicio,
            "Fim": evento_2_fim,
            "Potência média": 52,
            "Operador": "Operador B",
        }
    )

    estado.adicionar_leituras_mock(quantidade=10)

    estado.adicionar_ou_editar_componente(
        {
            "ComponenteID": "C-001",
            "ReatorID": "R-001",
            "Nome": "Bomba de Circulação",
            "Tipo": "Mecânico",
            "Criticidade": 4,
            "Última troca horas": 1.0,
            "Última troca kWh": 50.0,
            "Condição %": 0.0,
        }
    )

    estado.adicionar_ou_editar_plano(
        {
            "PlanoID": "PL-001",
            "ComponenteID": "C-001",
            "Critério": "Horas",
            "Limite horas": 6.0,
            "Limite kWh": 0.0,
            "Antecedência %": 10.0,
        }
    )

    alerta = estado.gerar_alertas("R-001")[0]
    estado.abrir_parecer_a_partir_alerta(alerta)

