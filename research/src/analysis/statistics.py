"""
Análise estatística de citações de LLMs.

Fornece métodos para calcular taxas de citação, analisar tendências,
comparar setores e gerar relatórios consolidados.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from research.src.collectors.base import CollectionResult


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------

@dataclass
class TrendReport:
    """Relatório de tendência de citações ao longo do tempo."""

    period: str
    citation_rates: list[float] = field(default_factory=list)
    trend_direction: str = "stable"  # "up", "down" ou "stable"
    confidence: float = 0.0


@dataclass
class SectorComparison:
    """Comparação de taxas de citação entre setores."""

    sectors: list[str] = field(default_factory=list)
    citation_rates: dict[str, float] = field(default_factory=dict)
    ranking: list[tuple[str, float]] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Analisador de citações
# ---------------------------------------------------------------------------

class CitationAnalyzer:
    """
    Analisador estatístico de citações obtidas de múltiplos LLMs.

    Permite calcular taxas de citação, identificar tendências e
    comparar desempenho entre setores.
    """

    def calculate_citation_rate(self, data: list[CollectionResult]) -> float:
        """
        Calcula a taxa de citação a partir dos resultados coletados.

        A taxa é definida como a proporção de resultados que contêm
        pelo menos uma citação, expressa como porcentagem.

        Args:
            data: Lista de resultados de coleta.

        Returns:
            Taxa de citação como porcentagem (0.0 a 100.0).
        """
        if not data:
            return 0.0

        results_with_citations = sum(
            1 for result in data if result.citations
        )
        rate = (results_with_citations / len(data)) * 100
        return round(rate, 2)

    def analyze_trends(
        self, data: list[CollectionResult], period: str = "weekly"
    ) -> TrendReport:
        """
        Analisa tendências de citação ao longo do tempo.

        Agrupa os resultados por período (diário, semanal ou mensal)
        e calcula a taxa de citação em cada intervalo.

        Args:
            data: Lista de resultados de coleta com timestamps.
            period: Granularidade temporal — "daily", "weekly" ou "monthly".

        Returns:
            ``TrendReport`` com taxas por período e direção da tendência.
        """
        if not data:
            return TrendReport(period=period)

        # Agrupar resultados por período
        buckets: dict[str, list[CollectionResult]] = {}
        for result in data:
            try:
                ts = datetime.fromisoformat(result.timestamp)
            except (ValueError, TypeError):
                continue

            if period == "daily":
                key = ts.strftime("%Y-%m-%d")
            elif period == "monthly":
                key = ts.strftime("%Y-%m")
            else:  # weekly (padrão)
                iso_year, iso_week, _ = ts.isocalendar()
                key = f"{iso_year}-S{iso_week:02d}"

            buckets.setdefault(key, []).append(result)

        # Calcular taxa para cada período
        sorted_keys = sorted(buckets.keys())
        rates: list[float] = []
        for key in sorted_keys:
            bucket_data = buckets[key]
            rate = self.calculate_citation_rate(bucket_data)
            rates.append(rate)

        # Determinar direção da tendência
        trend_direction = "stable"
        confidence = 0.0

        if len(rates) >= 2:
            first_half = rates[: len(rates) // 2]
            second_half = rates[len(rates) // 2 :]

            avg_first = sum(first_half) / len(first_half) if first_half else 0
            avg_second = sum(second_half) / len(second_half) if second_half else 0

            diff = avg_second - avg_first
            if diff > 5:
                trend_direction = "up"
            elif diff < -5:
                trend_direction = "down"

            # Confiança simplificada baseada no número de períodos
            confidence = min(95.0, len(rates) * 10.0)

        return TrendReport(
            period=period,
            citation_rates=rates,
            trend_direction=trend_direction,
            confidence=round(confidence, 2),
        )

    def compare_sectors(self, sectors: list[str]) -> SectorComparison:
        """
        Compara taxas de citação entre diferentes setores.

        Para cada setor, calcula métricas de citação e gera
        um ranking comparativo.

        Args:
            sectors: Lista de nomes de setores a serem comparados.

        Returns:
            ``SectorComparison`` com taxas e ranking por setor.
        """
        # Estrutura preparada para receber dados reais de cada setor.
        # A implementação completa depende da integração com o banco de dados.
        citation_rates: dict[str, float] = {}
        for sector in sectors:
            # Placeholder — será substituído por consulta ao banco
            citation_rates[sector] = 0.0

        ranking = sorted(
            citation_rates.items(), key=lambda item: item[1], reverse=True
        )

        return SectorComparison(
            sectors=sectors,
            citation_rates=citation_rates,
            ranking=ranking,
        )

    def generate_report(
        self, data: list[CollectionResult], format: str = "json"
    ) -> str:
        """
        Gera relatório consolidado dos dados de citação.

        Args:
            data: Lista de resultados de coleta.
            format: Formato de saída — "json", "text" ou "csv".

        Returns:
            Relatório formatado como string.
        """
        total = len(data)
        citation_rate = self.calculate_citation_rate(data)

        # Contagem por provedor
        provider_counts: dict[str, int] = {}
        provider_citation_counts: dict[str, int] = {}
        for result in data:
            provider_counts[result.provider] = (
                provider_counts.get(result.provider, 0) + 1
            )
            if result.citations:
                provider_citation_counts[result.provider] = (
                    provider_citation_counts.get(result.provider, 0) + 1
                )

        # Contagem de sentimentos
        sentiment_counts: dict[str, int] = {"positive": 0, "neutral": 0, "negative": 0}
        for result in data:
            for citation in result.citations:
                if citation.sentiment in sentiment_counts:
                    sentiment_counts[citation.sentiment] += 1

        report_data = {
            "total_coletas": total,
            "taxa_citacao_percentual": citation_rate,
            "coletas_por_provedor": provider_counts,
            "citacoes_por_provedor": provider_citation_counts,
            "distribuicao_sentimento": sentiment_counts,
        }

        if format == "json":
            return json.dumps(report_data, ensure_ascii=False, indent=2)

        if format == "csv":
            lines = ["metrica,valor"]
            lines.append(f"total_coletas,{total}")
            lines.append(f"taxa_citacao_percentual,{citation_rate}")
            for provider, count in provider_counts.items():
                lines.append(f"coletas_{provider},{count}")
            for provider, count in provider_citation_counts.items():
                lines.append(f"citacoes_{provider},{count}")
            for sentiment, count in sentiment_counts.items():
                lines.append(f"sentimento_{sentiment},{count}")
            return "\n".join(lines)

        # Formato texto (padrão alternativo)
        lines = [
            "=== Relatório de Citações ===",
            f"Total de coletas: {total}",
            f"Taxa de citação: {citation_rate}%",
            "",
            "--- Por provedor ---",
        ]
        for provider, count in provider_counts.items():
            cited = provider_citation_counts.get(provider, 0)
            lines.append(f"  {provider}: {count} coletas, {cited} com citação")
        lines.append("")
        lines.append("--- Distribuição de sentimento ---")
        for sentiment, count in sentiment_counts.items():
            lines.append(f"  {sentiment}: {count}")

        return "\n".join(lines)
