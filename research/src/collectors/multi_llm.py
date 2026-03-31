"""
Coletor multi-LLM para pesquisa de citações.

Consulta múltiplos provedores de LLM (ChatGPT, Gemini, Claude e Perplexity)
e compara as citações obtidas entre eles.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Optional

from research.src.collectors.base import (
    BaseCollector,
    CollectionResult,
    ParsedCitation,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------

@dataclass
class CitationDetail:
    """Detalhe de citação por provedor."""

    provider: str
    brand: str
    context: str
    sentiment: str
    position: int


@dataclass
class ComparisonReport:
    """Relatório de comparação de citações entre provedores."""

    consistency_score: float
    providers_citing: list[str] = field(default_factory=list)
    citation_details: list[CitationDetail] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Coletores individuais por provedor
# ---------------------------------------------------------------------------

class ChatGPTCollector(BaseCollector):
    """Coletor de citações via ChatGPT (OpenAI)."""

    def __init__(self, api_key: Optional[str] = None, db_path: Optional[str] = None) -> None:
        """
        Inicializa o coletor do ChatGPT.

        Args:
            api_key: Chave de API da OpenAI.
            db_path: Caminho para o banco de dados SQLite.
        """
        super().__init__(provider_name="chatgpt", db_path=db_path)
        self.api_key = api_key

    def collect(self, query: str) -> CollectionResult:
        """
        Coleta citações enviando a consulta ao ChatGPT.

        Args:
            query: Pergunta a ser enviada ao modelo.

        Returns:
            ``CollectionResult`` com resposta e citações extraídas.
        """
        # Placeholder — a integração real com a API será implementada
        # quando as credenciais estiverem configuradas.
        logger.info("Coletando citações do ChatGPT para: %s", query)
        return CollectionResult(
            query=query,
            provider=self.provider_name,
            response="",
            citations=[],
            metadata={"model": "gpt-4"},
        )


class GeminiCollector(BaseCollector):
    """Coletor de citações via Gemini (Google)."""

    def __init__(self, api_key: Optional[str] = None, db_path: Optional[str] = None) -> None:
        """
        Inicializa o coletor do Gemini.

        Args:
            api_key: Chave de API do Google AI.
            db_path: Caminho para o banco de dados SQLite.
        """
        super().__init__(provider_name="gemini", db_path=db_path)
        self.api_key = api_key

    def collect(self, query: str) -> CollectionResult:
        """
        Coleta citações enviando a consulta ao Gemini.

        Args:
            query: Pergunta a ser enviada ao modelo.

        Returns:
            ``CollectionResult`` com resposta e citações extraídas.
        """
        logger.info("Coletando citações do Gemini para: %s", query)
        return CollectionResult(
            query=query,
            provider=self.provider_name,
            response="",
            citations=[],
            metadata={"model": "gemini-pro"},
        )


class ClaudeCollector(BaseCollector):
    """Coletor de citações via Claude (Anthropic)."""

    def __init__(self, api_key: Optional[str] = None, db_path: Optional[str] = None) -> None:
        """
        Inicializa o coletor do Claude.

        Args:
            api_key: Chave de API da Anthropic.
            db_path: Caminho para o banco de dados SQLite.
        """
        super().__init__(provider_name="claude", db_path=db_path)
        self.api_key = api_key

    def collect(self, query: str) -> CollectionResult:
        """
        Coleta citações enviando a consulta ao Claude.

        Args:
            query: Pergunta a ser enviada ao modelo.

        Returns:
            ``CollectionResult`` com resposta e citações extraídas.
        """
        logger.info("Coletando citações do Claude para: %s", query)
        return CollectionResult(
            query=query,
            provider=self.provider_name,
            response="",
            citations=[],
            metadata={"model": "claude-sonnet"},
        )


class PerplexityCollector(BaseCollector):
    """Coletor de citações via Perplexity."""

    def __init__(self, api_key: Optional[str] = None, db_path: Optional[str] = None) -> None:
        """
        Inicializa o coletor do Perplexity.

        Args:
            api_key: Chave de API do Perplexity.
            db_path: Caminho para o banco de dados SQLite.
        """
        super().__init__(provider_name="perplexity", db_path=db_path)
        self.api_key = api_key

    def collect(self, query: str) -> CollectionResult:
        """
        Coleta citações enviando a consulta ao Perplexity.

        Args:
            query: Pergunta a ser enviada ao modelo.

        Returns:
            ``CollectionResult`` com resposta e citações extraídas.
        """
        logger.info("Coletando citações do Perplexity para: %s", query)
        return CollectionResult(
            query=query,
            provider=self.provider_name,
            response="",
            citations=[],
            metadata={"model": "perplexity-online"},
        )


# ---------------------------------------------------------------------------
# Coletor multi-LLM
# ---------------------------------------------------------------------------

class MultiLLMCollector:
    """
    Coletor que orquestra consultas a múltiplos provedores de LLM.

    Consulta ChatGPT, Gemini, Claude e Perplexity simultaneamente
    e permite comparar as citações obtidas entre os provedores.
    """

    def __init__(
        self,
        collectors: Optional[list[BaseCollector]] = None,
        db_path: Optional[str] = None,
    ) -> None:
        """
        Inicializa o coletor multi-LLM.

        Args:
            collectors: Lista opcional de coletores. Se ``None``,
                        instancia os 4 coletores padrão.
            db_path: Caminho para o banco de dados SQLite.
        """
        if collectors:
            self._collectors = collectors
        else:
            self._collectors = [
                ChatGPTCollector(db_path=db_path),
                GeminiCollector(db_path=db_path),
                ClaudeCollector(db_path=db_path),
                PerplexityCollector(db_path=db_path),
            ]

    def collect_all(self, queries: list[str]) -> list[CollectionResult]:
        """
        Executa a coleta em todos os provedores para todas as consultas.

        Args:
            queries: Lista de perguntas a serem enviadas aos LLMs.

        Returns:
            Lista de ``CollectionResult`` com todos os resultados.
        """
        results: list[CollectionResult] = []

        for query in queries:
            for collector in self._collectors:
                try:
                    result = collector.collect(query)
                    results.append(result)
                    logger.info(
                        "Coleta concluída: provedor=%s, consulta='%s'",
                        collector.provider_name,
                        query[:50],
                    )
                except Exception:
                    logger.exception(
                        "Erro na coleta: provedor=%s, consulta='%s'",
                        collector.provider_name,
                        query[:50],
                    )

        return results

    def compare_citations(
        self, results: list[CollectionResult]
    ) -> ComparisonReport:
        """
        Compara citações entre os diferentes provedores de LLM.

        Calcula a consistência das citações e identifica quais
        provedores mencionaram quais marcas.

        Args:
            results: Lista de resultados de coleta a serem comparados.

        Returns:
            ``ComparisonReport`` com a análise comparativa.
        """
        providers_with_citations: set[str] = set()
        all_details: list[CitationDetail] = []
        brands_by_provider: dict[str, set[str]] = {}

        for result in results:
            if result.citations:
                providers_with_citations.add(result.provider)

            provider_brands: set[str] = set()
            for citation in result.citations:
                provider_brands.add(citation.brand)
                all_details.append(
                    CitationDetail(
                        provider=result.provider,
                        brand=citation.brand,
                        context=citation.context,
                        sentiment=citation.sentiment,
                        position=citation.position,
                    )
                )
            if provider_brands:
                brands_by_provider.setdefault(result.provider, set()).update(
                    provider_brands
                )

        # Calcular consistência: proporção de marcas citadas por todos os provedores
        if brands_by_provider:
            all_brands = set()
            for brands in brands_by_provider.values():
                all_brands.update(brands)

            if all_brands:
                num_providers = len(brands_by_provider)
                consistent_brands = sum(
                    1
                    for brand in all_brands
                    if sum(
                        1
                        for brands in brands_by_provider.values()
                        if brand in brands
                    )
                    == num_providers
                )
                consistency_score = (consistent_brands / len(all_brands)) * 100
            else:
                consistency_score = 0.0
        else:
            consistency_score = 0.0

        return ComparisonReport(
            consistency_score=round(consistency_score, 2),
            providers_citing=sorted(providers_with_citations),
            citation_details=all_details,
        )
