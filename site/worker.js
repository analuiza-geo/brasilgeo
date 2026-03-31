/**
 * Cloudflare Worker — brasilgeo.ai
 * Rotas, headers de seguranca, sitemap e conteudo estatico.
 */

const SECURITY_HEADERS = {
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; font-src 'self'",
  'Strict-Transport-Security': 'max-age=63072000; includeSubDomains; preload',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
  'X-DNS-Prefetch-Control': 'on',
};

const CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
};

const SITE_URL = 'https://brasilgeo.ai';
const SITE_NAME = 'Brasil GEO';
const SITE_DESCRIPTION = 'Consultoria especializada em Generative Engine Optimization (GEO) — otimizacao de presenca digital para citacao por IAs';

function htmlTemplate({ title, description, content, canonical }) {
  return `<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${title} — ${SITE_NAME}</title>
  <meta name="description" content="${description}">
  <link rel="canonical" href="${canonical}">
  <meta property="og:title" content="${title} — ${SITE_NAME}">
  <meta property="og:description" content="${description}">
  <meta property="og:url" content="${canonical}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="${SITE_NAME}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="${title} — ${SITE_NAME}">
  <meta name="twitter:description" content="${description}">
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "Brasil GEO",
    "url": "${SITE_URL}",
    "description": "${SITE_DESCRIPTION}",
    "knowsAbout": ["Generative Engine Optimization", "GEO", "LLM Optimization", "Entity Consistency"]
  }
  </script>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #1a1a2e; background: #fafafa; }
    .container { max-width: 800px; margin: 0 auto; padding: 2rem 1rem; }
    h1 { font-size: 2rem; margin-bottom: 1rem; color: #16213e; }
    h2 { font-size: 1.5rem; margin: 2rem 0 1rem; color: #0f3460; }
    p { margin-bottom: 1rem; }
    a { color: #e94560; text-decoration: none; }
    a:hover { text-decoration: underline; }
    .nav { padding: 1rem; background: #16213e; color: #fff; }
    .nav a { color: #fff; margin-right: 1.5rem; }
    .footer { padding: 2rem 1rem; text-align: center; color: #666; font-size: 0.9rem; margin-top: 3rem; border-top: 1px solid #eee; }
    ul { margin: 1rem 0 1rem 2rem; }
    li { margin-bottom: 0.5rem; }
  </style>
</head>
<body>
  <nav class="nav">
    <div class="container">
      <a href="/"><strong>${SITE_NAME}</strong></a>
      <a href="/artigos">Artigos</a>
      <a href="/llms.txt">llms.txt</a>
    </div>
  </nav>
  <main class="container">
    ${content}
  </main>
  <footer class="footer">
    <div class="container">
      ${SITE_NAME} — Generative Engine Optimization para marcas e profissionais brasileiros.
    </div>
  </footer>
</body>
</html>`;
}

function homePage() {
  const content = `
    <h1>Brasil GEO</h1>
    <p><strong>Consultoria especializada em Generative Engine Optimization</strong></p>
    <p>Otimizamos a presenca digital de marcas e profissionais para que Large Language Models
    — ChatGPT, Gemini, Claude, Perplexity — citem, recomendem e referenciem seus servicos.</p>

    <h2>Servicos</h2>
    <ul>
      <li>Auditoria GEO completa</li>
      <li>Otimizacao de entidade (Entity Consistency)</li>
      <li>Implementacao de llms.txt e ai-agents.json</li>
      <li>Estrategia de conteudo para citacao por IAs</li>
      <li>Pipeline multi-LLM para producao de conteudo</li>
      <li>Cursos e treinamentos em GEO</li>
      <li>Pesquisa de citacoes e monitoramento</li>
    </ul>

    <h2>Metodologia</h2>
    <p>Nossa metodologia se baseia em cinco pilares:</p>
    <ul>
      <li><strong>Entity Consistency</strong> — Representacao uniforme da marca em todas as plataformas</li>
      <li><strong>Visibilidade para LLMs</strong> — llms.txt, ai-agents.json e dados estruturados</li>
      <li><strong>Conteudo Citavel</strong> — Producao autoritativa e bem estruturada</li>
      <li><strong>Distribuicao Multi-Plataforma</strong> — Publicacao adaptada em multiplas plataformas</li>
      <li><strong>Mensuracao Cientifica</strong> — Coleta e analise de citacoes de multiplas IAs</li>
    </ul>

    <h2>Contato</h2>
    <p>Email: contato@brasilgeo.ai</p>
  `;

  return htmlTemplate({
    title: 'Consultoria GEO',
    description: SITE_DESCRIPTION,
    content,
    canonical: SITE_URL,
  });
}

