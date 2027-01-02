from __future__ import annotations

import hashlib
import hmac
import json

import pytest

from webhook_verifier import (
    WebhookVerificationError,
    verify_copilot_webhook,
)

SECRET = "super-secret-key-for-tests"
NOW_EPOCH = 1_700_000_000


def _sign(raw_body: bytes, timestamp: int, secret: str = SECRET) -> tuple[str, str]:
    ts_header = str(timestamp)
    signing_input = ts_header.encode("ascii") + b"." + raw_body
    digest = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).hexdigest()
    return ts_header, f"sha256={digest}"


def test_verify_copilot_webhook_accepts_valid_signature() -> None:
    raw_body = json.dumps(
        {"text": "alert", "days": 28, "redacted": True},
        separators=(",", ":"),
    ).encode("utf-8")
    ts_header, sig_header = _sign(raw_body, timestamp=NOW_EPOCH - 30)

    verify_copilot_webhook(
        raw_body=raw_body,
        secret=SECRET,
        timestamp_header=ts_header,
        signature_header=sig_header,
        max_age_seconds=300,
        now_epoch=NOW_EPOCH,
    )


def test_verify_copilot_webhook_rejects_expired_timestamp() -> None:
    raw_body = b'{"text":"expired"}'
    expired_ts = NOW_EPOCH - 301
    ts_header, sig_header = _sign(raw_body, timestamp=expired_ts)

    with pytest.raises(WebhookVerificationError, match="timestamp is outside allowed window"):
        verify_copilot_webhook(
            raw_body=raw_body,
            secret=SECRET,
            timestamp_header=ts_header,
            signature_header=sig_header,
            max_age_seconds=300,
            now_epoch=NOW_EPOCH,
        )


def test_verify_copilot_webhook_rejects_tampered_payload() -> None:
    original_body = b'{"text":"original","days":28}'
    tampered_body = b'{"text":"tampered","days":28}'
    ts_header, sig_header = _sign(original_body, timestamp=NOW_EPOCH)

    with pytest.raises(WebhookVerificationError, match="Invalid webhook HMAC signature"):
        verify_copilot_webhook(
            raw_body=tampered_body,
            secret=SECRET,
            timestamp_header=ts_header,
            signature_header=sig_header,
            max_age_seconds=300,
            now_epoch=NOW_EPOCH,
        )


@pytest.mark.parametrize(
    ("timestamp_header", "signature_header", "secret", "match"),
    [
        (None, "sha256=abc", SECRET, "Missing timestamp or signature header"),
        ("not-a-number", "sha256=abc", SECRET, "Invalid X-Copilot-Timestamp header"),
        ("1700000000", "md5=abc", SECRET, "Malformed X-Copilot-Signature-256 header"),
        ("1700000000", "sha256=abc", "", "Webhook secret is not configured"),
    ],
)
def test_verify_copilot_webhook_rejects_malformed_inputs(
    timestamp_header: str | None,
    signature_header: str | None,
    secret: str,
    match: str,
) -> None:
    with pytest.raises(WebhookVerificationError, match=match):
        verify_copilot_webhook(
            raw_body=b'{"text":"alert"}',
            secret=secret,
            timestamp_header=timestamp_header,
            signature_header=signature_header,
            max_age_seconds=300,
            now_epoch=NOW_EPOCH,
        )
