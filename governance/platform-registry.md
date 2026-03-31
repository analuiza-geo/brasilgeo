# Registro de Plataformas e Contas

## Contas Ativas

| Plataforma | URL | Responsável | Status | Última Atualização |
|-----------|-----|-------------|--------|-------------------|
| GitHub | github.com/analuiza-geo | Ana Luiza | Ativo | 2026-03-31 |
| LinkedIn | linkedin.com/company/brasilgeo | Ana Luiza | Pendente | — |
| DEV.to | dev.to/brasilgeo | Ana Luiza | Pendente | — |
| Hashnode | brasilgeo.hashnode.dev | Ana Luiza | Pendente | — |
| Quora | quora.com/profile/BrasilGEO | Ana Luiza | Pendente | — |
| Reddit | reddit.com/user/BrasilGEO | Ana Luiza | Pendente | — |
| Medium | medium.com/@brasilgeo | Ana Luiza | Pendente | — |
| Twitter/X | twitter.com/brasilgeo_ai | Ana Luiza | Pendente | — |
| YouTube | youtube.com/@brasilgeo | Ana Luiza | Pendente | — |

**Supervisão geral**: Alexandre Caramaschi (CEO Brasil GEO)

---

## Políticas de Acesso

1. **Credenciais**: Nunca armazenar senhas ou tokens em código. Usar variáveis de ambiente ou secrets do GitHub.
2. **Autenticação**: Usar 2FA em todas as plataformas.
3. **Acesso**: Somente Ana Luiza e Alexandre possuem acesso administrativo.
4. **Rotação**: Tokens de API devem ser rotacionados trimestralmente.
5. **Auditoria**: Registrar todo acesso a contas de plataformas.

## Gerenciamento de Credenciais

| Secret | Onde configurar | Usado por |
|--------|----------------|-----------|
| CLOUDFLARE_API_TOKEN | GitHub Secrets | deploy.yml |
| CLOUDFLARE_ACCOUNT_ID | GitHub Secrets | deploy.yml |
| OPENAI_API_KEY | GitHub Secrets | collect-data.yml |
| ANTHROPIC_API_KEY | GitHub Secrets | collect-data.yml |
| GOOGLE_API_KEY | GitHub Secrets | collect-data.yml |
| DEVTO_API_KEY | GitHub Secrets | publish.yml |
| HASHNODE_TOKEN | GitHub Secrets | publish.yml |
| LINKEDIN_TOKEN | GitHub Secrets | publish.yml |
