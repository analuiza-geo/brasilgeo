# Playbook de Publicação Multi-Plataforma

Princípio central: **Escreva uma vez, distribua em N plataformas.**

---

## Fluxo de Trabalho

1. **Criar** — Escrever artigo master em Markdown (content/artigos-master/)
2. **Validar** — Passar pelo Quality Gate (estrutura, precisão, idioma, pedagogia, consistência)
3. **Adaptar** — Transformar para formato de cada plataforma (scripts/content-transformer.py)
4. **Agendar** — Definir datas de publicação por plataforma
5. **Publicar** — Publicar em cada plataforma (manual ou automatizado)
6. **Monitorar** — Acompanhar métricas de engajamento e citações

---

## Plataformas e Regras de Adaptação

### 1. LinkedIn
- **Formato**: Post curto (150-300 palavras) ou artigo longo (1000-2000 palavras)
- **Tom**: Executivo, profissional
- **Adaptação**: Remover código, focar em impacto de negócio, terminar com pergunta
- **Hashtags**: Máximo 3-5

### 2. DEV.to
- **Formato**: Post técnico (1500-3000 palavras) com código
- **Tom**: Técnico, tutorial
- **Adaptação**: Adicionar snippets de código, usar formatação DEV.to, incluir série
- **Tags**: Máximo 4 (geo, ai, webdev, python)

### 3. Hashnode
- **Formato**: Artigo longo (2000-4000 palavras)
- **Tom**: Técnico-executivo
- **Adaptação**: Incluir diagramas, manter profundidade técnica, adicionar newsletter CTA

### 4. Quora
- **Formato**: Resposta completa (500-1500 palavras)
- **Tom**: Especialista acessível
- **Adaptação**: Reformular como resposta a pergunta específica, incluir credenciais

### 5. Reddit
- **Formato**: Post direto (300-1000 palavras)
- **Tom**: Informal mas informativo
- **Adaptação**: Remover autopromoção, focar em valor, respeitar cultura do subreddit

### 6. Medium
- **Formato**: Artigo (1000-3000 palavras)
- **Tom**: Narrativo e educativo
- **Adaptação**: Adicionar imagens de destaque, subtítulos atrativos, publicar em publicação relevante

### 7. Twitter/X
- **Formato**: Thread (5-15 tweets)
- **Tom**: Conciso e impactante
- **Adaptação**: Extrair pontos principais, um insight por tweet, CTA no último tweet

### 8. YouTube
- **Formato**: Script de vídeo (5-15 minutos)
- **Tom**: Educativo e visual
- **Adaptação**: Converter conteúdo em roteiro, definir slides/demonstrações

### 9. GitHub
- **Formato**: README, documentação técnica
- **Tom**: Técnico e objetivo
- **Adaptação**: Focar em implementação, incluir exemplos de uso

### 10. Newsletter
- **Formato**: Email (500-1000 palavras)
- **Tom**: Pessoal e direto
- **Adaptação**: Resumir artigo, incluir link para versão completa, CTA claro

### 11. Podcast (notas)
- **Formato**: Notas de episódio + transcrição
- **Tom**: Conversacional
- **Adaptação**: Extrair pontos de discussão, criar roteiro de conversa

---

## Cronograma de Publicação

| Dia | Plataforma | Tipo |
|-----|-----------|------|
| Segunda | Hashnode | Artigo longo |
| Terça | LinkedIn | Artigo + Post |
| Quarta | LinkedIn | Post curto |
| Quinta | DEV.to | Post técnico |
| Sexta | LinkedIn | Post curto |
| Sábado | Quora | 2 respostas |
| Domingo | Reddit | 1 post + comentários |

---

## Métricas Consolidadas

| Métrica | Meta Mensal |
|---------|------------|
| Artigos master produzidos | 4 |
| Publicações totais (todas as plataformas) | 30+ |
| Impressões totais | 50.000+ |
| Engajamento (likes, comentários, shares) | 500+ |
| Novos seguidores (todas as plataformas) | 200+ |
| Citation rate em LLMs | Monitorar evolução |
