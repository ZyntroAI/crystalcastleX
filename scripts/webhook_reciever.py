from __future__ import annotations

import hashlib
import json
import os
import threading
import time
from typing import Any, Protocol

from fastapi import FastAPI, Header, HTTPException, Request, status

from webhook_verifier import WebhookVerificationError, verify_copilot_webhook


class ReplayStore(Protocol):
    def seen_or_record(self, key: str, ttl_seconds: int, now_epoch: int) -> bool:
        """Return True if key was already seen within TTL, otherwise record it."""
        ...


class InMemoryReplayStore:
    def __init__(self) -> None:
        self._entries: dict[str, int] = {}
        self._lock = threading.Lock()

    def seen_or_record(self, key: str, ttl_seconds: int, now_epoch: int) -> bool:
        expires_at = now_epoch + ttl_seconds
        with self._lock:
            expired = [k for k, exp in self._entries.items() if exp <= now_epoch]
            for k in expired:
                del self._entries[k]

            if key in self._entries:
                return True

            self._entries[key] = expires_at
            return False


app = FastAPI()
replay_store: ReplayStore = InMemoryReplayStore()


def _build_replay_key(timestamp_header: str, raw_body: bytes) -> str:
    body_hash = hashlib.sha256(raw_body).hexdigest()
    return f"{timestamp_header.strip()}:{body_hash}"


@app.post("/webhooks/copilot-alerts", status_code=status.HTTP_202_ACCEPTED)
async def receive_copilot_alert(
    request: Request,
    x_copilot_timestamp: str | None = Header(default=None),
    x_copilot_signature_256: str | None = Header(default=None),
) -> dict[str, Any]:
    secret = os.environ.get("COPILOT_ALERT_WEBHOOK_SECRET", "").strip()
    raw_body = await request.body()
    max_age_seconds = 300
    now_epoch = int(time.time())

    try:
        verify_copilot_webhook(
            raw_body=raw_body,
            secret=secret,
            timestamp_header=x_copilot_timestamp,
            signature_header=x_copilot_signature_256,
            max_age_seconds=max_age_seconds,
            now_epoch=now_epoch,
        )
    except WebhookVerificationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    assert x_copilot_timestamp is not None
    replay_key = _build_replay_key(x_copilot_timestamp, raw_body)
    if replay_store.seen_or_record(replay_key, ttl_seconds=max_age_seconds, now_epoch=now_epoch):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Duplicate webhook payload and timestamp detected.",
        )

    payload = json.loads(raw_body.decode("utf-8"))
    return {"accepted": True, "redacted": bool(payload.get("redacted", False))}
