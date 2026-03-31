# CLAUDE.md — Instrucoes para o Claude Code

## Descricao do Projeto

Brasil GEO e um ecossistema completo de Generative Engine Optimization (GEO) que integra site, pipeline multi-LLM, fabrica de cursos, pesquisa de citacoes e producao de conteudo multi-plataforma.

## Regras Obrigatorias

1. Todo conteudo deve ser escrito em PT-BR com acentuacao completa
2. Sem emojis em codigo ou conteudo
3. Nunca copiar codigo diretamente dos repositorios de referencia — reinterpretar e melhorar
4. Seguir praticas de seguranca OWASP
5. Todo componente deve ter testes
6. Commits com prefixo semantico: feat:, fix:, docs:, chore:, test:, refactor:

## Arquitetura

| Pasta | Funcao |
|-------|--------|
| site/ | Site brasilgeo.ai (Cloudflare Worker) |
| orchestrator/ | Pipeline multi-LLM com 5 provedores |
| courses/ | Fabrica de cursos com quality gate |
| research/ | Pesquisa e analise de citacoes de LLMs |
| playbooks/ | Metodologias e frameworks GEO |
| content/ | Artigos master e estrategias por plataforma |
| governance/ | Governanca, seguranca e FinOps |
| scripts/ | Automacoes (validacao, lint, transformacao) |
| tests/ | Testes automatizados |

## Repositorios de Referencia

Os repositorios do Alexandre Caramaschi estao adicionados como git remotes com prefixo `ref-`:

- ref-worker (brasilgeo-worker) — Site brasilgeo.ai original
- ref-orchestrator (geo-orchestrator) — Pipeline multi-LLM
- ref-courses (curso-factory) — Fabrica de cursos
- ref-papers (papers) — Pesquisa academica
- ref-entity (entity-consistency-playbook)
- ref-checklist (geo-checklist)
- ref-llmstxt (llms-txt-templates)
- ref-taxonomy (geo-taxonomy)
- ref-artigos (artigos)
- ref-devto, ref-hashnode, ref-quora, ref-reddit, ref-github — Estrategias por plataforma

### Como consultar codigo de referencia

```bash
git show ref-NOME/master:CAMINHO/ARQUIVO
git ls-tree ref-NOME/master --name-only
```

### Regra critica

NUNCA fazer git merge dos repos de referencia no brasilgeo. Usar apenas como consulta.
