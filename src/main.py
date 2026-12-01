"""CrystalCastleX FastAPI backend — v2.8.0 Balanced Edition.

Run from repository root:
    uvicorn main:app --host 0.0.0.0 --port 8000 --reload
or:
    python main.py

Docs:
    Swagger UI : GET /api/docs
    ReDoc      : GET /api/redoc
    Health     : GET /api/health

Tags follow the README OpenAPI tags:
Health, C0, Auth, Upload, Rooms, Evidence, Helping, Obsidian, Supabase, Vercel, DevOps, Docs
"""

from __future__ import annotations

import os
import re
import uuid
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

APP_NAME = "CrystalCastleX"
APP_VERSION = "2.8.0"
STARTED_AT = datetime.now(timezone.utc).isoformat()

app = FastAPI(
    title="CrystalCastleX API",
    summary="Runner AI powered by ZyntroAI — PKB + RAG + Multi-Room + Evidence + Helping Components",
    version=APP_VERSION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Feature catalog (from README "27 Features" table)
# ---------------------------------------------------------------------------
FEATURE_GROUPS: dict[str, list[str]] = {
    "Core": [
        "C0 Primary Gate",
        "C2 Python Engine",
        "Agentic Orchestration",
        "Webhook Admin",
        "Security Bundle",
    ],
    "Knowledge": [
        "PKB Sync",
        "RAG Retrieval",
        "Obsidian Linking",
        "Vector Search",
        "Docs Auto-Fix",
    ],
    "Conversation": [
        "Multi-Room Management",
        "Room Context Isolation",
        "Session History",
    ],
    "Evidence": [
        "Source Tracking",
        "Verification Log",
        "Credibility Score",
        "Version Traceability",
        "Citation",
    ],
    "Helping": [
        "Shrink / Text Summarize",
        "Self-Improve / Refine",
        "Code Check",
        "Docs Polish",
        "Gitignore Gen",
        "ESLint Scan",
    ],
    "DevOps": [
        "CI/CD Integration",
        "Health Check",
        "Version Endpoint",
        "Auto-Deploy",
        "Requirements Lock",
    ],
}

EVIDENCE_PARTS = [
    {
        "key": "source_tracking",
        "name": "บันทึกแหล่งที่มา / Source Tracking",
        "purpose": "record every source URL, note id or document behind an answer",
    },
    {
        "key": "verification_log",
        "name": "บันทึกการตรวจสอบ / Verification Log",
        "purpose": "append who/when verified a claim and the check performed",
    },
    {
        "key": "credibility_score",
        "name": "ระดับความน่าเชื่อถือ / Credibility Score",
        "purpose": "0..1 score based on source type and corroboration",
    },
    {
        "key": "version_traceability",
        "name": "ร่องรอยเวอร์ชัน / Version Traceability",
        "purpose": "link record to knowledge-base file version and update time",
    },
    {
        "key": "citation",
        "name": "อ้างอิง / Citation",
        "purpose": "machine-readable citation block attached to each evidence record",
    },
]


# ---------------------------------------------------------------------------
# In-memory stores (swap for Supabase/PGVector when keys are configured)
# ---------------------------------------------------------------------------
def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


rooms: list[dict] = [
    {
        "id": "room-general",
        "name": "general",
        "topic": "รวมคำถามเกี่ยวกับระบบหลักฐานและคลังความรู้",
        "created_at": _now(),
        "isolated_context": True,
        "messages": 0,
    },
    {
        "id": "room-dev",
        "name": "dev-support",
        "topic": "ช่วยเหลือโค้ด, review และเอกสารโปรเจกต์",
        "created_at": _now(),
        "isolated_context": True,
        "messages": 0,
    },
]

evidence_records: list[dict] = []


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------
class ShrinkRequest(BaseModel):
    text: str = Field(..., description="Raw text to condense")
    max_sentences: int = Field(3, ge=1, le=20)
    mode: Literal["extract", "truncate"] = "extract"


class HelpingRequest(BaseModel):
    text: Optional[str] = None
    code: Optional[str] = None
    stack: Literal["node", "python", "both", "generic"] = "generic"
    max_sentences: int = Field(3, ge=1, le=20)


class EslintRequest(BaseModel):
    code: str = Field(..., description="JavaScript/TypeScript source to scan")


class RoomCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=60)
    topic: Optional[str] = None


class EvidenceCreate(BaseModel):
    content: str
    source: str
    credibility: float = Field(0.5, ge=0.0, le=1.0)


