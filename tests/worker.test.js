/**
 * Testes do Cloudflare Worker — brasilgeo.ai
 * Utiliza Node.js test runner nativo.
 */

const { describe, it } = require('node:test');
const assert = require('node:assert/strict');
const path = require('path');
const fs = require('fs');

const SITE_DIR = path.join(__dirname, '..', 'site');

function readFile(name) {
  return fs.readFileSync(path.join(SITE_DIR, name), 'utf-8');
}

// ---------------------------------------------------------------------------
// Testes de arquivos estaticos
// ---------------------------------------------------------------------------

describe('Arquivos estaticos do site', () => {
  it('worker.js deve existir', () => {
    assert.ok(fs.existsSync(path.join(SITE_DIR, 'worker.js')));
  });

  it('llms.txt deve existir', () => {
    assert.ok(fs.existsSync(path.join(SITE_DIR, 'llms.txt')));
  });

  it('ai-agents.json deve existir', () => {
    assert.ok(fs.existsSync(path.join(SITE_DIR, 'ai-agents.json')));
  });

  it('robots.txt deve existir', () => {
    assert.ok(fs.existsSync(path.join(SITE_DIR, 'robots.txt')));
  });
});

// ---------------------------------------------------------------------------
// Testes do llms.txt
// ---------------------------------------------------------------------------

describe('llms.txt', () => {
  const content = readFile('llms.txt');

  it('deve comecar com titulo (#)', () => {
    assert.ok(content.startsWith('#'));
  });

  it('deve conter nome da empresa', () => {
    assert.ok(content.includes('Brasil GEO'));
  });

  it('deve conter descricao de servicos', () => {
    assert.ok(content.includes('Servicos') || content.includes('servicos'));
  });

  it('deve conter informacoes de contato', () => {
    assert.ok(content.includes('brasilgeo.ai'));
  });

  it('deve ter pelo menos 200 caracteres', () => {
    assert.ok(content.length >= 200);
  });
});

// ---------------------------------------------------------------------------
// Testes do ai-agents.json
// ---------------------------------------------------------------------------

describe('ai-agents.json', () => {
  const content = readFile('ai-agents.json');
  let parsed;

  it('deve ser JSON valido', () => {
    parsed = JSON.parse(content);
    assert.ok(parsed);
  });

  it('deve ter schema_version', () => {
    parsed = parsed || JSON.parse(content);
    assert.ok(parsed.schema_version);
  });

  it('deve ter organization com name e url', () => {
    parsed = parsed || JSON.parse(content);
    assert.ok(parsed.organization);
    assert.ok(parsed.organization.name);
    assert.ok(parsed.organization.url);
  });

  it('deve ter ai_policy', () => {
    parsed = parsed || JSON.parse(content);
    assert.ok(parsed.ai_policy);
  });

  it('deve permitir crawling', () => {
    parsed = parsed || JSON.parse(content);
    assert.strictEqual(parsed.ai_policy.allow_crawling, true);
  });

  it('deve permitir citacao', () => {
    parsed = parsed || JSON.parse(content);
    assert.strictEqual(parsed.ai_policy.allow_citation, true);
  });

  it('deve ter capabilities listadas', () => {
    parsed = parsed || JSON.parse(content);
    assert.ok(Array.isArray(parsed.capabilities));
    assert.ok(parsed.capabilities.length > 0);
  });
});

// ---------------------------------------------------------------------------
// Testes do robots.txt
// ---------------------------------------------------------------------------

describe('robots.txt', () => {
  const content = readFile('robots.txt');

  it('deve permitir todos os user-agents', () => {
    assert.ok(content.includes('User-agent: *'));
    assert.ok(content.includes('Allow: /'));
  });

  it('deve permitir GPTBot', () => {
    assert.ok(content.includes('GPTBot'));
  });

  it('deve permitir ClaudeBot', () => {
    assert.ok(content.includes('ClaudeBot'));
  });

  it('deve permitir PerplexityBot', () => {
    assert.ok(content.includes('PerplexityBot'));
  });

  it('deve permitir Google-Extended', () => {
    assert.ok(content.includes('Google-Extended'));
  });

  it('deve referenciar sitemap', () => {
    assert.ok(content.includes('Sitemap:'));
    assert.ok(content.includes('sitemap.xml'));
  });
});

// ---------------------------------------------------------------------------
// Testes do worker.js (analise estatica)
// ---------------------------------------------------------------------------

describe('worker.js — seguranca', () => {
  const content = readFile('worker.js');

  it('deve configurar Content-Security-Policy', () => {
    assert.ok(content.includes('Content-Security-Policy'));
  });

  it('deve configurar Strict-Transport-Security', () => {
    assert.ok(content.includes('Strict-Transport-Security'));
  });

  it('deve configurar X-Frame-Options', () => {
    assert.ok(content.includes('X-Frame-Options'));
  });

  it('deve configurar X-Content-Type-Options', () => {
    assert.ok(content.includes('X-Content-Type-Options'));
  });

  it('deve configurar Referrer-Policy', () => {
    assert.ok(content.includes('Referrer-Policy'));
  });

  it('deve configurar CORS headers', () => {
    assert.ok(content.includes('Access-Control-Allow-Origin'));
  });

  it('nao deve usar eval()', () => {
    assert.ok(!content.includes('eval('));
  });
});

describe('worker.js — rotas', () => {
  const content = readFile('worker.js');

  it('deve ter rota para /', () => {
    assert.ok(content.includes("path === '/'"));
  });

  it('deve ter rota para /llms.txt', () => {
    assert.ok(content.includes('/llms.txt'));
  });

  it('deve ter rota para /ai-agents.json', () => {
    assert.ok(content.includes('/ai-agents.json'));
  });

  it('deve ter rota para /robots.txt', () => {
    assert.ok(content.includes('/robots.txt'));
  });

  it('deve ter rota para /sitemap.xml', () => {
    assert.ok(content.includes('/sitemap.xml'));
  });

  it('deve tratar 404', () => {
    assert.ok(content.includes('404'));
  });

  it('deve exportar handler default', () => {
    assert.ok(content.includes('export default'));
  });
});

describe('worker.js — conteudo', () => {
  const content = readFile('worker.js');

  it('deve usar lang="pt-BR"', () => {
    assert.ok(content.includes('lang="pt-BR"'));
  });

  it('deve ter meta tags Open Graph', () => {
    assert.ok(content.includes('og:title'));
    assert.ok(content.includes('og:description'));
  });

  it('deve ter JSON-LD', () => {
    assert.ok(content.includes('application/ld+json'));
  });

  it('deve mencionar Brasil GEO', () => {
    assert.ok(content.includes('Brasil GEO'));
  });
});
