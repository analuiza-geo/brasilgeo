# Políticas de Segurança — OWASP Top 10

Políticas de segurança aplicadas ao ecossistema Brasil GEO, baseadas no OWASP Top 10 (2021).

---

## A01 — Broken Access Control

**Risco**: Acesso não autorizado a funcionalidades ou dados.

**Mitigação**:
- Cloudflare Worker não expõe rotas administrativas
- API keys armazenadas exclusivamente em variáveis de ambiente
- Princípio do menor privilégio em todos os acessos

## A02 — Cryptographic Failures

**Risco**: Exposição de dados sensíveis por falha criptográfica.

**Mitigação**:
- HTTPS obrigatório (HSTS habilitado com max-age=63072000)
- Nenhum dado sensível armazenado no código-fonte
- Tokens de API nunca commitados em repositórios

## A03 — Injection

**Risco**: Injeção de código malicioso (SQL, XSS, command injection).

**Mitigação**:
- Worker não utiliza banco de dados SQL diretamente
- Toda saída HTML é escaped/sanitizada
- Content-Security-Policy configurada: `default-src 'self'`
- Nenhuma interpolação de input de usuário em HTML sem sanitização

## A04 — Insecure Design

**Risco**: Falhas de design que permitem ataques.

**Mitigação**:
- Arquitetura revisada com quality gates em cada fase
- Separação clara entre código público (site) e privado (orchestrator)
- Princípio de defense in depth

## A05 — Security Misconfiguration

**Risco**: Configurações de segurança incorretas ou padrão.

**Mitigação**:
- Headers de segurança configurados em todas as respostas:
  - X-Content-Type-Options: nosniff
  - X-Frame-Options: DENY
  - Referrer-Policy: strict-origin-when-cross-origin
  - Permissions-Policy: camera=(), microphone=(), geolocation=()
- Validação pré-deploy com 44+ verificações (scripts/validate-site.js)

## A06 — Vulnerable and Outdated Components

**Risco**: Uso de dependências com vulnerabilidades conhecidas.

**Mitigação**:
- Mínimo de dependências externas
- Dependabot habilitado no GitHub para alertas de segurança
- Revisão trimestral de dependências

## A07 — Identification and Authentication Failures

**Risco**: Falhas na autenticação e identificação.

**Mitigação**:
- 2FA obrigatório em todas as contas de plataforma
- Tokens de API com escopo mínimo necessário
- Rotação trimestral de credenciais

## A08 — Software and Data Integrity Failures

**Risco**: Falhas de integridade em código ou dados.

**Mitigação**:
- CI/CD com validação antes de deploy
- Branch protection rules no GitHub (require reviews)
- Sem dependências de CDNs externos sem SRI (Subresource Integrity)

## A09 — Security Logging and Monitoring Failures

**Risco**: Falta de logging e monitoramento de segurança.

**Mitigação**:
- Logs de deploy registrados no GitHub Actions
- Monitoramento de erros via Cloudflare Analytics
- Alertas de custos anormais via FinOps controller

## A10 — Server-Side Request Forgery (SSRF)

**Risco**: Forçar o servidor a fazer requisições a destinos não autorizados.

**Mitigação**:
- Worker não faz requisições a URLs fornecidas por usuários
- Lista de provedores LLM é fixa e configurada em YAML
- Nenhum endpoint aceita URLs como parâmetro
