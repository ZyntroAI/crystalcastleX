"""CrystalCastleX FastAPI backend — v2.8.0 Balanced Edition.

Run from repository root:
    uvicorn main:app --host 0.0.0.0 --port 8000 --reload
or:
    python main.py

Docs:
    Swagger UI : GET /api/docs
    ReDoc      : GET /api/redoc
    Health     : GET /api/health
    DB status  : GET /api/db/status
    RAG search : POST /api/rag/search

Persistence (src/db.py):
    1. Supabase Cloud  (SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY)
    2. Local Postgres  (DATABASE_URL, psycopg3 + pgvector)
    3. Memory fallback when no database is reachable
"""

from __future__ import annotations

import os
import re
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Literal, Optional

from fastapi import FastAPI, Header, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # pragma: no cover - dotenv optional
    pass

from src import db as persistence

APP_NAME = "CrystalCastleX"
APP_VERSION = "2.8.0"
STARTED_AT = datetime.now(timezone.utc).isoformat()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    persistence.init_db()
    yield


app = FastAPI(
    title="CrystalCastleX API",
    summary="Runner AI powered by ZyntroAI — PKB + RAG + Multi-Room + Evidence + Helping Components",
    version=APP_VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Feature catalog (README feature table)
# ---------------------------------------------------------------------------
FEATURE_GROUPS: dict[str, list[str]] = {
    "Core": ["C0 Primary Gate", "C2 Python Engine", "Agentic Orchestration", "Webhook Admin", "Security Bundle"],
    "Knowledge": ["PKB Sync", "RAG Retrieval", "Obsidian Linking", "Vector Search", "Docs Auto-Fix"],
    "Conversation": ["Multi-Room Management", "Room Context Isolation", "Session History"],
    "Evidence": ["Source Tracking", "Verification Log", "Credibility Score", "Version Traceability", "Citation"],
    "Helping": ["Shrink / Text Summarize", "Self-Improve / Refine", "Code Check", "Docs Polish", "Gitignore Gen", "ESLint Scan"],
    "DevOps": ["CI/CD Integration", "Health Check", "Version Endpoint", "Auto-Deploy", "Requirements Lock"],
}

EVIDENCE_PARTS = [
    {"key": "source_tracking", "name": "Source Tracking", "purpose": "record every source URL, note id or document behind an answer"},
    {"key": "verification_log", "name": "Verification Log", "purpose": "append who/when verified a claim and the check performed"},
    {"key": "credibility_score", "name": "Credibility Score", "purpose": "0..1 score based on source type and corroboration"},
    {"key": "version_traceability", "name": "Version Traceability", "purpose": "link record to knowledge-base file version and update time"},
    {"key": "citation", "name": "Citation", "purpose": "machine-readable citation block attached to each evidence record"},
]


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------
class ShrinkRequest(BaseModel):
    text: str
    max_sentences: int = Field(3, ge=1, le=20)
    mode: Literal["extract", "truncate"] = "extract"


class HelpingRequest(BaseModel):
    text: Optional[str] = None
    code: Optional[str] = None
    stack: Literal["node", "python", "both", "generic"] = "generic"
    max_sentences: int = Field(3, ge=1, le=20)


class EslintRequest(BaseModel):
    code: str


class RoomCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=60)
    topic: Optional[str] = None


class EvidenceCreate(BaseModel):
    content: str
    source: str
    credibility: float = Field(0.5, ge=0.0, le=1.0)


class RagIngest(BaseModel):
    title: str
    content: str
    source: Optional[str] = None
    metadata: Optional[dict] = None


