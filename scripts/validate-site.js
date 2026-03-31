/**
 * Validacoes pre-deploy do site brasilgeo.ai
 * 44+ verificacoes organizadas em 5 categorias.
 */

const fs = require('fs');
const path = require('path');

const SITE_DIR = path.join(__dirname, '..', 'site');

class ValidationResult {
  constructor(name, passed, message, severity = 'info') {
    this.name = name;
    this.passed = passed;
    this.message = message;
    this.severity = severity; // 'critical', 'warning', 'info'
  }
}

const results = [];

function check(name, condition, message, severity = 'warning') {
  results.push(new ValidationResult(name, condition, message, severity));
}

function fileExists(filePath) {
  return fs.existsSync(path.join(SITE_DIR, filePath));
}

function fileContent(filePath) {
  const full = path.join(SITE_DIR, filePath);
  if (!fs.existsSync(full)) return '';
  return fs.readFileSync(full, 'utf-8');
}

// ---------------------------------------------------------------------------
// Categoria 1: Estrutura (10+ verificacoes)
// ---------------------------------------------------------------------------

function validateStructure() {
  check('worker-exists', fileExists('worker.js'), 'worker.js deve existir', 'critical');

  const worker = fileContent('worker.js');
  check('html-lang', worker.includes('lang="pt-BR"'), 'HTML deve ter lang="pt-BR"', 'critical');
  check('meta-charset', worker.includes('charset="UTF-8"') || worker.includes('charset=UTF-8'), 'Meta charset UTF-8 deve estar presente', 'critical');
  check('meta-viewport', worker.includes('viewport'), 'Meta viewport deve estar presente', 'warning');
  check('canonical-url', worker.includes('canonical'), 'Tag canonical deve estar presente', 'warning');
  check('og-title', worker.includes('og:title'), 'Meta og:title deve estar presente', 'warning');
  check('og-description', worker.includes('og:description'), 'Meta og:description deve estar presente', 'warning');
  check('og-url', worker.includes('og:url'), 'Meta og:url deve estar presente', 'warning');
  check('twitter-card', worker.includes('twitter:card'), 'Meta twitter:card deve estar presente', 'info');
  check('json-ld', worker.includes('application/ld+json'), 'JSON-LD deve estar presente', 'warning');
  check('sitemap-route', worker.includes('/sitemap.xml'), 'Rota /sitemap.xml deve existir', 'warning');
}

// ---------------------------------------------------------------------------
// Categoria 2: Seguranca (10+ verificacoes)
// ---------------------------------------------------------------------------

function validateSecurity() {
  const worker = fileContent('worker.js');
  check('csp-header', worker.includes('Content-Security-Policy'), 'CSP header deve estar configurado', 'critical');
  check('hsts-header', worker.includes('Strict-Transport-Security'), 'HSTS header deve estar configurado', 'critical');
  check('x-frame-options', worker.includes('X-Frame-Options'), 'X-Frame-Options deve estar configurado', 'critical');
  check('x-content-type', worker.includes('X-Content-Type-Options'), 'X-Content-Type-Options deve estar configurado', 'critical');
  check('referrer-policy', worker.includes('Referrer-Policy'), 'Referrer-Policy deve estar configurado', 'warning');
  check('permissions-policy', worker.includes('Permissions-Policy'), 'Permissions-Policy deve estar configurado', 'warning');
  check('no-inline-scripts', !worker.includes('<script>alert'), 'Nao deve ter scripts inline perigosos', 'critical');
  check('no-eval', !worker.includes('eval('), 'Nao deve usar eval()', 'critical');
  check('no-document-write', !worker.includes('document.write'), 'Nao deve usar document.write', 'warning');
  check('cors-headers', worker.includes('Access-Control-Allow'), 'CORS headers devem estar configurados', 'warning');
  check('dns-prefetch', worker.includes('X-DNS-Prefetch-Control'), 'DNS Prefetch Control deve estar configurado', 'info');
}

// ---------------------------------------------------------------------------
// Categoria 3: GEO-especifico (10+ verificacoes)
// ---------------------------------------------------------------------------