# ---------------------------------------------------------------------------
# Helpers (offline, no external LLM required)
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
            issues.append(
                {"line": no, "rule": "max-len", "severity": "warning", "message": "line longer than 120 characters"}
            )
        for needle, rule, severity in DANGEROUS_PATTERNS:
            if needle in line:
                issues.append(
                    {"line": no, "rule": rule, "severity": severity, "message": f"{needle} usage detected"}
                )
        if re.search(r"\b(TODO|FIXME|XXX|HACK)\b", line):
            issues.append(
                {"line": no, "rule": "no-fixme", "severity": "warning", "message": "unresolved marker in code"}
            )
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
        "summary": {
            "errors": sum(1 for f in findings if f["severity"] == "error"),
            "warnings": sum(1 for f in findings if f["severity"] == "warning"),
        },
        "findings": findings,
    }


GITIGNORE_TEMPLATES = {
    "node": [
        "node_modules/",
        ".next/",
        ".turbo/",
        "dist/",
        "build/",
        ".env",
        "*.log",
    ],
    "python": [
        ".venv/",
        "__pycache__/",
        "*.pyc",
        ".env",
        "dist/",
        "*.log",
    ],
    "both": [],
}


def make_gitignore(stack: str) -> str:
    if stack == "both":
        entries = GITIGNORE_TEMPLATES["node"] + GITIGNORE_TEMPLATES["python"]
    else:
        entries = GITIGNORE_TEMPLATES.get(stack, GITIGNORE_TEMPLATES["generic"] if "generic" in GITIGNORE_TEMPLATES else GITIGNORE_TEMPLATES["node"])
    return "# Generated by CrystalCastleX /api/gitignore\n" + "\n".join(entries) + "\n"


def docs_polish(text: str) -> dict:
    polished = re.sub(r"[ \t]+$", "", text, flags=re.MULTILINE)
    polished = re.sub(r"\n(#{1,6}\s)", r"\n\n\1", polished)
    changes = {
        "trailing_whitespace_removed": len(re.findall(r"[ \t]+$", text, flags=re.MULTILINE)),
        "blank_lines_before_headings_added": len(re.findall(r"\n#{1,6}\s", polished)),
    }
    return {
        "original_chars": len(text),
        "polished_chars": len(polished),
        "changes": changes,
        "polished": polished,
    }


# ---------------------------------------------------------------------------
# Meta / Health / C0 gate
# ---------------------------------------------------------------------------
@app.get("/", tags=["Meta"])
def root():
    return {
        "app": APP_NAME,
        "version": APP_VERSION,
        "docs": "/api/docs",
        "redoc": "/api/redoc",
        "health": "/api/health",
    }


@app.get("/api/health", tags=["Health"])
def health(x_c0_gate: Optional[str] = Header(None, alias="X-C0-Gate")):
    supabase_configured = bool(os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("NEXT_PUBLIC_SUPABASE_URL"))
    return {
        "status": "ok",
        "app": APP_NAME,
        "version": APP_VERSION,
        "timestamp": _now(),
        "environment": os.getenv("NODE_ENV", "development"),
        "checks": {
            "api": "ok",
            "c0_gate": "available",
            "supabase": "configured" if supabase_configured else "not-configured",
            "vector_store": "pgvector-ready (needs Supabase connection)",
            "rag": "disabled until OPENAI_API_KEY / embedding endpoint is set",
        },
    }


@app.get("/api/c0", tags=["C0"])
def c0_gate(x_c0_gate: Optional[str] = Header(None, alias="X-C0-Gate")):
    token = os.getenv("C0_GATE_TOKEN") or os.getenv("X_API_KEY") or "local-dev-key"
    if not x_c0_gate or x_c0_gate != token:
        raise HTTPException(
            status_code=401,
            detail={"error": "missing or invalid X-C0-Gate token", "expected_env": "C0_GATE_TOKEN"},
        )
    return {
        "gate": "C0 Primary Gate",
        "status": "passed",
        "engine": "C2 Python Engine",
        "orchestration": "agentic",
        "allowed_groups": list(FEATURE_GROUPS.keys()),
        "timestamp": _now(),
    }


@app.get("/api/version", tags=["DevOps"])
def version(x_version: Optional[str] = Header(None, alias="X-Version")):
    return {
        "version": APP_VERSION,
        "codename": "Balanced Edition",
        "started_at": STARTED_AT,
        "python": os.getenv("PYTHON_VERSION", "3.14+"),
        "gate_header_received": bool(x_version),
    }


# ---------------------------------------------------------------------------
# Knowledge / Features / PKB
# ---------------------------------------------------------------------------
@app.get("/api/feat", tags=["Knowledge"])
def features(x_feat: Optional[str] = Header(None, alias="X-Feat")):
    flat = [f for items in FEATURE_GROUPS.values() for f in items]
    return {"count": len(flat), "groups": FEATURE_GROUPS, "features": flat}


