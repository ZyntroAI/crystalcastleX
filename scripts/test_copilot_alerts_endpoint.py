from __future__ import annotations

import hashlib
import hmac
import json

import pytest
from fastapi.testclient import TestClient

import webhook_receiver as receiver_mod

SECRET = "endpoint-test-secret"
NOW_EPOCH = 1_700_000_000


def _sign(raw_body: bytes, timestamp: int, secret: str = SECRET) -> tuple[str, str]:
    ts_header = str(timestamp)
    signing_input = ts_header.encode("ascii") + b"." + raw_body
    digest = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).hexdigest()
    return ts_header, f"sha256={digest}"


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("COPILOT_ALERT_WEBHOOK_SECRET", SECRET)
    monkeypatch.setattr(receiver_mod.time, "time", lambda: float(NOW_EPOCH))
    return TestClient(receiver_mod.app)


def test_endpoint_accepts_valid_webhook_with_202(client: TestClient) -> None:
    payload = {"text": "alert", "days": 28, "redacted": True}
    raw_body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    ts_header, sig_header = _sign(raw_body, timestamp=NOW_EPOCH - 10)

    response = client.post(
        "/webhooks/copilot-alerts",
        content=raw_body,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "X-Copilot-Timestamp": ts_header,
            "X-Copilot-Signature-256": sig_header,
        },
    )

    assert response.status_code == 202
    assert response.json() == {"accepted": True, "redacted": True}


@pytest.mark.parametrize(
    ("body_override", "ts_offset", "tamper_sig", "expected_detail"),
    [
        (None, -301, False, "timestamp is outside allowed window"),
        (b'{"text":"tampered","days":28}', -10, False, "Invalid webhook HMAC signature"),
        (None, -10, True, "Invalid webhook HMAC signature"),
    ],
)
def test_endpoint_rejects_invalid_webhook_with_401(
    client: TestClient,
    body_override: bytes | None,
    ts_offset: int,
    tamper_sig: bool,
    expected_detail: str,
) -> None:
    signed_body = b'{"text":"original","days":28}'
    ts_header, sig_header = _sign(signed_body, timestamp=NOW_EPOCH + ts_offset)

    if tamper_sig:
        sig_header = "sha256=" + ("0" * 64)

    request_body = body_override if body_override is not None else signed_body

    response = client.post(
        "/webhooks/copilot-alerts",
        content=request_body,
        headers={
            "Content-Type": "application/json; charset=utf-8",
            "X-Copilot-Timestamp": ts_header,
            "X-Copilot-Signature-256": sig_header,
        },
    )

    assert response.status_code == 401
    assert expected_detail in response.json()["detail"]
@pytest.fixture(autouse=True)
def reset_replay_store(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(receiver_mod, "replay_store", receiver_mod.InMemoryReplayStore())


def test_endpoint_rejects_replay_with_same_payload_and_timestamp(client: TestClient) -> None:
    payload = {"text": "alert", "days": 28, "redacted": True}
    raw_body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    ts_header, sig_header = _sign(raw_body, timestamp=NOW_EPOCH - 10)
    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "X-Copilot-Timestamp": ts_header,
        "X-Copilot-Signature-256": sig_header,
    }

    first = client.post("/webhooks/copilot-alerts", content=raw_body, headers=headers)
    second = client.post("/webhooks/copilot-alerts", content=raw_body, headers=headers)

    assert first.status_code == 202
    assert second.status_code == 409
    assert "Duplicate webhook payload and timestamp" in second.json()["detail"]
