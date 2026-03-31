"""
Circuit Breaker para proteção contra provedores LLM instáveis.
Implementa padrão CLOSED -> OPEN -> HALF_OPEN com transições automáticas.
"""

from __future__ import annotations

import time
from enum import Enum
from typing import Any, Callable


class CircuitState(Enum):
    """Estados do circuit breaker."""
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"


class CircuitOpenError(Exception):
    """Exceção levantada quando o circuito está aberto."""
    pass


class CircuitBreaker:
    """
    Circuit Breaker que protege chamadas a provedores LLM.

    Transições:
    - CLOSED -> OPEN: após atingir o limiar de falhas
    - OPEN -> HALF_OPEN: após o timeout de recuperação
    - HALF_OPEN -> CLOSED: após uma chamada bem-sucedida
    - HALF_OPEN -> OPEN: após uma falha na tentativa de recuperação
    """

    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        recovery_timeout: float = 60.0,
    ):
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout

        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._success_count = 0
        self._last_failure_time: float = 0.0

    @property
    def state(self) -> CircuitState:
        """Estado atual com verificação automática de transição OPEN -> HALF_OPEN."""
        if self._state == CircuitState.OPEN:
            elapsed = time.time() - self._last_failure_time
            if elapsed >= self.recovery_timeout:
                self._state = CircuitState.HALF_OPEN
        return self._state

    async def call(self, func: Callable, *args: Any, **kwargs: Any) -> Any:
        """
        Executa a função protegida pelo circuit breaker.
        Levanta CircuitOpenError se o circuito estiver aberto.
        """
        current_state = self.state

        if current_state == CircuitState.OPEN:
            raise CircuitOpenError(
                f"Circuito '{self.name}' aberto. "
                f"Recuperação em {self._time_until_recovery():.0f}s."
            )

        try:
            result = await func(*args, **kwargs)
            self.record_success()
            return result
        except CircuitOpenError:
            raise
        except Exception as e:
            self.record_failure()
            raise

    def record_success(self) -> None:
        """Registra uma chamada bem-sucedida."""
        self._failure_count = 0
        self._success_count += 1

        if self._state == CircuitState.HALF_OPEN:
            self._state = CircuitState.CLOSED

    def record_failure(self) -> None:
        """Registra uma falha e transiciona se necessário."""
        self._failure_count += 1
        self._last_failure_time = time.time()

        if self._state == CircuitState.HALF_OPEN:
            self._state = CircuitState.OPEN

        elif self._state == CircuitState.CLOSED:
            if self._failure_count >= self.failure_threshold:
                self._state = CircuitState.OPEN

    def reset(self) -> None:
        """Reseta o circuit breaker para o estado inicial."""
        self._state = CircuitState.CLOSED
        self._failure_count = 0
        self._success_count = 0
        self._last_failure_time = 0.0

    def _time_until_recovery(self) -> float:
        """Calcula tempo restante até tentativa de recuperação."""
        if self._state != CircuitState.OPEN:
            return 0.0
        elapsed = time.time() - self._last_failure_time
        return max(0.0, self.recovery_timeout - elapsed)

    def status(self) -> dict:
        """Retorna status do circuit breaker."""
        return {
            "name": self.name,
            "state": self.state.value,
            "failure_count": self._failure_count,
            "success_count": self._success_count,
            "time_until_recovery": f"{self._time_until_recovery():.0f}s",
        }