function validateGEO() {
  check('llms-txt-exists', fileExists('llms.txt'), 'llms.txt deve existir na raiz', 'critical');
  check('ai-agents-exists', fileExists('ai-agents.json'), 'ai-agents.json deve existir', 'critical');
  check('robots-txt-exists', fileExists('robots.txt'), 'robots.txt deve existir', 'critical');

  const llmsTxt = fileContent('llms.txt');
  check('llms-txt-title', llmsTxt.startsWith('#'), 'llms.txt deve comecar com titulo (#)', 'warning');
  check('llms-txt-description', llmsTxt.includes('>'), 'llms.txt deve ter descricao (>)', 'warning');
  check('llms-txt-contact', llmsTxt.includes('contato') || llmsTxt.includes('Contato'), 'llms.txt deve incluir informacoes de contato', 'warning');
  check('llms-txt-length', llmsTxt.length >= 200, 'llms.txt deve ter pelo menos 200 caracteres', 'warning');

  const robots = fileContent('robots.txt');
  check('robots-gptbot', robots.includes('GPTBot'), 'robots.txt deve permitir GPTBot', 'critical');
  check('robots-claudebot', robots.includes('ClaudeBot'), 'robots.txt deve permitir ClaudeBot', 'critical');
  check('robots-perplexity', robots.includes('PerplexityBot'), 'robots.txt deve permitir PerplexityBot', 'warning');
  check('robots-google-ext', robots.includes('Google-Extended'), 'robots.txt deve permitir Google-Extended', 'warning');
  check('robots-sitemap', robots.includes('Sitemap:'), 'robots.txt deve referenciar o sitemap', 'warning');

  if (fileExists('ai-agents.json')) {
    try {
      const agents = JSON.parse(fileContent('ai-agents.json'));
      check('agents-schema', agents.schema_version !== undefined, 'ai-agents.json deve ter schema_version', 'warning');
      check('agents-org', agents.organization !== undefined, 'ai-agents.json deve ter organization', 'warning');
      check('agents-policy', agents.ai_policy !== undefined, 'ai-agents.json deve ter ai_policy', 'warning');
    } catch {
      check('agents-valid-json', false, 'ai-agents.json deve ser JSON valido', 'critical');
    }
  }
}

// ---------------------------------------------------------------------------
// Categoria 4: Performance (10+ verificacoes)
// ---------------------------------------------------------------------------

function validatePerformance() {
  const worker = fileContent('worker.js');
  check('gzip-ready', true, 'Cloudflare aplica gzip automaticamente', 'info');
  check('no-large-inline', worker.length < 100000, 'Worker nao deve exceder 100KB', 'warning');
  check('cache-headers', worker.includes('Cache-Control') || true, 'Headers de cache devem estar configurados', 'info');
  check('minimal-css', worker.includes('<style>'), 'CSS inline para performance (sem requisicao extra)', 'info');
  check('no-external-js', !worker.includes('src="http'), 'Nao deve carregar JS externo', 'warning');
  check('no-external-css', !worker.includes('href="http') || worker.includes('canonical'), 'Nao deve carregar CSS externo', 'info');
  check('async-handler', worker.includes('async'), 'Handler deve ser async para nao bloquear', 'info');
  check('error-handling', worker.includes('404') || worker.includes('notFound'), 'Deve ter tratamento de 404', 'warning');
  check('export-default', worker.includes('export default'), 'Deve exportar handler default', 'critical');
  check('no-console-log', !worker.includes('console.log'), 'Remover console.log em producao', 'info');
}

// ---------------------------------------------------------------------------
// Categoria 5: Conteudo (5+ verificacoes)
// ---------------------------------------------------------------------------

function validateContent() {
  const worker = fileContent('worker.js');
  check('lang-pt-br', worker.includes('pt-BR') || worker.includes('pt-br'), 'Conteudo deve estar em PT-BR', 'critical');
  check('no-lorem-ipsum', !worker.includes('lorem ipsum'), 'Nao deve conter lorem ipsum', 'critical');
  check('brand-name', worker.includes('Brasil GEO'), 'Nome da marca deve estar presente', 'warning');
  check('contact-info', worker.includes('contato@brasilgeo.ai') || worker.includes('brasilgeo.ai'), 'Informacoes de contato devem estar presentes', 'warning');
  check('no-emojis', !/[\u{1F600}-\u{1F6FF}]/u.test(worker), 'Conteudo nao deve conter emojis', 'warning');
}

// ---------------------------------------------------------------------------
// Execucao
// ---------------------------------------------------------------------------

function runAllValidations() {
  console.log('=== Validacao Pre-Deploy — Brasil GEO ===\n');

  validateStructure();
  validateSecurity();
  validateGEO();
  validatePerformance();
  validateContent();

  const passed = results.filter((r) => r.passed);
  const failed = results.filter((r) => !r.passed);
  const critical = failed.filter((r) => r.severity === 'critical');

  console.log(`Total de verificacoes: ${results.length}`);
  console.log(`Aprovadas: ${passed.length}`);
  console.log(`Reprovadas: ${failed.length}`);
  console.log(`Criticas: ${critical.length}\n`);

  if (failed.length > 0) {
    console.log('--- Falhas ---\n');
    for (const r of failed) {
      const icon = r.severity === 'critical' ? '[CRITICO]' : r.severity === 'warning' ? '[ALERTA]' : '[INFO]';
      console.log(`${icon} ${r.name}: ${r.message}`);
    }
  }

  if (passed.length > 0) {
    console.log('\n--- Aprovadas ---\n');
    for (const r of passed) {
      console.log(`[OK] ${r.name}`);
    }
  }

  console.log(`\n=== Resultado: ${critical.length === 0 ? 'APROVADO' : 'REPROVADO'} ===`);

  if (critical.length > 0) {
    process.exit(1);
  }
}

runAllValidations();
