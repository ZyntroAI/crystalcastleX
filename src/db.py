File created successfully at: C:\Users\SNAP\Dola\chats\2026-12-01\new-chat-2\crystalcastleX\src\db.py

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
# --------------------------------------------
---
This content is too long to show in full.
