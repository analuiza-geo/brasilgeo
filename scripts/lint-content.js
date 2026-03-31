/**
 * Lint de consistencia de entidade.
 * Verifica que nomes de marca sao usados de forma consistente em todo o conteudo.
 */

const fs = require('fs');
const path = require('path');

const ENTITY_DEFINITIONS = {
  'Brasil GEO': {
    canonical: 'Brasil GEO',
    allowed: ['Brasil GEO', 'brasilgeo', 'brasilgeo.ai'],
    forbidden: ['BrasilGeo', 'Brasil Geo', 'BRASIL GEO', 'brasil geo', 'Brasil-GEO'],
  },
  'Alexandre Caramaschi': {
    canonical: 'Alexandre Caramaschi',
    allowed: ['Alexandre Caramaschi', 'Alexandre'],
    forbidden: ['Alex Caramaschi', 'A. Caramaschi'],
  },
  'GEO': {
    canonical: 'GEO',
    allowed: ['GEO', 'Generative Engine Optimization'],
    forbidden: ['Geo', 'geo', 'G.E.O.', 'G.E.O'],
  },
};

const SCAN_DIRS = [
  path.join(__dirname, '..', 'content'),
  path.join(__dirname, '..', 'site'),
  path.join(__dirname, '..', 'playbooks'),
];

const SCAN_EXTENSIONS = ['.md', '.html', '.txt'];

function findFiles(dir, extensions) {
  const files = [];
  if (!fs.existsSync(dir)) return files;

  const entries = fs.readdirSync(dir, { withFileTypes: true });
  for (const entry of entries) {
    const fullPath = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      files.push(...findFiles(fullPath, extensions));
    } else if (extensions.some((ext) => entry.name.endsWith(ext))) {
      files.push(fullPath);
    }
  }
  return files;
}

function lintFile(filePath) {
  const content = fs.readFileSync(filePath, 'utf-8');
  const lines = content.split('\n');
  const issues = [];

  for (const [entityName, def] of Object.entries(ENTITY_DEFINITIONS)) {
    for (const forbidden of def.forbidden) {
      for (let i = 0; i < lines.length; i++) {
        const col = lines[i].indexOf(forbidden);
        if (col !== -1) {
          // Verificar que nao e parte de uma URL ou path
          const context = lines[i].substring(Math.max(0, col - 10), col + forbidden.length + 10);
          if (context.includes('://') || context.includes('/')) continue;

          issues.push({
            file: filePath,
            line: i + 1,
            column: col + 1,
            found: forbidden,
            expected: def.canonical,
            context: lines[i].trim().substring(0, 100),
          });
        }
      }
    }
  }

  return issues;
}

function run() {
  console.log('=== Lint de Consistencia de Entidade ===\n');

  const allFiles = [];
  for (const dir of SCAN_DIRS) {
    allFiles.push(...findFiles(dir, SCAN_EXTENSIONS));
  }

  console.log(`Arquivos encontrados: ${allFiles.length}\n`);

  let totalIssues = 0;

  for (const file of allFiles) {
    const issues = lintFile(file);
    if (issues.length > 0) {
      totalIssues += issues.length;
      for (const issue of issues) {
        const relPath = path.relative(path.join(__dirname, '..'), issue.file);
        console.log(
          `${relPath}:${issue.line}:${issue.column} — ` +
          `Encontrado "${issue.found}", esperado "${issue.expected}"`
        );
        console.log(`  Contexto: ${issue.context}\n`);
      }
    }
  }

  console.log(`\n=== Total: ${totalIssues} inconsistencia(s) encontrada(s) ===`);

  if (totalIssues > 0) {
    process.exit(1);
  }
}

run();
