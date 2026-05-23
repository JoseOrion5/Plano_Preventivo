from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Literal


NivelAlerta = Literal["OK", "ATENÇÃO", "VENCIDO"]
StatusParecer = Literal["Pendente", "Em análise", "Aprovado", "Reprovado"]
TipoComponente = Literal["Mecânico", "Elétrico"]
CriterioPlano = Literal["Horas", "kWh", "Condição", "Todos"]


def _agora_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def _parse_data_hora(valor: str) -> datetime:
    return datetime.strptime(valor, "%Y-%m-%d %H:%M")


def _horas_entre(inicio: str, fim: str) -> float:
    dt_i = _parse_data_hora(inicio)
    dt_f = _parse_data_hora(fim)
    total = (dt_f - dt_i).total_seconds() / 3600.0
    return max(0.0, total)


@dataclass
class EstadoApp:
    reator_selecionado_id: str | None = None
    componente_selecionado_id: str | None = None

    reatores: list[dict[str, Any]] = field(default_factory=list)
    eventos: list[dict[str, Any]] = field(default_factory=list)
    leituras: list[dict[str, Any]] = field(default_factory=list)
    componentes: list[dict[str, Any]] = field(default_factory=list)
    planos: list[dict[str, Any]] = field(default_factory=list)
    pareceres: list[dict[str, Any]] = field(default_factory=list)

    def obter_reator(self, reator_id: str) -> dict[str, Any] | None:
        return next((r for r in self.reatores if r.get("ReatorID") == reator_id), None)

    def listar_reatores(self) -> list[dict[str, Any]]:
        return list(self.reatores)

    def adicionar_ou_editar_reator(self, dados: dict[str, Any]) -> None:
        reator_id = str(dados.get("ReatorID", "")).strip()
        if not reator_id:
            raise ValueError("ReatorID é obrigatório.")
        existente = self.obter_reator(reator_id)
        if existente is None:
            self.reatores.append(dict(dados))
        else:
            existente.update(dados)
        if self.reator_selecionado_id is None:
            self.reator_selecionado_id = reator_id

    def adicionar_evento(self, dados: dict[str, Any]) -> None:
        evento_id = str(dados.get("EventoID", "")).strip()
        if not evento_id:
            evento_id = f"EV-{len(self.eventos)+1:03d}"
            dados["EventoID"] = evento_id
        if "ReatorID" not in dados or not str(dados["ReatorID"]).strip():
            dados["ReatorID"] = self.reator_selecionado_id or "R-001"
        inicio = str(dados.get("Início", "")).strip()
        fim = str(dados.get("Fim", "")).strip()
        potencia_media = float(dados.get("Potência média", 0.0) or 0.0)
        horas = _horas_entre(inicio, fim) if (inicio and fim) else 0.0
        kwh = potencia_media * horas
        dados["Horas"] = round(horas, 2)
        dados["kWh"] = round(kwh, 2)
        self.eventos.append(dict(dados))

    def adicionar_leituras_mock(self, quantidade: int = 10) -> None:
        base = datetime.now().replace(second=0, microsecond=0) - timedelta(minutes=quantidade * 5)
        for i in range(quantidade):
            ts = base + timedelta(minutes=i * 5)
            potencia = 45 + (i % 5) * 3
            self.leituras.append(
                {
                    "ReatorID": self.reator_selecionado_id or "R-001",
                    "Timestamp": ts.strftime("%Y-%m-%d %H:%M"),
                    "Potência": float(potencia),
                }
            )

    def adicionar_ou_editar_componente(self, dados: dict[str, Any]) -> None:
        componente_id = str(dados.get("ComponenteID", "")).strip()
        if not componente_id:
            raise ValueError("ComponenteID é obrigatório.")
        existente = next((c for c in self.componentes if c.get("ComponenteID") == componente_id), None)
        if existente is None:
            self.componentes.append(dict(dados))
        else:
            existente.update(dados)

    def adicionar_ou_editar_plano(self, dados: dict[str, Any]) -> None:
        plano_id = str(dados.get("PlanoID", "")).strip()
        if not plano_id:
            plano_id = f"PL-{len(self.planos)+1:03d}"
            dados["PlanoID"] = plano_id
        componente_id = str(dados.get("ComponenteID", "")).strip()
        if not componente_id:
            raise ValueError("ComponenteID é obrigatório.")
        existente = next((p for p in self.planos if p.get("PlanoID") == plano_id), None)
        if existente is None:
            self.planos.append(dict(dados))
        else:
            existente.update(dados)

    def listar_eventos_reator(self, reator_id: str | None) -> list[dict[str, Any]]:
        if not reator_id:
            return []
        return [e for e in self.eventos if e.get("ReatorID") == reator_id]

    def totais_oficiais(self, reator_id: str | None) -> tuple[float, float]:
        eventos = self.listar_eventos_reator(reator_id)
        horas = sum(float(e.get("Horas", 0.0) or 0.0) for e in eventos)
        kwh = sum(float(e.get("kWh", 0.0) or 0.0) for e in eventos)
        return round(horas, 2), round(kwh, 2)

    def _obter_plano_por_componente(self, componente_id: str) -> dict[str, Any] | None:
        return next((p for p in self.planos if p.get("ComponenteID") == componente_id), None)

    def _nivel_por_percentual(self, percentual: float, antecedencia_pct: float) -> NivelAlerta:
        if percentual >= 1.0:
            return "VENCIDO"
        limiar_atencao = max(0.0, 1.0 - (antecedencia_pct / 100.0))
        if percentual >= limiar_atencao:
            return "ATENÇÃO"
        return "OK"

    def gerar_alertas(self, reator_id: str | None) -> list[dict[str, Any]]:
        total_horas, total_kwh = self.totais_oficiais(reator_id)
        alertas: list[dict[str, Any]] = []

        for comp in self.componentes:
            if comp.get("ReatorID") != (reator_id or comp.get("ReatorID")):
                if reator_id is not None and comp.get("ReatorID") != reator_id:
                    continue

            componente_id = str(comp.get("ComponenteID", "")).strip()
            nome = str(comp.get("Nome", "")).strip()
            tipo: TipoComponente = comp.get("Tipo", "Mecânico")
            marco_horas = float(comp.get("Última troca horas", 0.0) or 0.0)
            marco_kwh = float(comp.get("Última troca kWh", 0.0) or 0.0)
            condicao = float(comp.get("Condição %", 0.0) or 0.0)

            plano = self._obter_plano_por_componente(componente_id)
            if not plano:
                continue

            criterio: CriterioPlano = plano.get("Critério", "Horas")
            limite_horas = float(plano.get("Limite horas", 0.0) or 0.0)
            limite_kwh = float(plano.get("Limite kWh", 0.0) or 0.0)
            antecedencia = float(plano.get("Antecedência %", 10.0) or 10.0)

            perc_horas = 0.0
            perc_kwh = 0.0

            consumo_horas = max(0.0, total_horas - marco_horas)
            consumo_kwh = max(0.0, total_kwh - marco_kwh)

            if limite_horas > 0:
                perc_horas = consumo_horas / limite_horas
            if limite_kwh > 0:
                perc_kwh = consumo_kwh / limite_kwh

            percentual = 0.0
            if criterio == "Horas":
                percentual = perc_horas
            elif criterio == "kWh":
                percentual = perc_kwh
            elif criterio == "Condição":
                percentual = max(0.0, min(1.0, condicao / 100.0))
            else:
                percentual = max(perc_horas, perc_kwh, max(0.0, min(1.0, condicao / 100.0)))

            nivel = self._nivel_por_percentual(percentual, antecedencia)
            percentual_pct = round(max(0.0, percentual) * 100.0, 1)

            acao = "Monitorar"
            if nivel == "ATENÇÃO":
                acao = "Planejar manutenção"
            elif nivel == "VENCIDO":
                acao = "Executar manutenção"

            alertas.append(
                {
                    "ComponenteID": componente_id,
                    "Componente": nome or componente_id,
                    "Tipo": tipo,
                    "Critério": criterio,
                    "Percentual consumo": percentual_pct,
                    "Nível": nivel,
                    "Ação sugerida": acao,
                    "Total horas": total_horas,
                    "Total kWh": total_kwh,
                }
            )

        alertas.sort(key=lambda a: float(a.get("Percentual consumo", 0.0) or 0.0), reverse=True)
        return alertas

    def abrir_parecer_a_partir_alerta(self, alerta: dict[str, Any]) -> dict[str, Any]:
        componente_id = str(alerta.get("ComponenteID", "")).strip()
        existente = next((p for p in self.pareceres if p.get("ComponenteID") == componente_id and p.get("Status") in {"Pendente", "Em análise"}), None)
        if existente is not None:
            return existente

        parecer_id = f"PA-{len(self.pareceres)+1:03d}"
        novo = {
            "ParecerID": parecer_id,
            "ComponenteID": componente_id,
            "Componente": alerta.get("Componente"),
            "Motivo": f"Alerta {alerta.get('Nível')} ({alerta.get('Percentual consumo')}%)",
            "Responsável": "Engenharia",
            "Prazo": (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%d"),
            "Status": "Pendente",
            "Conclusão": "",
            "Criado em": _agora_str(),
        }
        self.pareceres.append(novo)
        return novo

    def atualizar_parecer(self, parecer_id: str, status: StatusParecer, conclusao: str) -> None:
        parecer = next((p for p in self.pareceres if p.get("ParecerID") == parecer_id), None)
        if parecer is None:
            raise ValueError("Parecer não encontrado.")
        parecer["Status"] = status
        parecer["Conclusão"] = conclusao

    def contagem_pareceres_pendentes(self) -> int:
        return sum(1 for p in self.pareceres if p.get("Status") == "Pendente")

