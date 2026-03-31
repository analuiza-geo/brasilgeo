"""
Pipeline de execução paralela em ondas (waves).
Executa subtarefas com retry, timeout e tratamento de erros.
"""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .orchestrator import SubTask, SubTaskResult


MAX_RETRIES = 3
DEFAULT_TIMEOUT = 60
BACKOFF_BASE = 2


@dataclass
class PipelineResult:
    """Resultado consolidado da execução do pipeline."""
    results: list
    total_waves: int
    total_time: float
    failures: int


class Pipeline:
    """
    Executa subtarefas em ondas paralelas.
    Cada onda contém subtarefas independentes que podem rodar simultaneamente.
    """

    def __init__(self, max_retries: int = MAX_RETRIES, default_timeout: int = DEFAULT_TIMEOUT):
        self.max_retries = max_retries
        self.default_timeout = default_timeout

    async def execute_subtask(self, subtask: SubTask) -> SubTaskResult:
        """
        Executa uma única subtarefa com retry e backoff exponencial.
        """
        from .orchestrator import SubTaskResult

        last_error = ""

        for attempt in range(self.max_retries):
            try:
                start = time.time()
                output = await asyncio.wait_for(
                    self._call_provider(subtask),
                    timeout=self.default_timeout,
                )
                latency = time.time() - start

                return SubTaskResult(
                    subtask_id=subtask.id,
                    provider=subtask.provider,
                    output=output,
                    tokens_used=len(output.split()) * 2,
                    cost=0.0,
                    latency=latency,
                    success=True,
                )

            except asyncio.TimeoutError:
                last_error = f"Timeout apos {self.default_timeout}s (tentativa {attempt + 1})"
            except Exception as e:
                last_error = f"{type(e).__name__}: {e} (tentativa {attempt + 1})"

            if attempt < self.max_retries - 1:
                await asyncio.sleep(BACKOFF_BASE ** attempt)

        return SubTaskResult(
            subtask_id=subtask.id,
            provider=subtask.provider,
            output="",
            tokens_used=0,
            cost=0.0,
            latency=0.0,
            success=False,
            error=last_error,
        )

    async def execute_wave(self, subtasks: list[SubTask]) -> list:
        """Executa uma onda de subtarefas em paralelo."""
        tasks = [self.execute_subtask(st) for st in subtasks]
        return await asyncio.gather(*tasks)

    async def run(self, waves: list[list[SubTask]]) -> list:
        """
        Executa todas as ondas sequencialmente.
        Dentro de cada onda, as subtarefas rodam em paralelo.
        """
        all_results = []

        for wave in waves:
            wave_results = await self.execute_wave(wave)
            all_results.extend(wave_results)

        return all_results

    async def _call_provider(self, subtask: SubTask) -> str:
        """
        Chamada ao provedor LLM.
        Implementação placeholder — deve ser substituída pela integração real.
        """
        await asyncio.sleep(0.1)
        return f"[{subtask.provider}] Resultado para: {subtask.description[:100]}"
