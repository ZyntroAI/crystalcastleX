#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys
import urllib.request


def load_redactor():
    hook_path = Path(__file__).resolve().parent.parent / ".github" / "hooks" / "redact-diff.py"
    if not hook_path.exists():
        return lambda text: text
    spec = importlib.util.spec_from_file_location("redact_diff", hook_path)
    if spec is None or spec.loader is None:
        return lambda text: text
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, "redact_text", lambda text: text)


def summarize_with_openai(prompt: str, model: str, api_key: str) -> str:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
    }
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError("OpenAI response has no choices")
    content = (((choices[0] or {}).get("message") or {}).get("content") or "").strip()
    if not content:
        raise RuntimeError("OpenAI response content is empty")
    return content


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate redacted AI commit/PR summary")
    parser.add_argument("--commit-file", required=True, type=Path)
    parser.add_argument("--diff-file", required=True, type=Path)
    parser.add_argument("--stat-file", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    api_key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")

    model = os.environ.get("MODEL", "gpt-4o-mini")
    redact = load_redactor()

    commit_msg = redact(args.commit_file.read_text(encoding="utf-8", errors="replace").strip())
    diff_stat = redact(args.stat_file.read_text(encoding="utf-8", errors="replace").strip())
    diff_txt = redact(args.diff_file.read_text(encoding="utf-8", errors="replace").strip())

    prompt = (
        "Summarize this Git change in concise Thai Markdown with sections: "
        "Summary, Key Changes, Risks & Tests.\n\n"
        f"Commit message:\n{commit_msg}\n\n"
        f"Diff stat:\n{diff_stat}\n\n"
        f"Diff:\n{diff_txt[:12000]}"
    )

    summary = summarize_with_openai(prompt, model=model, api_key=api_key)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        f"### AI Commit Summary (`{model}`)\n\n{summary}\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
