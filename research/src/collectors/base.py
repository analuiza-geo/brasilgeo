"""
Coletor base para citações de LLMs.

Define a interface abstrata que todos os coletores devem implementar,
além das estruturas de dados para resultados e citações.
"""

from __future__ import annotations

import json
import sqlite3
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------

@dataclass
class ParsedCitation:
    """Citação extraída e interpretada a partir da resposta de um LLM."""

    brand: str
    context: str
    sentiment: str  # "positive", "neutral" ou "negative"
    position: int


@dataclass
class CollectionResult:
    """Resultado completo de uma coleta de citações."""

    query: str
    provider: str
    response: str
    citations: list[ParsedCitation] = field(default_factory=list)
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    metadata: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Classe base abstrata
# ---------------------------------------------------------------------------

class BaseCollector(ABC):
    """
    Classe base abstrata para coletores de citações.

    Todos os coletores específicos (ChatGPT, Gemini, Claude, Perplexity)
    devem herdar desta classe e implementar o método ``collect``.
    """

    def __init__(self, provider_name: str, db_path: Optional[str] = None) -> None:
        """
        Inicializa o coletor base.

        Args:
            provider_name: Nome do provedor de LLM (ex: "chatgpt").
            db_path: Caminho opcional para o banco de dados SQLite.
        """
        self.provider_name = provider_name
        self.db_path = db_path

    @abstractmethod
    def collect(self, query: str) -> CollectionResult:
        """
        Coleta citações para uma consulta específica.

        Args:
            query: Pergunta ou consulta a ser enviada ao LLM.

        Returns:
            ``CollectionResult`` com a resposta e citações extraídas.
        """

    def parse_response(self, raw: str) -> ParsedCitation:
        """
        Analisa a resposta bruta do LLM e extrai uma citação.

        Implementação padrão que busca menções de marca no texto
        e determina o sentimento com base em palavras-chave.

        Args:
            raw: Texto bruto da resposta do LLM.

        Returns:
            ``ParsedCitation`` com os dados extraídos.
        """
        # Determinação simplificada de sentimento
        positive_keywords = [
            "excelente", "ótimo", "recomendado", "líder", "melhor",
            "destaque", "inovador", "referência", "confiável",
        ]
        negative_keywords = [
            "problema", "falha", "limitação", "fraco", "ruim",
            "insuficiente", "deficiente", "crítica",
        ]

        raw_lower = raw.lower()
        positive_count = sum(1 for kw in positive_keywords if kw in raw_lower)
        negative_count = sum(1 for kw in negative_keywords if kw in raw_lower)

        if positive_count > negative_count:
            sentiment = "positive"
        elif negative_count > positive_count:
            sentiment = "negative"
        else:
            sentiment = "neutral"

        return ParsedCitation(
            brand="",
            context=raw[:500] if len(raw) > 500 else raw,
            sentiment=sentiment,
            position=0,
        )

    def save(self, result: CollectionResult) -> None:
        """
        Salva o resultado da coleta no banco de dados SQLite.

        Args:
            result: Resultado da coleta a ser persistido.

        Raises:
            ValueError: Se o caminho do banco de dados não foi configurado.
        """
        if not self.db_path:
            raise ValueError(
                "Caminho do banco de dados não configurado. "
                "Informe 'db_path' ao instanciar o coletor."
            )

        conn = sqlite3.connect(self.db_path)
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO collections (query, provider, response, timestamp, metadata)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    result.query,
                    result.provider,
                    result.response,
                    result.timestamp,
                    json.dumps(result.metadata, ensure_ascii=False),
                ),
            )
            collection_id = cursor.lastrowid

            for citation in result.citations:
                cursor.execute(
                    """
                    INSERT INTO citations
                        (collection_id, brand, context, sentiment, position)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        collection_id,
                        citation.brand,
                        citation.context,
                        citation.sentiment,
                        citation.position,
                    ),
                )

            conn.commit()
        finally:
            conn.close()
