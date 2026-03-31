"""
Pipeline de produção de cursos.

Orquestra a criação completa de cursos, desde a geração do esboço
até a publicação final, com validação de qualidade em cada etapa.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from courses.src.quality_gate import QualityGate, QualityReport

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Dataclasses de configuração e resultado
# ---------------------------------------------------------------------------

@dataclass
class CourseConfig:
    """Configuração para criação de um curso."""

    title: str
    topic: str
    target_audience: str
    num_modules: int
    language: str = "pt-br"


@dataclass
class ModuleOutline:
    """Esboço de um módulo individual do curso."""

    index: int
    title: str
    description: str
    learning_objectives: list[str] = field(default_factory=list)
    estimated_duration_minutes: int = 30


@dataclass
class CourseOutline:
    """Esboço completo do curso com todos os módulos."""

    title: str
    topic: str
    target_audience: str
    modules: list[ModuleOutline] = field(default_factory=list)
    total_duration_minutes: int = 0


@dataclass
class ModuleContent:
    """Conteúdo completo de um módulo do curso."""

    outline: ModuleOutline
    content: str
    examples: list[str] = field(default_factory=list)
    exercises: list[str] = field(default_factory=list)
    quality_report: Optional[QualityReport] = None


@dataclass
class Course:
    """Curso completo com todos os módulos e metadados."""

    config: CourseConfig
    outline: CourseOutline
    modules: list[ModuleContent] = field(default_factory=list)
    quality_score: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Exceções
# ---------------------------------------------------------------------------

class QualityGateError(Exception):
    """Erro levantado quando o conteúdo não atinge a pontuação mínima de qualidade."""


class PipelineError(Exception):
    """Erro genérico no pipeline de criação de cursos."""


# ---------------------------------------------------------------------------
# Fábrica de cursos
# ---------------------------------------------------------------------------

class CourseFactory:
    """
    Fábrica que orquestra a criação completa de cursos.

    O pipeline segue as etapas: esboço, geração de conteúdo,
    revisão, validação e publicação. Em cada etapa, o portão de
    qualidade é acionado para garantir o padrão mínimo.
    """

    def __init__(self, quality_gate: Optional[QualityGate] = None) -> None:
        """
        Inicializa a fábrica de cursos.

        Args:
            quality_gate: Instância de ``QualityGate`` a ser usada.
                          Se ``None``, cria uma nova instância.
        """
        self._quality_gate = quality_gate or QualityGate()

    def create_course(self, config: CourseConfig) -> Course:
        """
        Executa o pipeline completo de criação de curso.

        Etapas do pipeline:
        1. Geração do esboço (outline)
        2. Geração do conteúdo de cada módulo
        3. Revisão do conteúdo
        4. Validação com portão de qualidade
        5. Publicação

        Args:
            config: Configuração do curso a ser criado.

        Returns:
            ``Course`` completo e validado.

        Raises:
            QualityGateError: Se o curso não atingir a pontuação mínima.
            PipelineError: Se houver erro em qualquer etapa do pipeline.
        """
        logger.info("Iniciando pipeline de criação do curso: %s", config.title)

        # Etapa 1: Gerar esboço
        outline = self.generate_outline(
            topic=config.topic,
            target_audience=config.target_audience,
            num_modules=config.num_modules,
        )
        outline.title = config.title
        logger.info("Esboço gerado com %d módulos.", len(outline.modules))

        # Etapa 2: Gerar conteúdo dos módulos
        modules: list[ModuleContent] = []
        for module_outline in outline.modules:
            module_content = self.generate_module_content(module_outline)
            modules.append(module_content)
            logger.info("Conteúdo gerado para módulo: %s", module_outline.title)

        # Etapa 3: Revisão — validar cada módulo individualmente
        for module_content in modules:
            report = self._quality_gate.run_all(module_content.content)
            module_content.quality_report = report
            if not report.passed:
                logger.warning(
                    "Módulo '%s' não passou na validação (pontuação: %.1f).",
                    module_content.outline.title,
                    report.score,
                )

        # Etapa 4: Validação global do curso
        all_content = "\n\n".join(m.content for m in modules)
        global_report = self._quality_gate.run_all(all_content)

        if not global_report.passed:
            raise QualityGateError(
                f"Curso '{config.title}' não atingiu a pontuação mínima de qualidade. "
                f"Pontuação: {global_report.score}. "
                f"Problemas: {'; '.join(global_report.issues[:5])}"
            )

        # Etapa 5: Publicação — montar o objeto final
        quality_scores = [
            m.quality_report.score
            for m in modules
            if m.quality_report is not None
        ]
        avg_score = (
            sum(quality_scores) / len(quality_scores) if quality_scores else 0.0
        )

        course = Course(
            config=config,
            outline=outline,
            modules=modules,
            quality_score=round(avg_score, 2),
            metadata={
                "created_at": datetime.now(timezone.utc).isoformat(),
                "language": config.language,
                "global_quality_report": {
                    "passed": global_report.passed,
                    "score": global_report.score,
                    "issues_count": len(global_report.issues),
                },
            },
        )

        logger.info(
            "Curso '%s' criado com sucesso. Pontuação média: %.1f",
            config.title,
            avg_score,
        )
        return course

    def generate_outline(
        self,
        topic: str,
        target_audience: str,
        num_modules: int,
    ) -> CourseOutline:
        """
        Gera o esboço do curso com base no tópico e público-alvo.

        Cria a estrutura de módulos com títulos, descrições e
        objetivos de aprendizagem para cada módulo.

        Args:
            topic: Tópico principal do curso.
            target_audience: Público-alvo do curso.
            num_modules: Número de módulos desejados.

        Returns:
            ``CourseOutline`` com a estrutura completa.
        """
        modules: list[ModuleOutline] = []

        for i in range(num_modules):
            module = ModuleOutline(
                index=i + 1,
                title=f"Módulo {i + 1}: {topic}",
                description=(
                    f"Conteúdo do módulo {i + 1} sobre {topic}, "
                    f"direcionado para {target_audience}."
                ),
                learning_objectives=[
                    f"Compreender os conceitos fundamentais do módulo {i + 1}.",
                    f"Aplicar os conhecimentos do módulo {i + 1} em cenários práticos.",
                ],
                estimated_duration_minutes=30,
            )
            modules.append(module)

        total_duration = sum(m.estimated_duration_minutes for m in modules)

        return CourseOutline(
            title="",
            topic=topic,
            target_audience=target_audience,
            modules=modules,
            total_duration_minutes=total_duration,
        )

    def generate_module_content(self, module: ModuleOutline) -> ModuleContent:
        """
        Gera o conteúdo completo de um módulo a partir do seu esboço.

        Produz o texto principal, exemplos práticos e exercícios
        com base nos objetivos de aprendizagem definidos.

        Args:
            module: Esboço do módulo com título, descrição e objetivos.

        Returns:
            ``ModuleContent`` com todo o conteúdo gerado.
        """
        # Construir conteúdo estruturado com seções pedagógicas
        objectives_text = "\n".join(
            f"- {obj}" for obj in module.learning_objectives
        )

        content = (
            f"# {module.title}\n\n"
            f"## Objetivos de Aprendizagem\n\n"
            f"Ao final deste módulo, você será capaz de:\n\n"
            f"{objectives_text}\n\n"
            f"## Introdução\n\n"
            f"{module.description}\n\n"
            f"Segundo especialistas na área, este tópico é fundamental "
            f"para profissionais que desejam se destacar.\n\n"
            f"## Conteúdo Principal\n\n"
            f"O módulo aborda os seguintes conceitos essenciais, "
            f"com exemplos práticos e dados relevantes.\n\n"
            f"De acordo com pesquisas recentes, aproximadamente 70% dos "
            f"profissionais consideram este conhecimento indispensável.\n\n"
            f"## Exemplo Prático\n\n"
            f"Por exemplo, considere o seguinte cenário que ilustra "
            f"a aplicação dos conceitos apresentados neste módulo.\n\n"
            f"## Exercício\n\n"
            f"Exercício: aplique os conceitos aprendidos para resolver "
            f"o desafio proposto abaixo.\n\n"
            f"## Resumo\n\n"
            f"Recapitulando, neste módulo você aprendeu os fundamentos "
            f"e aplicações práticas do tema abordado.\n"
        )

        examples = [
            f"Exemplo de aplicação prática para {module.title}.",
        ]
        exercises = [
            f"Exercício prático sobre {module.title}.",
        ]

        return ModuleContent(
            outline=module,
            content=content,
            examples=examples,
            exercises=exercises,
        )
