from __future__ import annotations

import asyncio
from typing import Any

import pytest
from fastapi.testclient import TestClient

import webhook_receiver as receiver_mod


class FakeRedisPingClient:
    def __init__(
        self,
        *,
        result: Any = True,
        exc: BaseException | None = None,
        delay_seconds: float = 0.0,
    ) -> None:
        self._result = result
        self._exc = exc
        self._delay_seconds = delay_seconds
        self.ping_calls = 0

    async def ping(self) -> Any:
        self.ping_calls += 1
        if self._delay_seconds > 0:
            await asyncio.sleep(self._delay_seconds)
        if self._exc is not None:
            raise self._exc
        return self._result


@pytest.fixture
def client() -> TestClient:
    # Clear app.state.redis before each test so state never leaks across cases.
    if hasattr(receiver_mod.app.state, "redis"):
        delattr(receiver_mod.app.state, "redis")
    return TestClient(receiver_mod.app)


def test_health_redis_returns_200_when_ping_succeeds(client: TestClient) -> None:
    fake_redis = FakeRedisPingClient(result=True)
    client.app.state.redis = fake_redis

    response = client.get("/health/redis")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "redis": "up"}
    assert fake_redis.ping_calls == 1


@pytest.mark.parametrize(
    ("redis_client", "expected_reason"),
    [
        (None, "not_configured"),
        (FakeRedisPingClient(result=False), "bad_pong"),
        (FakeRedisPingClient(exc=ConnectionError("redis down")), "unreachable"),
    ],
)
def test_health_redis_returns_503_for_unhealthy_states(
    client: TestClient,
    redis_client: FakeRedisPingClient | None,
    expected_reason: str,
) -> None:
    if redis_client is not None:
        client.app.state.redis = redis_client

    response = client.get("/health/redis")

    assert response.status_code == 503
    assert response.json() == {"status": "unhealthy", "redis": expected_reason}


def test_health_redis_returns_503_on_timeout(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    slow_redis = FakeRedisPingClient(result=True, delay_seconds=1.0)
    client.app.state.redis = slow_redis

    original_wait_for = asyncio.wait_for

    async def fast_timeout(coro: Any, timeout: float) -> Any:
        del timeout
        return await original_wait_for(coro, timeout=0.01)

    monkeypatch.setattr(receiver_mod.asyncio, "wait_for", fast_timeout)

    response = client.get("/health/redis")

    assert response.status_code == 503
    assert response.json() == {"status": "unhealthy", "redis": "unreachable"}
