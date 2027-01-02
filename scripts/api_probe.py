#!/usr/bin/env python3
"""ทดสอบ HTTP endpoint พร้อม latency และ header/status check"""
from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request
from time import perf_counter


def test_api(
    url: str,
    method: str = "GET",
    data: dict | None = None,
    timeout: float = 30.0,
    extra_headers: dict[str, str] | None = None,
) -> int:
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if extra_headers:
        headers.update(extra_headers)
    payload = json.dumps(data).encode("utf-8") if data is not None else None

    start = perf_counter()
    try:
        req = urllib.request.Request(url, data=payload, headers=headers, method=method.upper())
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            latency_ms = (perf_counter() - start) * 1000
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                body = json.dumps(json.loads(raw), ensure_ascii=False, indent=2)
            except json.JSONDecodeError:
                body = raw
            cache_ctl = resp.headers.get("Cache-Control", "-")
            print(f"✅ {resp.status} | ⏱️ {latency_ms:.1f}ms | Cache-Control: {cache_ctl}")
            print(body[:1000])
            return resp.status
    except urllib.error.HTTPError as exc:
        latency_ms = (perf_counter() - start) * 1000
        err_body = exc.read().decode("utf-8", errors="replace")
        print(f"❌ {exc.code} {exc.reason} | ⏱️ {latency_ms:.1f}ms")
        print(err_body[:1000])
        return exc.code
    except Exception as exc:
        print(f"❌ {type(exc).__name__}: {exc}")
        return 1


def main() -> None:
    parser = argparse.ArgumentParser(description="ทดสอบ API พร้อมวัด latency")
    parser.add_argument("url", nargs="?", default="https://httpbin.org/get")
    parser.add_argument("--method", default="GET")
    parser.add_argument("--data", help="JSON string สำหรับ POST/PUT")
    parser.add_argument("--timeout", type=float, default=30.0)
    args = parser.parse_args()

    body = json.loads(args.data) if args.data else None
    code = test_api(args.url, method=args.method, data=body, timeout=args.timeout)
    if code >= 400 or code == 1:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
