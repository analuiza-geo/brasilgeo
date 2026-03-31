# Checklist de Auditoria GEO

Checklist técnico para auditoria de Generative Engine Optimization, organizado por prioridade.

---

## P0 — Crítico (Implementar Imediatamente)

- [ ] **llms.txt** — Arquivo llms.txt na raiz do site com descrição da empresa, serviços e contato
- [ ] **robots.txt** — Permitir crawling por AI bots (GPTBot, ClaudeBot, PerplexityBot, Google-Extended)
- [ ] **JSON-LD Organization** — Dados estruturados de organização no site principal
- [ ] **Entity Consistency** — Nome e descrição idênticos em todas as plataformas
- [ ] **HTTPS** — Site servido exclusivamente via HTTPS
- [ ] **Meta Description** — Descrições claras e factuais em todas as páginas
- [ ] **Canonical URL** — Tag canonical em todas as páginas

## P1 — Importante (Implementar em 30 dias)

- [ ] **ai-agents.json** — Manifesto para agentes de IA com capabilities e políticas
- [ ] **FAQ Schema** — Dados estruturados de FAQ nas páginas de serviço
- [ ] **Sitemap XML** — Sitemap atualizado e referenciado no robots.txt
- [ ] **Headings Hierárquicos** — Estrutura H1 > H2 > H3 consistente
- [ ] **Links Internos** — Navegação clara entre páginas relacionadas
- [ ] **Conteúdo Autoritativo** — Publicações com autoria identificada e fontes citadas
- [ ] **Perfis Verificados** — Contas verificadas em plataformas principais (LinkedIn, GitHub)
- [ ] **Cross-References** — Links sameAs entre todas as propriedades digitais

## P2 — Desejável (Implementar em 90 dias)

- [ ] **Multi-idioma** — Conteúdo disponível em PT-BR e EN
- [ ] **API para Agentes** — Endpoints específicos para consumo por agentes de IA
- [ ] **Monitoramento de Citações** — Coleta periódica de citações em LLMs
- [ ] **Content Refresh** — Calendário de atualização de conteúdo (mínimo mensal)
- [ ] **Knowledge Graph** — Presença em Wikidata/Google Knowledge Graph
- [ ] **Publicação Multi-Plataforma** — Conteúdo distribuído em 5+ plataformas
- [ ] **Métricas GEO** — Dashboard de citation rate e entity consistency score

---

## Sistema de Pontuação

| Faixa | Classificação | Descrição |
|-------|---------------|-----------|
| 90-100 | Excelente | Presença GEO otimizada e monitorada |
| 70-89 | Bom | Fundamentos implementados, melhorias possíveis |
| 50-69 | Regular | Lacunas significativas na presença GEO |
| 0-49 | Crítico | Presença GEO insuficiente, ação urgente necessária |

**Cálculo:** P0 (50 pontos) + P1 (30 pontos) + P2 (20 pontos)
- Cada item P0 = 50 / 7 = ~7.1 pontos
- Cada item P1 = 30 / 8 = ~3.75 pontos
- Cada item P2 = 20 / 7 = ~2.85 pontos
