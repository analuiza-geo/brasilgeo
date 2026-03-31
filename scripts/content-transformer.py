"""
Transformador de conteudo multi-formato.
Converte artigos master (Markdown) para diferentes plataformas.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class TransformConfig:
    """Configuracao de transformacao por plataforma."""
    max_length: int
    preserve_code: bool
    preserve_headings: bool
    add_cta: bool
    cta_text: str


PLATFORM_CONFIGS: dict[str, TransformConfig] = {
    "markdown": TransformConfig(
        max_length=0, preserve_code=True, preserve_headings=True,
        add_cta=False, cta_text="",
    ),
    "html": TransformConfig(
        max_length=0, preserve_code=True, preserve_headings=True,
        add_cta=False, cta_text="",
    ),
    "plaintext": TransformConfig(
        max_length=0, preserve_code=False, preserve_headings=False,
        add_cta=False, cta_text="",
    ),
    "linkedin": TransformConfig(
        max_length=3000, preserve_code=False, preserve_headings=False,
        add_cta=True, cta_text="Saiba mais em brasilgeo.ai",
    ),
    "devto": TransformConfig(
        max_length=0, preserve_code=True, preserve_headings=True,
        add_cta=True, cta_text="Publicado originalmente em brasilgeo.ai",
    ),
    "hashnode": TransformConfig(
        max_length=0, preserve_code=True, preserve_headings=True,
        add_cta=True, cta_text="Leia mais conteudo sobre GEO em brasilgeo.ai",
    ),
}


class ContentTransformer:
    """Transforma conteudo Markdown para diferentes formatos de plataforma."""

    def transform(self, source: str, target_format: str) -> str:
        """Transforma o conteudo para o formato especificado."""
        if target_format not in PLATFORM_CONFIGS:
            raise ValueError(
                f"Formato '{target_format}' nao suportado. "
                f"Formatos disponiveis: {list(PLATFORM_CONFIGS.keys())}"
            )

        config = PLATFORM_CONFIGS[target_format]

        if target_format == "markdown":
            return source

        if target_format == "html":
            return self._to_html(source)

        if target_format == "plaintext":
            return self._to_plaintext(source)

        result = source

        if not config.preserve_code:
            result = self._remove_code_blocks(result)

        if not config.preserve_headings:
            result = self._simplify_headings(result)

        if config.max_length > 0 and len(result) > config.max_length:
            result = self._truncate(result, config.max_length)

        if config.add_cta:
            result = f"{result.rstrip()}\n\n---\n{config.cta_text}\n"

        return result

    def _to_html(self, markdown: str) -> str:
        """Conversao basica de Markdown para HTML."""
        html = markdown

        # Headings
        for level in range(6, 0, -1):
            pattern = re.compile(rf"^{'#' * level}\s+(.+)$", re.MULTILINE)
            html = pattern.sub(rf"<h{level}>\1</h{level}>", html)

        # Bold
        html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html)

        # Italic
        html = re.sub(r"\*(.+?)\*", r"<em>\1</em>", html)

        # Code blocks
        html = re.sub(r"```(\w*)\n(.*?)```", r"<pre><code>\2</code></pre>", html, flags=re.DOTALL)

        # Inline code
        html = re.sub(r"`(.+?)`", r"<code>\1</code>", html)

        # Links
        html = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', html)

        # List items
        html = re.sub(r"^- (.+)$", r"<li>\1</li>", html, flags=re.MULTILINE)

        # Paragraphs
        paragraphs = html.split("\n\n")
        processed = []
        for p in paragraphs:
            p = p.strip()
            if p and not p.startswith("<"):
                p = f"<p>{p}</p>"
            processed.append(p)

        return "\n\n".join(processed)

    def _to_plaintext(self, markdown: str) -> str:
        """Remove toda formatacao Markdown."""
        text = markdown

        # Remove code blocks
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)

        # Remove headings markers
        text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)

        # Remove bold/italic
        text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
        text = re.sub(r"\*(.+?)\*", r"\1", text)

        # Remove links, keep text
        text = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", text)

        # Remove inline code
        text = re.sub(r"`(.+?)`", r"\1", text)

        # Remove list markers
        text = re.sub(r"^- ", "", text, flags=re.MULTILINE)

        # Clean up extra whitespace
        text = re.sub(r"\n{3,}", "\n\n", text)

        return text.strip()

    def _remove_code_blocks(self, text: str) -> str:
        """Remove blocos de codigo."""
        return re.sub(r"```.*?```", "[codigo removido]", text, flags=re.DOTALL)

    def _simplify_headings(self, text: str) -> str:
        """Converte headings Markdown em texto em maiusculas."""
        def replace_heading(match):
            return match.group(1).upper()
        return re.sub(r"^#{1,6}\s+(.+)$", replace_heading, text, flags=re.MULTILINE)

    def _truncate(self, text: str, max_length: int) -> str:
        """Trunca texto no limite, quebrando em paragrafo."""
        if len(text) <= max_length:
            return text

        truncated = text[:max_length]
        last_para = truncated.rfind("\n\n")
        if last_para > max_length * 0.5:
            truncated = truncated[:last_para]

        return truncated + "\n\n[...]"


def main():
    parser = argparse.ArgumentParser(description="Transformador de conteudo multi-formato")
    parser.add_argument("input", help="Arquivo Markdown de entrada")
    parser.add_argument("--format", "-f", required=True, choices=list(PLATFORM_CONFIGS.keys()),
                        help="Formato de saida")
    parser.add_argument("--output", "-o", help="Arquivo de saida (padrao: stdout)")

    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Erro: arquivo '{args.input}' nao encontrado.", file=sys.stderr)
        sys.exit(1)

    source = input_path.read_text(encoding="utf-8")
    transformer = ContentTransformer()
    result = transformer.transform(source, args.format)

    if args.output:
        Path(args.output).write_text(result, encoding="utf-8")
        print(f"Conteudo transformado salvo em: {args.output}")
    else:
        print(result)


if __name__ == "__main__":
    main()
