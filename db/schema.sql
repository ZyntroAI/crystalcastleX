File created successfully at: C:\Users\SNAP\Dola\chats\2026-12-01\new-chat-2\crystalcastleX\db\schema.sql

-- CrystalCastleX — local Postgres + pgvector schema
-- Applied automatically on backend startup when DATABASE_URL points to Postgres.
-- Compatible with Supabase Postgres (same vector extension) when using cloud keys.

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS rooms (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    topic TEXT,
    isolated_context BOOLEAN NOT NULL DEFAULT TRUE,
    messages INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS evidence (
    id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    source TEXT NOT NULL,
    credibility REAL NOT NULL DEFAULT 0.5,
    version TEXT NOT NULL DEFAULT 'v1',
    verified BOOLEAN NOT NULL DEFAULT FALSE,
    citation TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS documents (
    id BIGSERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    source TEXT,
    embedding vector(256),
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS documents_embedding_idx
    ON documents USING hnsw (embedding vector_cosine_ops);

-- Cosine similarity search; returns 1 - distance as score (0..1, higher = closer)
CREATE OR REPLACE FUNCTION match_documents(q vector(256), k int)
RETURNS TABLE (
    id BIGINT,
    title TEXT,
    content TEXT,
    source TEXT,
    score FLOAT
)
LANGUAGE sql STABLE AS $$
    SELECT d.id, d.title, d.content, d.source,
           1 - (d.embedding <=> q) AS score
    FROM documents d
    WHERE d.embedding IS NOT NULL
    ORDER BY d.embedding <=> q
    LIMIT k;
$$;
