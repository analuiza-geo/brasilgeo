"""
Orquestrador principal — decomposição e roteamento de tarefas para múltiplos LLMs.
"""

from __future__ import annotations

import uuid
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .smart_router import SmartRouter
from .pipeline import Pipeline
from .finops import FinOpsController


class Complexity(Enum):
    """Níveis de complexidade de uma subtarefa."""
    SIMPLE = "SIMPLE"
    MODERATE = "MODERATE"
    COMPLEX = "COMPLEX"


@dataclass
class SubTask:
    """Representa uma subtarefa decomposta."""
    id: str
    description: str
    complexity: Complexity
    provider: str = ""
    dependencies: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class SubTaskResult:
    """Resultado da execução de uma subtarefa."""
    subtask_id: str
    provider: str
    output: str
    tokens_used: int
    cost: float
    latency: float
    success: bool
    error: str = ""


@dataclass
class OrchestratorResult:
    """Resultado consolidado da execução do orquestrador."""
    task_id: str
    subtasks: list[SubTask]
    results: list[SubTaskResult]
    total_cost: float
    total_time: float
    success: bool


class GEOOrchestrator:
    """
    Orquestrador central que recebe uma demanda, decompõe em subtarefas,
    roteia para os provedores adequados e executa em ondas paralelas.
    """

    SIMPLE_THRESHOLD = 100
    MODERATE_THRESHOLD = 500

    def __init__(self, config_path: str = "orchestrator/config/providers.yaml"):
        self.router = SmartRouter(config_path)
        self.pipeline = Pipeline()
        self.finops = FinOpsController(config_path)

    def classify_complexity(self, description: str) -> Complexity:
        """Classifica a complexidade com base no tamanho e palavras-chave."""
        token_count = len(description.split())

        complex_keywords = [
            "analise", "pesquisa", "comparacao", "estrategia",
            "pipeline", "integracao", "arquitetura", "completo"
        ]
        has_complex_keywords = any(kw in description.lower() for kw in complex_keywords)

        if token_count > self.MODERATE_THRESHOLD or has_complex_keywords:
            return Complexity.COMPLEX
        if token_count > self.SIMPLE_THRESHOLD:
            return Complexity.MODERATE
        return Complexity.SIMPLE

    def decompose(self, task: str) -> list[SubTask]:
        """
        Decompõe uma tarefa em subtarefas executáveis.
        Analisa a complexidade e cria ondas de execução respeitando dependências.
        """
        sections = [s.strip() for s in task.split("\n\n") if s.strip()]

        if len(sections) <= 1:
            sections = [s.strip() for s in task.split(". ") if s.strip()]

        subtasks = []
        for i, section in enumerate(sections):
            complexity = self.classify_complexity(section)
            provider = self.router.route_by_complexity(complexity)

            subtask = SubTask(
                id=f"st-{uuid.uuid4().hex[:8]}",
                description=section,
                complexity=complexity,
                provider=provider,
                dependencies=[subtasks[i - 1].id] if i > 0 and complexity == Complexity.COMPLEX else [],
            )
            subtasks.append(subtask)

        return subtasks

    def organize_waves(self, subtasks: list[SubTask]) -> list[list[SubTask]]:
        """Organiza subtarefas em ondas paralelas respeitando dependências."""
        completed = set()
        waves = []
        remaining = list(subtasks)

        while remaining:
            wave = []
            still_remaining = []

            for st in remaining:
                deps_met = all(d in completed for d in st.dependencies)
                if deps_met:
                    wave.append(st)
                else:
                    still_remaining.append(st)

            if not wave:
                wave = [still_remaining.pop(0)]
                still_remaining = still_remaining

            waves.append(wave)
            completed.update(st.id for st in wave)
            remaining = still_remaining

        return waves

    async def execute(self, task: str) -> OrchestratorResult:
        """Executa o pipeline completo: decompor -> rotear -> executar -> consolidar."""
        task_id = f"task-{uuid.uuid4().hex[:8]}"
        start_time = time.time()

        subtasks = self.decompose(task)

        for st in subtasks:
            if not st.provider:
                st.provider = self.router.route(st)

        waves = self.organize_waves(subtasks)
        results = await self.pipeline.run(waves)

        total_cost = sum(r.cost for r in results)
        total_time = time.time() - start_time
        success = all(r.success for r in results)

        for r in results:
            self.finops.record_usage(r.provider, r.tokens_used, r.cost)

        return OrchestratorResult(
            task_id=task_id,
            subtasks=subtasks,
            results=results,
            total_cost=total_cost,
            total_time=total_time,
            success=success,
        )
