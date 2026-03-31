"""
Cache semântico utilizando similaridade de Jaccard com bigramas.
Evita chamadas repetidas a provedores LLM para consultas similares.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field


DEFAULT_SIMILARITY_THRESHOLD = 0.85
DEFAULT_TTL_SECONDS = 86400  # 24 horas


@dataclass
class CacheEntry:
    """Entrada no cache semântico."""
    query: str
    result: str
    metadata: dict
    timestamp: float
    ttl: float
    bigrams: set = field(default_factory=set, repr=False)

    @property
    def is_expired(self) -> bool:
        return (time.time() - self.timestamp) > self.ttl


class SemanticCache:
    """
    Cache semântico que identifica consultas similares usando
    similaridade de Jaccard sobre conjuntos de bigramas.
    """

    def __init__(
        self,
        similarity_threshold: float = DEFAULT_SIMILARITY_THRESHOLD,
        ttl: float = DEFAULT_TTL_SECONDS,
    ):
        self.threshold = similarity_threshold
        self.ttl = ttl
        self._entries: list[CacheEntry] = []

    @staticmethod
    def _bigrams(text: str) -> set[str]:
        """Extrai bigramas de um texto normalizado."""
        tokens = text.lower().split()
        if len(tokens) < 2:
            return set(tokens)
        return {f"{tokens[i]} {tokens[i+1]}" for i in range(len(tokens) - 1)}

    @staticmethod
    def jaccard_similarity(set_a: set, set_b: set) -> float:
        """Calcula similaridade de Jaccard entre dois conjuntos."""
        if not set_a and not set_b:
            return 1.0
        if not set_a or not set_b:
            return 0.0
        intersection = set_a & set_b
        union = set_a | set_b
        return len(intersection) / len(union)

    def get(self, query: str) -> CacheEntry | None:
        """
        Busca uma entrada semanticamente similar no cache.
        Retorna a entrada mais similar acima do threshold, ou None.
        """
        self.clear_expired()
        query_bigrams = self._bigrams(query)

        best_match = None
        best_score = 0.0

        for entry in self._entries:
            score = self.jaccard_similarity(query_bigrams, entry.bigrams)
            if score >= self.threshold and score > best_score:
                best_match = entry
                best_score = score

        return best_match

    def put(self, query: str, result: str, metadata: dict | None = None) -> None:
        """Armazena uma nova entrada no cache."""
        entry = CacheEntry(
            query=query,
            result=result,
            metadata=metadata or {},
            timestamp=time.time(),
            ttl=self.ttl,
            bigrams=self._bigrams(query),
        )
        self._entries.append(entry)

    def clear_expired(self) -> int:
        """Remove entradas expiradas. Retorna quantidade removida."""
        before = len(self._entries)
        self._entries = [e for e in self._entries if not e.is_expired]
        return before - len(self._entries)

    def clear_all(self) -> None:
        """Remove todas as entradas do cache."""
        self._entries.clear()

    @property
    def size(self) -> int:
        return len(self._entries)

    def stats(self) -> dict:
        """Retorna estatísticas do cache."""
        return {
            "total_entries": self.size,
            "threshold": self.threshold,
            "ttl_seconds": self.ttl,
        }