@app.get("/api/pkb", tags=["Obsidian", "Supabase"])
def pkb_status(x_version: Optional[str] = Header(None, alias="X-Version")):
    vault = os.getenv("OBSIDIAN_VAULT_PATH")
    return {
        "status": "mock-ready",
        "sync_enabled": bool(vault),
        "obsidian_vault": vault or "not-set (set OBSIDIAN_VAULT_PATH to enable sync)",
        "supabase_configured": bool(os.getenv("NEXT_PUBLIC_SUPABASE_URL")),
        "rag_pipeline": "standby — requires embedding model + PGVector connection",
        "counts": {"notes_indexed": 0, "vectors_stored": 0, "last_sync": None},
    }


@app.get("/api/auth/status", tags=["Auth"])
def auth_status():
    return {
        "providers": {
            "supabase": {
                "configured": bool(os.getenv("NEXT_PUBLIC_SUPABASE_URL")),
                "url_set": bool(os.getenv("NEXT_PUBLIC_SUPABASE_URL")),
            },
            "anonymous_local": True,
        },
        "message": "local development mode; set SUPABASE keys to enable real auth",
    }


# ---------------------------------------------------------------------------
# Conversation / Rooms
# ---------------------------------------------------------------------------
@app.get("/api/rooms", tags=["Rooms"])
def list_rooms(x_version: Optional[str] = Header(None, alias="X-Version")):
    return {"count": len(rooms), "rooms": rooms}


@app.post("/api/rooms", tags=["Rooms"], status_code=201)
def create_room(payload: RoomCreate):
    room = {
        "id": f"room-{uuid.uuid4().hex[:8]}",
        "name": payload.name,
        "topic": payload.topic,
        "created_at": _now(),
        "isolated_context": True,
        "messages": 0,
    }
    rooms.append(room)
    return room


# ---------------------------------------------------------------------------
# Evidence (5 parts)
# ---------------------------------------------------------------------------
@app.get("/api/evidence", tags=["Evidence"])
def evidence_index(x_version: Optional[str] = Header(None, alias="X-Version")):
    return {"parts": EVIDENCE_PARTS, "record_count": len(evidence_records), "records": evidence_records}


@app.post("/api/evidence", tags=["Evidence"], status_code=201)
def add_evidence(payload: EvidenceCreate):
    record = {
        "id": f"ev-{uuid.uuid4().hex[:10]}",
        "content": payload.content,
        "source": payload.source,
        "credibility": payload.credibility,
        "version": "v1",
        "verified": False,
        "created_at": _now(),
        "citation": f"[{payload.source}] {payload.content[:80]}",
    }
    evidence_records.append(record)
    return record


# ---------------------------------------------------------------------------
# Helping components
# ---------------------------------------------------------------------------
@app.post("/api/shrink", tags=["Helping"])
def shrink(payload: ShrinkRequest):
    result = shrink_text(payload.text, payload.max_sentences, payload.mode)
    result["helper"] = "shrink"
    return result


@app.post("/api/helping/{task}", tags=["Helping"])
def helping(task: Literal["shrink", "refine", "code_check", "docs_polish", "gitignore_gen", "eslint_scan"],
            payload: HelpingRequest,
            x_helping: Optional[str] = Header(None, alias="X-Helping")):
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
        polished = docs_polish(payload.text)
        return {"helper": task, "mode": "self-improve", **polished}
    raise HTTPException(400, detail=f"unknown task {task}")


@app.get("/api/gitignore", tags=["Helping"])
def gitignore(stack: Literal["node", "python", "both"] = Query("node")):
    return {"filename": ".gitignore", "stack": stack, "content": make_gitignore(stack)}


@app.post("/api/eslint", tags=["Helping"])
def eslint(payload: EslintRequest, x_eslint: Optional[str] = Header(None, alias="X-ESLint")):
    return eslint_scan(payload.code)


# ---------------------------------------------------------------------------
# Docs auto-fix comparison
# ---------------------------------------------------------------------------
@app.get("/api/docs-fix", tags=["Docs"])
def docs_fix(x_docs: Optional[str] = Header(None, alias="X-Docs")):
    old_features = ["health", "c0"]
    new_flat = [f for items in FEATURE_GROUPS.values() for f in items]
    added = [f for f in new_flat if f not in old_features]
    return {
        "old_version": "v1.5.0",
        "new_version": APP_VERSION,
        "endpoints_old": 2,
        "endpoints_new": 13,
        "features_old": len(old_features),
        "features_new": len(new_flat),
        "added_features": added,
        "summary": "docs catalog aligned with current API; Swagger at /api/docs, ReDoc at /api/redoc",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=False)
