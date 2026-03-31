#!/bin/bash
# Filtro inteligente de builds.
# Verifica quais arquivos mudaram e decide se o build deve ser executado.

set -euo pipefail

BUILD_DIRS="site/ scripts/ tests/ orchestrator/ courses/ research/"
SKIP_PATTERNS="*.md docs/ content/ playbooks/ governance/ .github/"

echo "=== Filtro Inteligente de Build ==="

# Obter arquivos alterados no ultimo commit
CHANGED_FILES=$(git diff --name-only HEAD~1 HEAD 2>/dev/null || git diff --name-only HEAD)

if [ -z "$CHANGED_FILES" ]; then
    echo "Nenhum arquivo alterado. Pulando build."
    exit 1
fi

echo "Arquivos alterados:"
echo "$CHANGED_FILES" | sed 's/^/  /'

# Verificar se algum arquivo alterado esta em diretorios que requerem build
BUILD_NEEDED=false

for file in $CHANGED_FILES; do
    for dir in $BUILD_DIRS; do
        if echo "$file" | grep -q "^${dir}"; then
            BUILD_NEEDED=true
            echo "Arquivo relevante para build: $file"
            break 2
        fi
    done
done

if [ "$BUILD_NEEDED" = true ]; then
    echo ""
    echo "=== BUILD NECESSARIO ==="
    exit 0
else
    echo ""
    echo "=== BUILD NAO NECESSARIO (apenas docs/conteudo) ==="
    exit 1
fi
