"""
Roteamento adaptativo de subtarefas para provedores LLM.
Seleciona o melhor provedor com base em complexidade, custo, latência e saúde.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .orchestrator import SubTask, Complexity


@dataclass
class ProviderMetrics:
    """Métricas acumuladas de um provedor."""
    total_calls: int = 0
    total_latency: float = 0.0
    successes: int = 0
    failures: int = 0
    last_call: float = 0.0

    @property
    def avg_latency(self) -> float:
        if self.total_calls == 0:
            return 0.0
        return self.total_latency / self.total_calls

    @property
    def success_rate(self) -> float:
        if self.total_calls == 0:
            return 1.0
        return self.successes / self.total_calls


PROVIDER_CAPABILITIES = {
    "openai": {
        "strengths": ["criativo", "complexo", "multimodal"],
        "complexity_fit": ["COMPLEX", "MODERATE"],
        "cost_per_1k": 0.03,
    },
    "anthropic": {
        "strengths": ["analitico", "preciso", "seguro"],
        "complexity_fit": ["COMPLEX", "MODERATE"],
        "cost_per_1k": 0.025,
    },
    "google": {
        "strengths": ["multilingue", "rapido", "busca"],
        "complexity_fit": ["MODERATE", "SIMPLE"],
        "cost_per_1k": 0.001,
    },
    "mistral": {
        "strengths": ["eficiente", "europeu", "privacidade"],
        "complexity_fit": ["SIMPLE", "MODERATE"],
        "cost_per_1k": 0.002,
    },
    "cohere": {
        "strengths": ["embeddings", "busca", "rag"],
        "complexity_fit": ["SIMPLE"],
        "cost_per_1k": 0.001,
    },
}


class SmartRouter:
    """
    Roteador adaptativo que seleciona o melhor provedor LLM para cada subtarefa.
    Considera complexidade, custo, latência histórica e saúde do provedor.
    """

    def __init__(self, config_path: str = ""):
        self.metrics: dict[str, ProviderMetrics] = {
            name: ProviderMetrics() for name in PROVIDER_CAPABILITIES
        }

    def route(self, subtask: SubTask) -> str:
        """Seleciona o melhor provedor para a subtarefa."""
        return self.route_by_complexity(subtask.complexity)

    def route_by_complexity(self, complexity) -> str:
        """Seleciona provedor baseado na complexidade."""
        complexity_str = complexity.value if hasattr(complexity, "value") else str(complexity)

        candidates = []
        for name, caps in PROVIDER_CAPABILITIES.items():
            if complexity_str in caps["complexity_fit"]:
                score = self._score_provider(name, caps)
                candidates.append((name, score))

        if not candidates:
            return "openai"

        candidates.sort(key=lambda x: x[1], reverse=True)
        return candidates[0][0]

    def _score_provider(self, name: str, caps: dict) -> float:
        """
        Calcula pontuação de um provedor.
        Peso: taxa de sucesso (40%) + custo invertido (30%) + latência invertida (30%).
        """
        metrics = self.metrics[name]

        success_score = metrics.success_rate * 40

        max_cost = max(p["cost_per_1k"] for p in PROVIDER_CAPABILITIES.values())
        cost_score = (1 - caps["cost_per_1k"] / max_cost) * 30 if max_cost > 0 else 30

        if metrics.avg_latency > 0:
            latency_score = max(0, (1 - metrics.avg_latency / 60)) * 30
        else:
            latency_score = 25

        return success_score + cost_score + latency_score

    def update_metrics(self, provider: str, latency: float, success: bool) -> None:
        """Atualiza métricas de um provedor após uma chamada."""
        if provider not in self.metrics:
            self.metrics[provider] = ProviderMetrics()

        m = self.metrics[provider]
        m.total_calls += 1
        m.total_latency += latency
        m.last_call = time.time()

        if success:
            m.successes += 1
        else:
            m.failures += 1

    def get_provider_status(self) -> dict[str, dict]:
        """Retorna status de todos os provedores."""
        status = {}
        for name, metrics in self.metrics.items():
            status[name] = {
                "total_calls": metrics.total_calls,
                "success_rate": f"{metrics.success_rate:.1%}",
                "avg_latency": f"{metrics.avg_latency:.2f}s",
            }
        return status
