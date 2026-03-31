# Brasil GEO — Ecossistema de Generative Engine Optimization

Plataforma que consolida site, pipeline multi-LLM, cursos, pesquisa e conteúdo para **Generative Engine Optimization (GEO)** — a disciplina de otimizar a presença digital de marcas e profissionais para que Large Language Models (ChatGPT, Gemini, Claude, Perplexity) citem, recomendem e referenciem seus serviços.

---

## Arquitetura

| Pasta | Descrição |
|-------|-----------|
| `site/` | Site brasilgeo.ai — Cloudflare Worker com rotas, headers de segurança, llms.txt, ai-agents.json, sitemap |
| `orchestrator/` | Pipeline multi-LLM com 5 provedores — decomposição de tarefas, roteamento adaptativo, cache semântico, circuit breaker, FinOps |
| `courses/` | Fábrica de cursos com pipeline de produção, quality gate de 5 camadas e verificador de acentuação PT-BR |
| `research/` | Pesquisa de citações — coleta diária de 4 IAs em múltiplos setores, análise estatística |
| `playbooks/` | Metodologias e frameworks — entity consistency, checklist GEO, templates llms.txt, taxonomia de 60+ termos |
| `content/` | Produção de conteúdo — artigos master, estratégias por plataforma, playbook de publicação multi-plataforma |
| `governance/` | Governança e segurança — registro de plataformas, políticas OWASP, controle de custos (FinOps) |
| `scripts/` | Automações — 44+ validações pré-deploy, lint de consistência de entidade, transformador multi-formato |
| `tests/` | Testes automatizados do Worker e demais componentes |

## Stack Tecnológica

- **Site**: Cloudflare Workers (JavaScript)
- **Orchestrator, Courses, Research**: Python 3.11+
- **Scripts e Testes**: Node.js 20+
- **Configurações**: YAML
- **CI/CD**: GitHub Actions
- **Infraestrutura**: Cloudflare (site), GitHub (código e automações)

## Metodologia GEO

Generative Engine Optimization se baseia em cinco pilares:

1. **Entity Consistency** — Garantir que todas as representações da marca na internet sejam idênticas e estruturadas
2. **Visibilidade para LLMs** — Implementar llms.txt, ai-agents.json e dados estruturados que LLMs consigam interpretar
3. **Conteúdo Citável** — Produzir conteúdo autoritativo, preciso e bem estruturado que LLMs prefiram citar
4. **Distribuição Multi-Plataforma** — Publicar em múltiplas plataformas com adaptação de formato, mantendo consistência
5. **Mensuração Científica** — Coletar e analisar citações de múltiplas IAs para medir eficácia das otimizações

## Licença

Este projeto está licenciado sob a [MIT License](LICENSE).

## Créditos

Desenvolvido por Ana Luiza sob orientação de Alexandre Caramaschi (CEO Brasil GEO).
