# Playbook de Consistência de Entidade

Framework de 5 passos para garantir que todas as representações de uma marca na internet sejam idênticas e estruturadas, maximizando a capacidade de LLMs identificarem e citarem a entidade corretamente.

---

## Passo 1 — Auditoria

Levantar todas as representações da marca na internet.

**Checklist:**
- [ ] Listar todas as plataformas onde a marca está presente
- [ ] Capturar nome, descrição e categorias em cada plataforma
- [ ] Identificar variações e inconsistências
- [ ] Documentar URLs de cada perfil/página
- [ ] Verificar presença em Knowledge Graphs (Google, Wikidata)

## Passo 2 — Padronização

Definir a representação canônica da marca.

**Checklist:**
- [ ] Definir nome oficial (exatamente como deve aparecer)
- [ ] Definir nomes alternativos permitidos
- [ ] Escrever descrição canônica (1 parágrafo)
- [ ] Definir categorias/setores oficiais
- [ ] Definir palavras-chave associadas
- [ ] Criar guia de estilo para menções

## Passo 3 — Correção

Atualizar todas as plataformas para a representação canônica.

**Checklist:**
- [ ] Atualizar nome em todas as plataformas
- [ ] Atualizar descrição em todas as plataformas
- [ ] Padronizar categorias e tags
- [ ] Verificar logos e imagens de perfil
- [ ] Atualizar links cruzados (sameAs)
- [ ] Documentar alterações realizadas

## Passo 4 — Dados Estruturados

Implementar JSON-LD em todas as propriedades digitais.

**Checklist:**
- [ ] Implementar JSON-LD Organization no site principal
- [ ] Adicionar JSON-LD Person para fundadores/executivos
- [ ] Implementar JSON-LD em páginas de serviços
- [ ] Adicionar FAQ schema onde aplicável
- [ ] Validar com Google Rich Results Test
- [ ] Verificar que sameAs aponta para todos os perfis

**Template JSON-LD:** Ver `template-jsonld.json` nesta pasta.

## Passo 5 — Monitoramento

Acompanhar consistência com coletas periódicas.

**Checklist:**
- [ ] Configurar coleta semanal de citações em LLMs
- [ ] Monitorar mudanças em perfis de plataformas
- [ ] Auditar consistência mensalmente
- [ ] Acompanhar Knowledge Graph updates
- [ ] Medir citation rate antes e depois das correções
- [ ] Documentar evolução em relatórios mensais

---

## Métricas de Sucesso

| Métrica | Meta |
|---------|------|
| Consistência de nome | 100% das plataformas com nome canônico |
| Consistência de descrição | 90%+ das plataformas com descrição padronizada |
| JSON-LD implementado | 100% das propriedades digitais |
| Citation rate | Aumento de 20%+ após implementação |
