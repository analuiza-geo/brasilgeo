"""
Controle de custos (FinOps) por provedor LLM.
Monitora gastos, autoriza chamadas dentro do orçamento e gera relatórios.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime


PRICING = {
    "openai": 0.03,
    "anthropic": 0.025,
    "google": 0.001,
    "mistral": 0.002,
    "cohere": 0.001,
}

DEFAULT_DAILY_LIMIT = 10.0
DEFAULT_MONTHLY_LIMIT = 200.0
ALERT_THRESHOLD = 0.8


@dataclass
class UsageRecord:
    """Registro de uso de um provedor."""
    provider: str
    tokens: int
    cost: float
    timestamp: float


@dataclass
class FinOpsReport:
    """Relatório de uso e custos."""
    period: str
    total_cost: float
    cost_by_provider: dict[str, float]
    tokens_by_provider: dict[str, int]
    budget_remaining: float
    budget_utilization: float
    alerts: list[str]


class FinOpsController:
    """
    Controlador de custos que monitora gastos com provedores LLM,
    autoriza chamadas dentro do orçamento e gera alertas.
    """

    def __init__(
        self,
        config_path: str = "",
        daily_limit: float = DEFAULT_DAILY_LIMIT,
        monthly_limit: float = DEFAULT_MONTHLY_LIMIT,
    ):
        self.daily_limit = daily_limit
        self.monthly_limit = monthly_limit
        self._records: list[UsageRecord] = []

    def estimate_cost(self, provider: str, tokens: int) -> float:
        """Estima o custo de uma chamada baseado no provedor e tokens."""
        rate = PRICING.get(provider, 0.03)
        return (tokens / 1000) * rate

    def authorize(self, provider: str, estimated_cost: float) -> bool:
        """
        Verifica se a chamada está dentro do orçamento diário e mensal.
        Retorna True se autorizada, False se excede o limite.
        """
        daily_spent = self._daily_total()
        monthly_spent = self._monthly_total()

        if daily_spent + estimated_cost > self.daily_limit:
            return False
        if monthly_spent + estimated_cost > self.monthly_limit:
            return False

        return True

    def record_usage(self, provider: str, tokens: int, cost: float) -> None:
        """Registra uso de um provedor."""
        self._records.append(UsageRecord(
            provider=provider,
            tokens=tokens,
            cost=cost,
            timestamp=time.time(),
        ))

    def get_report(self, period: str = "daily") -> FinOpsReport:
        """Gera relatório de uso para o período especificado."""
        if period == "daily":
            records = self._daily_records()
            limit = self.daily_limit
        else:
            records = self._monthly_records()
            limit = self.monthly_limit

        cost_by_provider: dict[str, float] = {}
        tokens_by_provider: dict[str, int] = {}

        for r in records:
            cost_by_provider[r.provider] = cost_by_provider.get(r.provider, 0) + r.cost
            tokens_by_provider[r.provider] = tokens_by_provider.get(r.provider, 0) + r.tokens

        total_cost = sum(cost_by_provider.values())
        utilization = total_cost / limit if limit > 0 else 0

        alerts = []
        if utilization >= 0.95:
            alerts.append(f"CRITICO: Utilizacao de orcamento em {utilization:.0%}")
        elif utilization >= ALERT_THRESHOLD:
            alerts.append(f"ALERTA: Utilizacao de orcamento em {utilization:.0%}")

        return FinOpsReport(
            period=period,
            total_cost=total_cost,
            cost_by_provider=cost_by_provider,
            tokens_by_provider=tokens_by_provider,
            budget_remaining=limit - total_cost,
            budget_utilization=utilization,
            alerts=alerts,
        )

    def _daily_records(self) -> list[UsageRecord]:
        today = datetime.now().date()
        return [
            r for r in self._records
            if datetime.fromtimestamp(r.timestamp).date() == today
        ]

    def _monthly_records(self) -> list[UsageRecord]:
        now = datetime.now()
        return [
            r for r in self._records
            if datetime.fromtimestamp(r.timestamp).month == now.month
            and datetime.fromtimestamp(r.timestamp).year == now.year
        ]

    def _daily_total(self) -> float:
        return sum(r.cost for r in self._daily_records())

    def _monthly_total(self) -> float:
        return sum(r.cost for r in self._monthly_records())