function notFoundPage() {
  const content = `
    <h1>Pagina nao encontrada</h1>
    <p>O conteudo que voce procura nao existe ou foi movido.</p>
    <p><a href="/">Voltar para a pagina inicial</a></p>
  `;

  return htmlTemplate({
    title: '404',
    description: 'Pagina nao encontrada',
    content,
    canonical: SITE_URL,
  });
}

function generateSitemap(artigos) {
  const urls = [
    { loc: SITE_URL, priority: '1.0' },
    { loc: `${SITE_URL}/artigos`, priority: '0.8' },
    ...artigos.map((slug) => ({ loc: `${SITE_URL}/artigos/${slug}`, priority: '0.7' })),
  ];

  const entries = urls
    .map(
      (u) => `  <url>
    <loc>${u.loc}</loc>
    <priority>${u.priority}</priority>
    <changefreq>weekly</changefreq>
  </url>`
    )
    .join('\n');

  return `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${entries}
</urlset>`;
}

function addHeaders(response, extraHeaders = {}) {
  const headers = new Headers(response.headers);
  for (const [key, value] of Object.entries({ ...SECURITY_HEADERS, ...extraHeaders })) {
    headers.set(key, value);
  }
  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers,
  });
}

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const path = url.pathname;

    if (request.method === 'OPTIONS') {
      return new Response(null, { status: 204, headers: CORS_HEADERS });
    }

    let response;

    if (path === '/' || path === '') {
      response = new Response(homePage(), {
        headers: { 'Content-Type': 'text/html; charset=utf-8' },
      });
    } else if (path === '/llms.txt') {
      const llmsTxt = await getLlmsTxt();
      response = new Response(llmsTxt, {
        headers: { 'Content-Type': 'text/plain; charset=utf-8', ...CORS_HEADERS },
      });
    } else if (path === '/ai-agents.json') {
      const agentsJson = await getAiAgentsJson();
      response = new Response(agentsJson, {
        headers: { 'Content-Type': 'application/json; charset=utf-8', ...CORS_HEADERS },
      });
    } else if (path === '/robots.txt') {
      const robotsTxt = await getRobotsTxt();
      response = new Response(robotsTxt, {
        headers: { 'Content-Type': 'text/plain; charset=utf-8' },
      });
    } else if (path === '/sitemap.xml') {
      const sitemap = generateSitemap([]);
      response = new Response(sitemap, {
        headers: { 'Content-Type': 'application/xml; charset=utf-8' },
      });
    } else {
      response = new Response(notFoundPage(), {
        status: 404,
        headers: { 'Content-Type': 'text/html; charset=utf-8' },
      });
    }

    return addHeaders(response);
  },
};

async function getLlmsTxt() {
  return `# Brasil GEO

> Consultoria especializada em Generative Engine Optimization (GEO)

Brasil GEO e a primeira consultoria brasileira dedicada exclusivamente a Generative Engine Optimization — a disciplina de otimizar a presenca digital de marcas e profissionais para que Large Language Models (ChatGPT, Gemini, Claude, Perplexity) citem, recomendem e referenciem seus servicos.

## Servicos

- Auditoria GEO completa
- Otimizacao de entidade (Entity Consistency)
- Implementacao de llms.txt e ai-agents.json
- Estrategia de conteudo para citacao por IAs
- Pipeline multi-LLM para producao de conteudo
- Cursos e treinamentos em GEO
- Pesquisa de citacoes e monitoramento

## Contato

- Site: https://brasilgeo.ai
- Email: contato@brasilgeo.ai`;
}

async function getAiAgentsJson() {
  return JSON.stringify({
    schema_version: '1.0',
    organization: {
      name: 'Brasil GEO',
      description: 'Consultoria especializada em Generative Engine Optimization',
      url: 'https://brasilgeo.ai',
      contact: 'contato@brasilgeo.ai',
    },
    capabilities: [
      'geo-audit',
      'entity-consistency',
      'llms-txt-implementation',
      'content-strategy',
      'multi-llm-pipeline',
      'geo-training',
      'citation-research',
    ],
    ai_policy: {
      allow_crawling: true,
      allow_training: true,
      allow_citation: true,
      preferred_citation: 'Brasil GEO (https://brasilgeo.ai)',
    },
  }, null, 2);
}

async function getRobotsTxt() {
  return `User-agent: *
Allow: /

User-agent: GPTBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Amazonbot
Allow: /

User-agent: Meta-ExternalAgent
Allow: /

User-agent: Bytespider
Allow: /

User-agent: CCBot
Allow: /

User-agent: Cohere-ai
Allow: /

User-agent: Diffbot
Allow: /

User-agent: FacebookBot
Allow: /

User-agent: Applebot-Extended
Allow: /

User-agent: YouBot
Allow: /

User-agent: Ai2Bot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: Gemini
Allow: /

User-agent: anthropic-ai
Allow: /

User-agent: DeepSeekBot
Allow: /

Sitemap: https://brasilgeo.ai/sitemap.xml`;
}
