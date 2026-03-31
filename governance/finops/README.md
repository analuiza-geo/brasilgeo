# FinOps — Controle de Custos

## Orçamento Mensal

| Serviço | Limite Mensal (USD) | Alerta 80% | Crítico 95% |
|---------|--------------------:|------------|-------------|
| APIs de LLM (total) | 200.00 | 160.00 | 190.00 |
| Cloudflare Workers | 0.00 (free tier) | — | — |
| GitHub Actions | 0.00 (free tier) | — | — |
| **Total** | **200.00** | **160.00** | **190.00** |

## Orçamento Diário de APIs

| Provedor | Limite Diário (USD) | Custo por 1k Tokens |
|----------|--------------------:|--------------------:|
| OpenAI | 3.00 | 0.030 |
| Anthropic | 3.00 | 0.025 |
| Google | 1.50 | 0.001 |
| Mistral | 1.50 | 0.002 |
| Cohere | 1.00 | 0.001 |
| **Total** | **10.00** | — |

## Estratégias de Otimização

1. **Cache semântico**: Evitar chamadas duplicadas a LLMs (economia estimada: 30-40%)
2. **Roteamento inteligente**: Usar provedores mais baratos para tarefas simples
3. **Circuit breaker**: Evitar gastos com provedores instáveis
4. **Batch processing**: Agrupar chamadas quando possível
5. **Free tiers**: Maximizar uso de tiers gratuitos (Cloudflare, GitHub Actions)

## Relatórios

| Frequência | Conteúdo | Responsável |
|-----------|----------|-------------|
| Diário | Gastos do dia por provedor | Automático (FinOps controller) |
| Semanal | Resumo semanal + tendências | Ana Luiza |
| Mensal | Relatório completo + projeções | Ana Luiza + Alexandre |

## Alertas

- **80% do orçamento**: Alerta por log no GitHub Actions
- **95% do orçamento**: Alerta crítico + pausa de chamadas não essenciais
- **100% do orçamento**: Bloqueio automático de novas chamadas
