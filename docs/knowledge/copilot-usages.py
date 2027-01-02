from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Any

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def build_session(token: str, timeout_seconds: int = 30) -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=3,
        backoff_factor=1.0,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry, pool_connections=4, pool_maxsize=4)
    session.mount("https://", adapter)
    session.headers.update(
        {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
    )
    session.request = _wrap_default_timeout(session.request, timeout_seconds)  # type: ignore[method-assign]
    return session


def _wrap_default_timeout(request_fn: Any, timeout_seconds: int) -> Any:
    def wrapped(method: str, url: str, **kwargs: Any) -> requests.Response:
        kwargs.setdefault("timeout", timeout_seconds)
        return request_fn(method, url, **kwargs)

    return wrapped


def _safe_float(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def fetch_copilot_usage(
    org: str,
    token: str,
    days: int = 28,
) -> dict[str, Any]:
    now_utc = datetime.now(timezone.utc)
    since = (now_utc - timedelta(days=days)).strftime("%Y-%m-%d")
    until = now_utc.strftime("%Y-%m-%d")
    url = f"https://api.github.com/orgs/{org}/copilot/usage"

    with build_session(token) as session:
        response = session.get(url, params={"since": since, "until": until})
        response.raise_for_status()
        payload = response.json()

    if not isinstance(payload, dict):
        raise ValueError("Unexpected GitHub Copilot usage response format.")
    return payload


def build_dataframes(data: dict[str, Any]) -> tuple[pd.DataFrame, pd.DataFrame]:
    phase_rows: list[dict[str, Any]] = []
    for p in data.get("totals_by_ai_adoption_phase") or []:
        sugg = _safe_float(p.get("avg_suggestions_per_user"))
        acc = _safe_float(p.get("avg_acceptances_per_user"))
        phase_rows.append(
            {
                "AI Adoption Phase": p.get("phase", "Unknown"),
                "Version": p.get("version", ""),
                "Engaged Users": int(p.get("total_engaged_users") or 0),
                "Avg Suggestions/คน": round(sugg, 1),
                "Avg Acceptances/คน": round(acc, 1),
                "Acceptance Rate %": round((acc / sugg) * 100, 1) if sugg > 0 else 0.0,
                "Avg Lines Accepted/คน": round(
                    _safe_float(p.get("avg_lines_accepted_per_user")), 1
                ),
                "Avg PRs Merged/คน": round(_safe_float(p.get("avg_prs_merged_per_user")), 1),
                "Median Time-to-Merge ชม.": round(
                    _safe_float(p.get("avg_median_time_to_merge_per_user")), 1
                ),
            }
        )

    user_rows: list[dict[str, Any]] = []
    for u in data.get("users") or []:
        phase_info = u.get("ai_adoption_phase") or {}
        phase = phase_info.get("phase", "Phase 0 — No cohort")
        sugg = _safe_float(u.get("total_suggestions_count"))
        acc = _safe_float(u.get("total_acceptances_count"))
        user_rows.append(
            {
                "Username": u.get("user_login", ""),
                "AI Adoption Phase": phase,
                "Total Suggestions": int(sugg),
                "Total Acceptances": int(acc),
                "Acceptance Rate %": round((acc / sugg) * 100, 1) if sugg > 0 else 0.0,
                "Lines Accepted": int(_safe_float(u.get("total_lines_accepted_count"))),
                "PRs Merged": int(_safe_float(u.get("total_prs_merged_count"))),
            }
        )

    df_phase = pd.DataFrame.from_records(phase_rows)
    df_user = pd.DataFrame.from_records(user_rows)
    return df_phase, df_user


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("Missing GITHUB_TOKEN or GH_TOKEN environment variable.")

    org = os.environ.get("GITHUB_ORG", "Zyntro-Media-AI")
    data = fetch_copilot_usage(org=org, token=token, days=28)
    df_phase, df_user = build_dataframes(data)

    print(df_phase.head())
    print(df_user.head())


if __name__ == "__main__":
    main()
