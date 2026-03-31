"""
Esquema do banco de dados SQLite para pesquisa de citações.

Define as tabelas, índices e métodos de criação e migração
do banco de dados utilizado pelo módulo de pesquisa.
"""

from __future__ import annotations

import logging
import sqlite3
from typing import Optional

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Definições de esquema (DDL)
# ---------------------------------------------------------------------------

SCHEMA_VERSION = 1

CREATE_TABLE_COLLECTIONS = """
CREATE TABLE IF NOT EXISTS collections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query TEXT NOT NULL,
    provider TEXT NOT NULL,
    response TEXT NOT NULL DEFAULT '',
    timestamp TEXT NOT NULL,
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

CREATE_TABLE_CITATIONS = """
CREATE TABLE IF NOT EXISTS citations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    collection_id INTEGER NOT NULL,
    brand TEXT NOT NULL DEFAULT '',
    context TEXT NOT NULL DEFAULT '',
    sentiment TEXT NOT NULL DEFAULT 'neutral',
    position INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (collection_id) REFERENCES collections(id) ON DELETE CASCADE
);
"""

CREATE_TABLE_QUERIES = """
CREATE TABLE IF NOT EXISTS queries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    category TEXT DEFAULT '',
    sector TEXT DEFAULT '',
    language TEXT NOT NULL DEFAULT 'pt-br',
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

CREATE_TABLE_ANALYSIS_REPORTS = """
CREATE TABLE IF NOT EXISTS analysis_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_type TEXT NOT NULL,
    period_start TEXT,
    period_end TEXT,
    data TEXT NOT NULL DEFAULT '{}',
    summary TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

CREATE_TABLE_SCHEMA_MIGRATIONS = """
CREATE TABLE IF NOT EXISTS schema_migrations (
    version INTEGER PRIMARY KEY,
    applied_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""

# Índices para otimização de consultas
CREATE_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_collections_provider ON collections(provider);",
    "CREATE INDEX IF NOT EXISTS idx_collections_timestamp ON collections(timestamp);",
    "CREATE INDEX IF NOT EXISTS idx_collections_query ON collections(query);",
    "CREATE INDEX IF NOT EXISTS idx_citations_collection ON citations(collection_id);",
    "CREATE INDEX IF NOT EXISTS idx_citations_brand ON citations(brand);",
    "CREATE INDEX IF NOT EXISTS idx_citations_sentiment ON citations(sentiment);",
    "CREATE INDEX IF NOT EXISTS idx_queries_category ON queries(category);",
    "CREATE INDEX IF NOT EXISTS idx_queries_active ON queries(active);",
    "CREATE INDEX IF NOT EXISTS idx_reports_type ON analysis_reports(report_type);",
    "CREATE INDEX IF NOT EXISTS idx_reports_period ON analysis_reports(period_start, period_end);",
]

# Lista completa de DDL para criação inicial
ALL_TABLES = [
    CREATE_TABLE_COLLECTIONS,
    CREATE_TABLE_CITATIONS,
    CREATE_TABLE_QUERIES,
    CREATE_TABLE_ANALYSIS_REPORTS,
    CREATE_TABLE_SCHEMA_MIGRATIONS,
]


# ---------------------------------------------------------------------------
# Migrações
# ---------------------------------------------------------------------------

# Dicionário de migrações: versão -> lista de comandos SQL
MIGRATIONS: dict[int, list[str]] = {
    1: ALL_TABLES + CREATE_INDEXES,
}


# ---------------------------------------------------------------------------
# Funções públicas
# ---------------------------------------------------------------------------

def create_tables(db_path: str) -> None:
    """
    Cria todas as tabelas e índices no banco de dados.

    Se as tabelas já existirem, a operação é idempotente
    (não gera erro nem duplica estruturas).

    Args:
        db_path: Caminho para o arquivo do banco de dados SQLite.
    """
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        for ddl in ALL_TABLES:
            cursor.execute(ddl)

        for index_ddl in CREATE_INDEXES:
            cursor.execute(index_ddl)

        # Registrar versão do esquema
        cursor.execute(
            "INSERT OR IGNORE INTO schema_migrations (version) VALUES (?);",
            (SCHEMA_VERSION,),
        )

        conn.commit()
        logger.info("Tabelas criadas com sucesso em: %s", db_path)
    finally:
        conn.close()


def migrate(db_path: str, version: int) -> None:
    """
    Executa migrações do esquema até a versão especificada.

    Aplica sequencialmente todas as migrações pendentes, da versão
    atual até a versão alvo.

    Args:
        db_path: Caminho para o arquivo do banco de dados SQLite.
        version: Versão alvo do esquema.

    Raises:
        ValueError: Se a versão solicitada não existir nas migrações.
    """
    if version not in MIGRATIONS:
        available = sorted(MIGRATIONS.keys())
        raise ValueError(
            f"Versão de migração {version} não encontrada. "
            f"Versões disponíveis: {available}"
        )

    conn = sqlite3.connect(db_path)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        cursor = conn.cursor()

        # Criar tabela de migrações caso não exista
        cursor.execute(CREATE_TABLE_SCHEMA_MIGRATIONS)

        # Verificar versão atual
        cursor.execute(
            "SELECT COALESCE(MAX(version), 0) FROM schema_migrations;"
        )
        current_version = cursor.fetchone()[0]

        if current_version >= version:
            logger.info(
                "Banco já está na versão %d (solicitada: %d). "
                "Nenhuma migração necessária.",
                current_version,
                version,
            )
            return

        # Aplicar migrações pendentes em ordem
        for v in sorted(MIGRATIONS.keys()):
            if v <= current_version or v > version:
                continue

            logger.info("Aplicando migração para versão %d...", v)
            for sql in MIGRATIONS[v]:
                cursor.execute(sql)

            cursor.execute(
                "INSERT OR IGNORE INTO schema_migrations (version) VALUES (?);",
                (v,),
            )

        conn.commit()
        logger.info(
            "Migração concluída: versão %d -> %d", current_version, version
        )
    finally:
        conn.close()
