import asyncio
import os
import time
from typing import Any, Literal

import httpx
from fastapi import APIRouter, Query, Response
from pydantic import BaseModel

router = APIRouter(prefix="/api", tags=["board"])

GITHUB_API_BASE = "https://api.github.com"
DEFAULT_OWNER = os.getenv("GITHUB_PR_OWNER", "1napz")
DEFAULT_REPO = os.getenv("GITHUB_PR_REPO", "crystalcastle")
DEFAULT_PR = int(os.getenv("GITHUB_PR_NUMBER", "42"))
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "").strip()

TTL_SECONDS = 30.0
STALE_MAX_AGE_SECONDS = 300.0


class PRStatusResponse(BaseModel):
    repo: str
    pr: int
    state: Literal["open", "closed", "merged", "unknown"]
    draft: bool = False
    title: str = ""
    updated_at: str | None = None
    etag: str | None = None
    cached: bool = False
    stale: bool = False
    rate_limit_remaining: str | None = None
    error: str | None = None


class _CacheEntry:
    def __init__(self) -> None:
        self.payload: dict[str, Any] | None = None
        self.etag: str | None = None
        self.fetched_at: float = 0.0
        self.lock = asyncio.Lock()


_CACHE: dict[str, _CacheEntry] = {}


def _get_entry(key: str) -> _CacheEntry:
    entry = _CACHE.get(key)
    if entry is None:
        entry = _CacheEntry()
        _CACHE[key] = entry
    return entry


def _build_headers(etag: str | None) -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "CrystalCastleX-BoardFlow/1.0",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    if etag:
        headers["If-None-Match"] = etag
    return headers


@router.get("/pr-status", response_model=PRStatusResponse)
async def get_pr_status(
    response: Response,
    pr: int = Query(default=DEFAULT_PR, ge=1),
    owner: str = Query(default=DEFAULT_OWNER, min_length=1),
    repo: str = Query(default=DEFAULT_REPO, min_length=1),
) -> PRStatusResponse:
    cache_key = f"{owner}/{repo}#{pr}"
    entry = _get_entry(cache_key)
    now = time.monotonic()

    response.headers["Cache-Control"] = "no-store"

    # 1. คืน cache สดภายใน TTL ทันที
    if entry.payload is not None and (now - entry.fetched_at) < TTL_SECONDS:
        return PRStatusResponse(**{**entry.payload, "cached": True, "stale": False})

    async with entry.lock:
        now = time.monotonic()
        if entry.payload is not None and (now - entry.fetched_at) < TTL_SECONDS:
            return PRStatusResponse(**{**entry.payload, "cached": True, "stale": False})

        url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/pulls/{pr}"
        headers = _build_headers(entry.etag)

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                gh_resp = await client.get(url, headers=headers)

            remaining = gh_resp.headers.get("x-ratelimit-remaining")
            new_etag = gh_resp.headers.get("etag") or entry.etag

            # 2. 304 Not Modified -> ต่ออายุ cache เดิม
            if gh_resp.status_code == 304 and entry.payload is not None:
                entry.fetched_at = time.monotonic()
                entry.etag = new_etag
                refreshed = {
                    **entry.payload,
                    "etag": entry.etag,
                    "rate_limit_remaining": remaining,
                    "cached": True,
                    "stale": False,
                    "error": None,
                }
                entry.payload = refreshed
                return PRStatusResponse(**refreshed)

            gh_resp.raise_for_status()
            data = gh_resp.json()

            merged = bool(data.get("merged"))
            raw_state = str(data.get("state") or "unknown").lower()
            state: Literal["open", "closed", "merged", "unknown"]
            if merged:
                state = "merged"
            elif raw_state in {"open", "closed"}:
                state = raw_state  # type: ignore[assignment]
            else:
                state = "unknown"

            payload: dict[str, Any] = {
                "repo": f"{owner}/{repo}",
                "pr": pr,
                "state": state,
                "draft": bool(data.get("draft", False)),
                "title": str(data.get("title") or ""),
                "updated_at": data.get("updated_at"),
                "etag": new_etag,
                "rate_limit_remaining": remaining,
                "error": None,
            }

            entry.payload = payload
            entry.etag = new_etag
            entry.fetched_at = time.monotonic()

            return PRStatusResponse(**{**payload, "cached": False, "stale": False})

        except Exception as exc:
            # 3. Stale-while-error fallback หากยังมี cache เก่า
            if entry.payload is not None and (time.monotonic() - entry.fetched_at) <= STALE_MAX_AGE_SECONDS:
                return PRStatusResponse(
                    **{
                        **entry.payload,
                        "cached": True,
                        "stale": True,
                        "error": str(exc)[:200],
                    }
                )

            return PRStatusResponse(
                repo=f"{owner}/{repo}",
                pr=pr,
                state=entry.payload["state"] if entry.payload else "unknown",
                etag=entry.etag,
                cached=False,
                stale=True,
                error=str(exc)[:200],
            )