class RagSearch(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(5, ge=1, le=20)


# ---------------------------------------------------------------------------
# Offline helpers (no external LLM required)
# ---------------------------------------------------------------------------
def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def shrink_text(text: str, max_sentences: int = 3, mode: str = "extract") -> dict:
    sentences = _split_sentences(text)
    if mode == "truncate":
        joined = " ".join(sentences)
        kept = joined[: max_sentences * 180].rsplit(" ", 1)[0]
    else:
        kept = " ".join(sentences[:max_sentences])
    return {
        "original_chars": len(text),
        "original_sentences": len(sentences),
        "mode": mode,
        "condensed": kept,
        "condensed_chars": len(kept),
        "compression_ratio": round(len(kept) / max(1, len(text)), 3),
    }


DANGEROUS_PATTERNS = [
    ("eval(", "no-eval", "error"),
    ("exec(", "no-exec", "error"),
    ("os.system(", "no-shell", "error"),
    ("subprocess.call(", "no-shell", "warning"),
    ("document.write(", "no-document-write", "warning"),
]


def code_check(code: str) -> dict:
    issues: list[dict] = []
    lines = code.splitlines()
    for no, line in enumerate(lines, 1):
        if len(line) > 120:
            issues.append({"line": no, "rule": "max-len", "severity": "warning", "message": "line longer than 120 characters"})
        for needle, rule, severity in DANGEROUS_PATTERNS:
            if needle in line:
                issues.append({"line": no, "rule": rule, "severity": severity, "message": f"{needle} usage detected"})
        if re.search(r"\b(TODO|FIXME|XXX|HACK)\b", line):
            issues.append({"line": no, "rule": "no-fixme", "severity": "warning", "message": "unresolved marker in code"})
    errors = sum(1 for i in issues if i["severity"] == "error")
    warnings = sum(1 for i in issues if i["severity"] == "warning")
    score = max(0, 100 - 20 * errors - 5 * warnings)
    return {"lines": len(lines), "errors": errors, "warnings": warnings, "score": score, "issues": issues}


def eslint_scan(code: str) -> dict:
    rules = [
        ("no-eval", r"\beval\s*\(", "error"),
        ("no-debugger", r"\bdebugger\b", "error"),
        ("no-console", r"console\.(log|warn|error|info)\b", "warning"),
        ("no-alert", r"\balert\s*\(", "warning"),
    ]
    findings: list[dict] = []
    for no, line in enumerate(code.splitlines(), 1):
        for rule, pattern, severity in rules:
            if re.search(pattern, line):
                findings.append({"line": no, "rule": rule, "severity": severity, "code": line.strip()[:120]})
    return {
        "file": "inline.js",
        "summary": {"errors": sum(1 for f in findings if f["severity"] == "error"), "warnings": sum(1 for f in findings if f["severity"] == "warning")},
        "findings": findings,
    }


GITIGNORE_TEMPLATES = {
    "node": ["node_modules/", ".next/", ".turbo/", "dist/", "build/", ".env", "*.log"],
    "python": [".venv/", "__pycache__/", "*.pyc", ".env", "dist/", "*.log"],
}


def make_gitignore(stack: str) -> str:
    entries = GITIGNORE_TEMPLATES.get(stack, GITIGNORE_TEMPLATES["node"])
    if stack == "both":
        entries = GITIGNORE_TEMPLATES["node"] + GITIGNORE_TEMPLATES["python"]
    return "# Generated by CrystalCastleX /api/gitignore\n" + "\n".join(entries) + "\n"


def docs_polish(text: str) -> dict:
    polished = re.sub(r"[ \t]+$", "", text, flags=re.MULTILINE)
    polished = re.sub(r"\n(#{1,6}\s)", r"\n\n\1", polished)
    changes = {
        "trailing_whitespace_removed": len(re.findall(r"[ \t]+$", text, flags=re.MULTILINE)),
        "blank_lines_before_headings_added": len(re.findall(r"\n#{1,6}\s", polished)),
    }
    return {"original_chars": len(text), "polished_chars": len(polished), "changes": changes, "polished": polished}


# ---------------------------------------------------------------------------
# Meta / Health / C0 gate
# ---------------------------------------------------------------------------
@app.get("/", tags=["Meta"])
def root():
    return {"app": APP_NAME, "version": APP_VERSION, "docs": "/api/docs", "redoc": "/api/redoc", "health": "/api/health", "db": "/api/db/status"}


@app.get("/api/health", tags=["Health"])
def health():
    db_status = persistence.get_status()
    return {
        "status": "ok",
        "app": APP_NAME,
        "version": APP_VERSION,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "environment": os.getenv("NODE_ENV", "development"),
        "checks": {
            "api": "ok",
            "c0_gate": "available",
            "database": db_status["mode"],
            "vector": f"pgvector dim={db_status['vector_dim']}" if db_status["mode"] == "postgres-pgvector" else "standby (memory fallback)",
            "supabase_cloud_configured": db_status["supabase_cloud_configured"],
            "rag": "online" if db_status["mode"] == "postgres-pgvector" else "standby (memory fallback)",
        },
    }


@app.get("/api/c0", tags=["C0"])
def c0_gate(x_c0_gate: Optional[str] = Header(None, alias="X-C0-Gate")):
    token = os.getenv("C0_GATE_TOKEN") or os.getenv("X_API_KEY") or "local-dev-key"
    if not x_c0_gate or x_c0_gate != token:
        raise HTTPException(status_code=401, detail={"error": "missing or invalid X-C0-Gate token", "expected_env": "C0_GATE_TOKEN"})
    return {"gate": "C0 Primary Gate", "status": "passed", "engine": "C2 Python Engine", "orchestration": "agentic", "allowed_groups": list(FEATURE_GROUPS.keys())}


@app.get("/api/version", tags=["DevOps"])
def version():
    return {"version": APP_VERSION, "codename": "Balanced Edition", "started_at": STARTED_AT}


# ---------------------------------------------------------------------------
# Knowledge / Features / PKB / DB
# ---------------------------------------------------------------------------
@app.get("/api/feat", tags=["Knowledge"])
def features():
    flat = [f for items in FEATURE_GROUPS.values() for f in items]
    return {"count": len(flat), "groups": FEATURE_GROUPS, "features": flat}


@app.get("/api/db/status", tags=["Supabase"])
def db_status():
    return persistence.get_status()


@app.get("/api/pkb", tags=["Obsidian", "Supabase"])
def pkb_status():
    db_status = persistence.get_status()
    return {
        "status": "online" if db_status["mode"] == "postgres-pgvector" else "standby",
        "sync_enabled": bool(os.getenv("OBSIDIAN_VAULT_PATH")),
        "obsidian_vault": os.getenv("OBSIDIAN_VAULT_PATH") or "not-set",
        "supabase_configured": db_status["supabase_cloud_configured"],
        "database": db_status,
        "rag_pipeline": "pgvector search active" if db_status["mode"] == "postgres-pgvector" else "memory fallback; set DATABASE_URL or Supabase keys",
    }


@app.get("/api/auth/status", tags=["Auth"])
def auth_status():
    return {"providers": {"supabase": {"configured": persistence.get_status()["supabase_cloud_configured"]}, "anonymous_local": True}}


# ---------------------------------------------------------------------------
# Conversation / Rooms (persisted)
# ---------------------------------------------------------------------------
@app.get("/api/rooms", tags=["Rooms"])
def list_rooms():
    return {"count": len(persistence.list_rooms()), "rooms": persistence.list_rooms(), "backend": persistence.get_status()["mode"]}


@app.post("/api/rooms", tags=["Rooms"], status_code=201)
def create_room(payload: RoomCreate):
    return persistence.create_room(payload.name, payload.topic)


# ---------------------------------------------------------------------------
# Evidence 5 parts (persisted)
# ---------------------------------------------------------------------------
@app.get("/api/evidence", tags=["Evidence"])
def evidence_index():
    records = persistence.list_evidence()
    return {"parts": EVIDENCE_PARTS, "record_count": len(records), "records": records, "backend": persistence.get_status()["mode"]}


@app.post("/api/evidence", tags=["Evidence"], status_code=201)
def add_evidence(payload: EvidenceCreate):
    return persistence.add_evidence(payload.content, payload.source, payload.credibility)


# ---------------------------------------------------------------------------
# RAG over pgvector
# ---------------------------------------------------------------------------
@app.post("/api/rag/ingest", tags=["Obsidian", "Supabase"])
def rag_ingest(payload: RagIngest):
    stored = persistence.ingest_document(payload.title, payload.content, payload.source, payload.metadata)
    return {"stored": True, **stored}


@app.post("/api/rag/search", tags=["Obsidian", "Supabase"])
def rag_search(payload: RagSearch):
    db_status = persistence.get_status()
    results = persistence.search_documents(payload.query, payload.top_k)
    return {
        "query": payload.query,
        "engine": db_status["embedding_engine"],
        "backend": db_status["mode"],
        "count": len(results),
        "results": results,
    }


# ---------------------------------------------------------------------------
# Helping components
# ---------------------------------------------------------------------------
@app.post("/api/shrink", tags=["Helping"])
def shrink(payload: ShrinkRequest):
    result = shrink_text(payload.text, payload.max_sentences, payload.mode)
    result["helper"] = "shrink"
    return result


@app.post("/api/helping/{task}", tags=["Helping"])
def helping(task: Literal["shrink", "refine", "code_check", "docs_polish", "gitignore_gen", "eslint_scan"], payload: HelpingRequest):
    if task == "shrink":
        if not payload.text:
            raise HTTPException(400, detail="text is required for shrink")
        return {"helper": task, **shrink_text(payload.text, payload.max_sentences, "extract")}
    if task == "code_check":
        if not payload.code:
            raise HTTPException(400, detail="code is required for code_check")
        return {"helper": task, **code_check(payload.code)}
    if task == "docs_polish":
        if not payload.text:
            raise HTTPException(400, detail="text is required for docs_polish")
        return {"helper": task, **docs_polish(payload.text)}
    if task == "gitignore_gen":
        return {"helper": task, "filename": ".gitignore", "content": make_gitignore(payload.stack)}
    if task == "eslint_scan":
        if not payload.code:
            raise HTTPException(400, detail="code is required for eslint_scan")
        return {"helper": task, **eslint_scan(payload.code)}
    if task == "refine":
        if not payload.text:
            raise HTTPException(400, detail="text is required for refine")
        return {"helper": task, "mode": "self-improve", **docs_polish(payload.text)}
    raise HTTPException(400, detail=f"unknown task {task}")


@app.get("/api/gitignore", tags=["Helping"])
def gitignore(stack: Literal["node", "python", "both"] = Query("node")):
    return {"filename": ".gitignore", "stack": stack, "content": make_gitignore(stack)}


@app.post("/api/eslint", tags=["Helping"])
def eslint(payload: EslintRequest):
    return eslint_scan(payload.code)


# ---------------------------------------------------------------------------
# Docs auto-fix comparison
# ---------------------------------------------------------------------------
@app.get("/api/docs-fix", tags=["Docs"])
def docs_fix():
    old_features = ["health", "c0"]
    new_flat = [f for items in FEATURE_GROUPS.values() for f in items]
    added = [f for f in new_flat if f not in old_features]
    return {
        "old_version": "v1.5.0",
        "new_version": APP_VERSION,
        "endpoints_old": 2,
        "endpoints_new": 15,
        "features_old": len(old_features),
        "features_new": len(new_flat),
        "added_features": added,
        "summary": "docs catalog aligned with current API; Swagger at /api/docs, ReDoc at /api/redoc",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=False)
