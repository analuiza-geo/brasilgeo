"""
Sistema de valida\u00e7\u00e3o de qualidade em 5 camadas para cursos.

Cada camada verifica um aspecto diferente do conte\u00fado:
estrutura, precis\u00e3o, linguagem, pedagogia e consist\u00eancia.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Optional

from courses.src.accent_checker import AccentChecker


# ---------------------------------------------------------------------------
# Dataclasses de resultado
# ---------------------------------------------------------------------------

@dataclass
class LayerResult:
    """Resultado de uma camada individual de valida\u00e7\u00e3o."""

    layer_name: str
    passed: bool
    score: float
    issues: list[str] = field(default_factory=list)


@dataclass
class QualityReport:
    """Relat\u00f3rio consolidado de todas as camadas de qualidade."""

    passed: bool
    score: float
    issues: list[str] = field(default_factory=list)
    layer_results: dict[str, LayerResult] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

MINIMUM_PASSING_SCORE = 80

REQUIRED_HEADINGS_MIN = 2
MINIMUM_SECTION_LENGTH = 100
MINIMUM_CONTENT_LENGTH = 500


# ---------------------------------------------------------------------------
# Classe principal
# ---------------------------------------------------------------------------

class QualityGate:
    """
    Port\u00e3o de qualidade com 5 camadas de valida\u00e7\u00e3o.

    As camadas podem ser executadas individualmente ou em conjunto.
    O conte\u00fado s\u00f3 \u00e9 aprovado se atingir a pontua\u00e7\u00e3o m\u00ednima de 80.
    """

    LAYERS = [
        "structure",
        "accuracy",
        "language",
        "pedagogy",
        "consistency",
    ]

    def __init__(self) -> None:
        """Inicializa o port\u00e3o de qualidade e o verificador de acentua\u00e7\u00e3o."""
        self._accent_checker = AccentChecker()

    # ----- Camada 1: Estrutura ------------------------------------------------

    def validate_structure(self, content: str) -> LayerResult:
        """
        Camada 1 \u2014 Valida a estrutura do conte\u00fado.

        Verifica presen\u00e7a de t\u00edtulos/cabe\u00e7alhos, n\u00famero m\u00ednimo de se\u00e7\u00f5es
        e comprimento adequado do texto.

        Args:
            content: Texto do m\u00f3dulo ou curso a ser validado.

        Returns:
            ``LayerResult`` com pontua\u00e7\u00e3o e problemas encontrados.
        """
        issues: list[str] = []
        score = 100.0

        # Verificar cabe\u00e7alhos (formato Markdown)
        headings = re.findall(r"^#{1,6}\s+.+$", content, re.MULTILINE)
        if len(headings) < REQUIRED_HEADINGS_MIN:
            issues.append(
                f"N\u00famero insuficiente de cabe\u00e7alhos: encontrados {len(headings)}, "
                f"m\u00ednimo esperado {REQUIRED_HEADINGS_MIN}."
            )
            score -= 20

        # Verificar se\u00e7\u00f5es (divididas por cabe\u00e7alhos)
        sections = re.split(r"^#{1,6}\s+", content, flags=re.MULTILINE)
        short_sections = [
            s for s in sections if s.strip() and len(s.strip()) < MINIMUM_SECTION_LENGTH
        ]
        if short_sections:
            issues.append(
                f"{len(short_sections)} se\u00e7\u00e3o(\u00f5es) com menos de "
                f"{MINIMUM_SECTION_LENGTH} caracteres."
            )
            score -= 10 * min(len(short_sections), 3)

        # Verificar comprimento total
        if len(content.strip()) < MINIMUM_CONTENT_LENGTH:
            issues.append(
                f"Conte\u00fado muito curto: {len(content.strip())} caracteres "
                f"(m\u00ednimo: {MINIMUM_CONTENT_LENGTH})."
            )
            score -= 30

        score = max(0.0, score)
        return LayerResult(
            layer_name="structure",
            passed=score >= MINIMUM_PASSING_SCORE,
            score=score,
            issues=issues,
        )

    # ----- Camada 2: Precis\u00e3o t\u00e9cnica -----------------------------------------

    def validate_accuracy(self, content: str) -> LayerResult:
        """
        Camada 2 \u2014 Valida a precis\u00e3o t\u00e9cnica do conte\u00fado.

        Verifica presen\u00e7a de refer\u00eancias, dados quantitativos e
        afirma\u00e7\u00f5es sem fundamenta\u00e7\u00e3o.

        Args:
            content: Texto do m\u00f3dulo ou curso a ser validado.

        Returns:
            ``LayerResult`` com pontua\u00e7\u00e3o e problemas encontrados.
        """
        issues: list[str] = []
        score = 100.0

        # Verificar presen\u00e7a de refer\u00eancias ou fontes
        has_references = bool(
            re.search(
                r"(refer\u00eancia|fonte|segundo|de acordo com|conforme)",
                content,
                re.IGNORECASE,
            )
        )
        if not has_references:
            issues.append("Nenhuma refer\u00eancia ou fonte identificada no conte\u00fado.")
            score -= 15

        # Verificar presen\u00e7a de dados quantitativos
        has_data = bool(re.search(r"\d+[%,.]?\d*", content))
        if not has_data:
            issues.append("Aus\u00eancia de dados quantitativos ou estat\u00edsticas.")
            score -= 10

        # Verificar afirma\u00e7\u00f5es absolutas sem qualifica\u00e7\u00e3o
        absolute_patterns = [
            r"\bsempre\s+(funciona|resolve|garante)\b",
            r"\bnunca\s+(falha|erra)\b",
            r"\b100%\s+(garantido|certo|seguro)\b",
        ]
        for pattern in absolute_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                issues.append(
                    "Afirma\u00e7\u00e3o absoluta encontrada \u2014 considere qualificar "
                    "com evid\u00eancias ou ressalvas."
                )
                score -= 10
                break

        score = max(0.0, score)
        return LayerResult(
            layer_name="accuracy",
            passed=score >= MINIMUM_PASSING_SCORE,
            score=score,
            issues=issues,
        )

    # ----- Camada 3: Linguagem PT-BR -----------------------------------------

    def validate_language(self, content: str) -> LayerResult:
        """
        Camada 3 \u2014 Valida gram\u00e1tica e acentua\u00e7\u00e3o em portugu\u00eas brasileiro.

        Utiliza o ``AccentChecker`` para identificar erros de acentua\u00e7\u00e3o
        e verifica padr\u00f5es comuns de erro gramatical.

        Args:
            content: Texto do m\u00f3dulo ou curso a ser validado.

        Returns:
            ``LayerResult`` com pontua\u00e7\u00e3o e problemas encontrados.
        """
        issues: list[str] = []
        score = 100.0

        # Verificar acentua\u00e7\u00e3o
        accent_issues = self._accent_checker.check(content)
        if accent_issues:
            unique_words = {issue.word.lower() for issue in accent_issues}
            issues.append(
                f"Encontrados {len(accent_issues)} problemas de acentua\u00e7\u00e3o "
                f"em {len(unique_words)} palavra(s) distinta(s): "
                f"{', '.join(sorted(unique_words)[:10])}."
            )
            # Penalidade proporcional ao n\u00famero de erros distintos
            penalty = min(40, len(unique_words) * 5)
            score -= penalty

        # Verificar uso de "vc" em vez de "voc\u00ea"
        if re.search(r"\bvc\b", content, re.IGNORECASE):
            issues.append("Uso de abrevia\u00e7\u00e3o informal 'vc' \u2014 usar 'voc\u00ea'.")
            score -= 5

        # Verificar frases muito longas (mais de 50 palavras)
        sentences = re.split(r"[.!?]+", content)
        long_sentences = [s for s in sentences if len(s.split()) > 50]
        if long_sentences:
            issues.append(
                f"{len(long_sentences)} frase(s) com mais de 50 palavras \u2014 "
                "considere dividir para melhor legibilidade."
            )
            score -= 5 * min(len(long_sentences), 4)

        score = max(0.0, score)
        return LayerResult(
            layer_name="language",
            passed=score >= MINIMUM_PASSING_SCORE,
            score=score,
            issues=issues,
        )

    # ----- Camada 4: Pedagogia ------------------------------------------------

    def validate_pedagogy(self, content: str) -> LayerResult:
        """
        Camada 4 \u2014 Valida aspectos pedag\u00f3gicos do conte\u00fado.

        Verifica presen\u00e7a de objetivos de aprendizagem, exemplos pr\u00e1ticos
        e exerc\u00edcios.

        Args:
            content: Texto do m\u00f3dulo ou curso a ser validado.

        Returns:
            ``LayerResult`` com pontua\u00e7\u00e3o e problemas encontrados.
        """
        issues: list[str] = []
        score = 100.0

        # Verificar objetivos de aprendizagem
        has_objectives = bool(
            re.search(
                r"(objetivo|ao final|voc\u00ea ser\u00e1 capaz|aprender\u00e1|compet\u00eancia)",
                content,
                re.IGNORECASE,
            )
        )
        if not has_objectives:
            issues.append("Aus\u00eancia de objetivos de aprendizagem expl\u00edcitos.")
            score -= 20

        # Verificar exemplos
        has_examples = bool(
            re.search(r"(exemplo|por exemplo|ilustra|demonstra|caso)", content, re.IGNORECASE)
        )
        if not has_examples:
            issues.append("Nenhum exemplo pr\u00e1tico encontrado no conte\u00fado.")
            score -= 20

        # Verificar exerc\u00edcios ou atividades
        has_exercises = bool(
            re.search(
                r"(exerc\u00edcio|atividade|pratique|desafio|tarefa|quiz)",
                content,
                re.IGNORECASE,
            )
        )
        if not has_exercises:
            issues.append("Aus\u00eancia de exerc\u00edcios ou atividades pr\u00e1ticas.")
            score -= 15

        # Verificar resumo ou recapitula\u00e7\u00e3o
        has_summary = bool(
            re.search(
                r"(resumo|recapitulando|em s\u00edntese|conclus\u00e3o)",
                content,
                re.IGNORECASE,
            )
        )
        if not has_summary:
            issues.append("Aus\u00eancia de resumo ou recapitula\u00e7\u00e3o ao final.")
            score -= 10

        score = max(0.0, score)
        return LayerResult(
            layer_name="pedagogy",
            passed=score >= MINIMUM_PASSING_SCORE,
            score=score,
            issues=issues,
        )

    # ----- Camada 5: Consist\u00eancia ---------------------------------------------

    def validate_consistency(self, content: str) -> LayerResult:
        """
        Camada 5 \u2014 Valida a consist\u00eancia terminol\u00f3gica do conte\u00fado.

        Verifica se termos-chave s\u00e3o usados de forma uniforme e se
        n\u00e3o h\u00e1 varia\u00e7\u00f5es conflitantes de terminologia.

        Args:
            content: Texto do m\u00f3dulo ou curso a ser validado.

        Returns:
            ``LayerResult`` com pontua\u00e7\u00e3o e problemas encontrados.
        """
        issues: list[str] = []
        score = 100.0

        # Pares de termos que devem ser consistentes
        term_pairs = [
            (r"\bGEO\b", r"\bgenerative engine optimization\b"),
            (r"\bLLM\b", r"\bmodelo de linguagem\b"),
            (r"\bIA\b", r"\bintelig\u00eancia artificial\b"),
            (r"\bSEO\b", r"\botimiza\u00e7\u00e3o para mecanismos de busca\b"),
        ]

        content_lower = content.lower()
        for abbr_pattern, full_pattern in term_pairs:
            has_abbr = bool(re.search(abbr_pattern, content, re.IGNORECASE))
            has_full = bool(re.search(full_pattern, content_lower))
            # Se usa a sigla mas nunca define por extenso, sinalizar
            if has_abbr and not has_full:
                abbr_match = re.search(abbr_pattern, content)
                abbr_text = abbr_match.group() if abbr_match else "termo"
                issues.append(
                    f"Sigla '{abbr_text}' utilizada sem defini\u00e7\u00e3o por extenso "
                    "na primeira ocorr\u00eancia."
                )
                score -= 5

        # Verificar varia\u00e7\u00f5es de grafia para termos comuns
        spelling_groups = [
            [r"\bon-?line\b", r"\bonline\b"],
            [r"\be-?mail\b", r"\bemail\b"],
            [r"\bweb ?site\b", r"\bwebsite\b"],
        ]
        for variants in spelling_groups:
            found_variants: list[str] = []
            for variant in variants:
                if re.search(variant, content, re.IGNORECASE):
                    found_variants.append(variant)
            if len(found_variants) > 1:
                issues.append(
                    "Varia\u00e7\u00f5es de grafia encontradas \u2014 padronizar para "
                    "uma \u00fanica forma."
                )
                score -= 5

        score = max(0.0, score)
        return LayerResult(
            layer_name="consistency",
            passed=score >= MINIMUM_PASSING_SCORE,
            score=score,
            issues=issues,
        )

    # ----- Execu\u00e7\u00e3o completa --------------------------------------------------

    def run_all(
        self,
        content: str,
        layers: Optional[list[str]] = None,
    ) -> QualityReport:
        """
        Executa todas as camadas de valida\u00e7\u00e3o (ou um subconjunto).

        Args:
            content: Texto a ser validado.
            layers: Lista opcional de camadas a executar. Se ``None``,
                    executa todas as 5 camadas.

        Returns:
            ``QualityReport`` com resultado consolidado.
        """
        layer_methods = {
            "structure": self.validate_structure,
            "accuracy": self.validate_accuracy,
            "language": self.validate_language,
            "pedagogy": self.validate_pedagogy,
            "consistency": self.validate_consistency,
        }

        selected = layers if layers else self.LAYERS
        layer_results: dict[str, LayerResult] = {}
        all_issues: list[str] = []

        for layer_name in selected:
            if layer_name not in layer_methods:
                continue
            result = layer_methods[layer_name](content)
            layer_results[layer_name] = result
            all_issues.extend(result.issues)

        # Calcular pontua\u00e7\u00e3o m\u00e9dia ponderada
        if layer_results:
            total_score = sum(r.score for r in layer_results.values())
            avg_score = total_score / len(layer_results)
        else:
            avg_score = 0.0

        return QualityReport(
            passed=avg_score >= MINIMUM_PASSING_SCORE,
            score=round(avg_score, 2),
            issues=all_issues,
            layer_results=layer_results,
        )
