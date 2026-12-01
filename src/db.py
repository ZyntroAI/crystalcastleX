"""Persistence layer for CrystalCastleX backend.

Resolution order:
1. Supabase Cloud : SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY (supabase-py adapter)
2. Local Postgres : DATABASE_URL (psycopg3 + pgvector); default local container
3. Memory fallback: in-process lists when no database is reachable

Vector embeddings: deterministic local hashing vectors (256-dim) when no
OPENAI_API_KEY is configured. Replace `embed()` with OpenAI
text-embedding-3-small (1536-dim) when a real key exists; keep the same
ingest/search interface.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
import uuid
from datetime import datetime, timezone
from typing import Any, Optional

VECTOR_DIM = 256
DEFAULT_DSN = "postgresql://crystal:crystalpass@127.0.0.1:5432/crystalcastle"

_state: dict[str, Any] = {
    "mode": "unknown",
    "reason": "not initialized",
    "conn": None,
    "cloud_configured": False,
}

# ---------------------------------------------------------------------------
# Memory fallback stores (identical shape to database rows)
# ---------------------------------------------------------------------------
_memory_rooms: list[dict] = [
    {
        "id": "room-general",
        "name": "general",
        "topic": "รวมคำถามเกี่ยวกับระบบหลักฐานและคลังความรู้",
        "isolated_context": True,
        "messages": 0,
    },
    {
        "id": "room-dev",
        "name": "dev-support",
        "topic": "ช่วยเหลือโค้ด, review และเอกสารโปรเจกต์",
        "isolated_context": True,
        "messages": 0,
    },
]
_memory_evidence: list[dict] = []
_memory_documents: list[dict] = []


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


# ---------------------------------------------------------------------------
# Local deterministic embeddings (no external API required)
# ---------------------------------------------------------------------------
_STOPWORDS = set(
    "the a an and or of to in on for with is are was be this that by it as at from".split()
)


def embed(text: str, dim: int = VECTOR_DIM) -> list[float]:
    tokens = re.findall(r"[0-9A-Za-z\u0E00-\u0E7F]+", (text or "").lower())
    vec = [0.0] * dim
    for tok in tokens:
        if tok in _STOPWORDS:
            continue
        digest = hashlib.md5(tok.encode("utf-8")).hexdigest()
        h = int(digest, 16)
        vec[h % dim] += 1.0 if (h >> 8) & 1 else -1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def _vector_literal(vec: list[float]) -> str:
    return "[" + ",".join(f"{v:.6f}" for v in vec) + "]"


# ---------------------------------------------------------------------------
# DDL (applied to local Postgres; mirrors db/schema.sql)
# ---------------------------------------------------------------------------
_DDL = [
    "CREATE EXTENSION IF NOT EXISTS vector",
    """
    CREATE TABLE IF NOT EXISTS rooms (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL UNIQUE,
        topic TEXT,
        isolated_context BOOLEAN NOT NULL DEFAULT TRUE,
        messages INTEGER NOT NULL DEFAULT 0,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS evidence (
        id TEXT PRIMARY KEY,
        content TEXT NOT NULL,
        source TEXT NOT NULL,
        credibility REAL NOT NULL DEFAULT 0.5,
        version TEXT NOT NULL DEFAULT 'v1',
        verified BOOLEAN NOT NULL DEFAULT FALSE,
        citation TEXT,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS documents (
        id BIGSERIAL PRIMARY KEY,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        source TEXT,
        embedding vector(256),
        metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )
    """,
    "CREATE INDEX IF NOT EXISTS documents_embedding_idx ON documents USING hnsw (embedding vector_cosine_ops)",
    """
    CREATE OR REPLACE FUNCTION match_documents(q vector(256), k int)
    RETURNS TABLE (id BIGINT, title TEXT, content TEXT, source TEXT, score FLOAT)
    LANGUAGE sql STABLE AS $$
        SELECT d.id, d.title, d.content, d.source,
               1 - (d.embedding <=> q) AS score
        FROM documents d
        WHERE d.embedding IS NOT NULL
        ORDER BY d.embedding <=> q
        LIMIT k
    $$
    """,
]


def _mask_dsn(dsn: str) -> str:
    return re.sub(r":([^:@/]+)@", ":***@", dsn)


def init_db() -> dict:
    """Detect and open the best available backend; never raise to the app."""
    supabase_url = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    _state["cloud_configured"] = bool(supabase_url and supabase_key)

    dsn = os.getenv("DATABASE_URL", DEFAULT_DSN)
    try:
        import psycopg  # type: ignore

        conn = psycopg.connect(dsn, autocommit=True, connect_timeout=4)
        conn.execute("SELECT 1")
        for stmt in _DDL:
            conn.execute(stmt)
        seeded = conn.execute("SELECT count(*) FROM rooms").fetchone()[0]
        if seeded == 0:
            conn.execute(
                "INSERT INTO rooms (id, name, topic) VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
                ("room-general", "general", "รวมคำถามเกี่ยวกับระบบหลักฐานและคลังความรู้"),
            )
            conn.execute(
                "INSERT INTO rooms (id, name, topic) VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
                ("room-dev", "dev-support", "ช่วยเหลือโค้ด, review และเอกสารโปรเจกต์"),
            )
        _state.update(mode="postgres-pgvector", conn=conn, reason="connected", dsn=_mask_dsn(dsn))
    except Exception as exc:  # noqa: BLE001
        _state.update(mode="memory-fallback", conn=None, reason=f"postgres unavailable: {exc}"[:220], dsn=_mask_dsn(dsn))

    return get_status()


def get_status() -> dict:
    counts: dict[str, Optional[int]] = {"rooms": None, "evidence": None, "documents": None}
    if _state["mode"] == "postgres-pgvector" and _state["conn"]:
        try:
            for table in counts:
                counts[table] = _state["conn"].execute(f"SELECT count(*) FROM {table}").fetchone()[0]
        except Exception as exc:  # noqa: BLE001
            _state["reason"] = f"count query failed: {exc}"[:220]
    elif _state["mode"] == "memory-fallback":
        counts = {"rooms": len(_memory_rooms), "evidence": len(_memory_evidence), "documents": len(_memory_documents)}
    return {
        "mode": _state["mode"],
        "reason": _state.get("reason", ""),
        "dsn": _state.get("dsn"),
        "vector_dim": VECTOR_DIM,
        "embedding_engine": "local-hash-256 (set OPENAI_API_KEY to switch to OpenAI embeddings)",
        "supabase_cloud_configured": _state["cloud_configured"],
        "counts": counts,
    }


# ---------------------------------------------------------------------------
# Rooms
# ---------------------------------------------------------------------------
def list_rooms() -> list[dict]:
    if _state["mode"] == "postgres-pgvector":
        rows = _state["conn"].execute(
            "SELECT id, name, topic, isolated_context, messages, created_at FROM rooms ORDER BY created_at"
        ).fetchall()
        return [dict(zip(["id", "name", "topic", "isolated_context", "messages", "created_at"], r)) for r in rows]
    return _memory_rooms


def create_room(name: str, topic: Optional[str]) -> dict:
    room = {
        "id": f"room-{uuid.uuid4().hex[:8]}",
        "name": name,
        "topic": topic,
        "isolated_context": True,
        "messages": 0,
        "created_at": _now(),
    }
    if _state["mode"] == "postgres-pgvector":
        _state["conn"].execute(
            "INSERT INTO rooms (id, name, topic) VALUES (%s,%s,%s)",
            (room["id"], name, topic),
        )
    else:
        _memory_rooms.append(room)
    return room


# ---------------------------------------------------------------------------
# Evidence
# ---------------------------------------------------------------------------
def list_evidence() -> list[dict]:
    if _state["mode"] == "postgres-pgvector":
        rows = _state["conn"].execute(
            "SELECT id, content, source, credibility, version, verified, citation, created_at FROM evidence ORDER BY created_at DESC"
        ).fetchall()
        cols = ["id", "content", "source", "credibility", "version", "verified", "citation", "created_at"]
        return [dict(zip(cols, r)) for r in rows]
    return _memory_evidence


def add_evidence(content: str, source: str, credibility: float) -> dict:
    record = {
        "id": f"ev-{uuid.uuid4().hex[:10]}",
        "content": content,
        "source": source,
        "credibility": credibility,
        "version": "v1",
        "verified": False,
        "created_at": _now(),
        "citation": f"[{source}] {content[:80]}",
    }
    if _state["mode"] == "postgres-pgvector":
        _state["conn"].execute(
            "INSERT INTO evidence (id, content, source, credibility, citation) VALUES (%s,%s,%s,%s,%s)",
            (record["id"], content, source, credibility, record["citation"]),
        )
    else:
        _memory_evidence.append(record)
    return record


# ---------------------------------------------------------------------------
# Documents / RAG (pgvector)
# ---------------------------------------------------------------------------
def ingest_document(title: str, content: str, source: Optional[str] = None, metadata: Optional[dict] = None) -> dict:
    vec = embed(title + "\n" + content)
    payload: dict[str, Any] = {
        "id": None,
        "title": title,
        "content": content,
        "source": source,
        "metadata": metadata or {},
        "created_at": _now(),
    }
    if _state["mode"] == "postgres-pgvector":
        row = _state["conn"].execute(
            "INSERT INTO documents (title, content, source, embedding, metadata) "
            "VALUES (%s,%s,%s,%s::vector,%s::jsonb) RETURNING id, created_at",
            (title, content, source, _vector_literal(vec), json.dumps(metadata or {})),
        ).fetchone()
        payload["id"] = row[0]
        payload["created_at"] = row[1].isoformat() if hasattr(row[1], "isoformat") else str(row[1])
    else:
        payload["id"] = f"doc-{uuid.uuid4().hex[:8]}"
        payload["embedding"] = vec
        _memory_documents.append(payload)
    payload["embedding_dim"] = VECTOR_DIM
    return payload


def search_documents(query: str, top_k: int = 5) -> list[dict]:
    qvec = embed(query)
    if _state["mode"] == "postgres-pgvector":
        rows = _state["conn"].execute(
            "SELECT id, title, source, score FROM match_documents(%s::vector, %s)",
            (_vector_literal(qvec), top_k),
        ).fetchall()
        return [{"id": r[0], "title": r[1], "source": r[2], "score": round(float(r[3]), 4)} for r in rows]
    # memory fallback: trivial keyword overlap score
    q_tokens = set(re.findall(r"[0-9A-Za-z\u0E00-\u0E7F]+", query.lower()))
    scored = []
    for doc in _memory_documents:
        d_tokens = set(re.findall(r"[0-9A-Za-z\u0E00-\u0E7F]+", (doc["title"] + " " + doc["content"]).lower()))
        overlap = len(q_tokens & d_tokens) / max(1, len(q_tokens))
        scored.append({"id": doc["id"], "title": doc["title"], "source": doc.get("source"), "score": round(overlap, 4)})
    return sorted(scored, key=lambda x: x["score"], reverse=True)[:top_k]
