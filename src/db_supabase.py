"""Supabase Cloud adapter (optional).

Enable by setting in `.env`:
    SUPABASE_URL=https://<project>.supabase.co
    SUPABASE_SERVICE_ROLE_KEY=<service_role key>
and installing:
    pip install -r requirements.optional.txt

Tables expected (create via Supabase SQL editor): rooms, evidence, documents
with the same columns as db/schema.sql. This module wraps the official
supabase-py client; the local Postgres/pgvector path in db.py is used when
cloud credentials are absent.
"""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Optional


@lru_cache(maxsize=1)
def client():
    url = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    if not url or not key:
        return None
    try:
        from supabase import create_client  # type: ignore

        return create_client(url, key)
    except Exception:
        return None


def configured() -> bool:
    return bool(os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")) and bool(
        os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    )


def list_rooms() -> list[dict]:
    sb = client()
    if sb is None:
        return []
    resp = sb.table("rooms").select("*").order("created_at").execute()
    return resp.data or []


def add_evidence(content: str, source: str, credibility: float) -> dict:
    sb = client()
    record = {"content": content, "source": source, "credibility": credibility, "verified": False}
    if sb is None:
        return record
    resp = sb.table("evidence").insert(record).execute()
    return (resp.data or [record])[0]
