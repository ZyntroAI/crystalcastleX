from __future__ import annotations

import argparse
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

DEFAULT_API_VERSION = "2022-11-28"
DEFAULT_TIMEOUT_SECONDS = 30
SUPPORTED_EXPORT_FORMATS = ("csv", "parquet")

PHASE_COLUMNS = [
    "AI Adoption Phase",
    "Version",
    "Engaged Users",
    "Avg Suggestions/คน",
    "Avg Acceptances/คน",
    "Acceptance Rate %",
    "Avg Lines Accepted/คน",
    "Avg PRs Merged/คน",
    "Median Time-to-Merge ชม.",
]

USER_COLUMNS = [
    "Username",
    "AI Adoption Phase",
    "Total Suggestions",
    "Total Acceptances",
    "Acceptance Rate %",
    "Lines Accepted",
    "PRs Merged",
]


class TimeoutHTTPAdapter(HTTPAdapter):
    """HTTPAdapter that applies a default request timeout when none is provided."""

    def __init__(self, timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS, **kwargs: Any) -> None:
        self.timeout_seconds = timeout_seconds
        super().__init__(**kwargs)

    def send(
        self,
        request: requests.PreparedRequest,
        stream: bool = False,
        timeout: float | tuple[float, float] | None = None,
        verify: bool | str = True,
        cert: str | tuple[str, str] | None = None,
        proxies: dict[str, str] | None = None,
    ) -> requests.Response:
        effective_timeout = self.timeout_seconds if timeout is None else timeout
        return super().send(
            request,
            stream=stream,
            timeout=effective_timeout,
            verify=verify,
            cert=cert,
            proxies=proxies,
        )


def build_session(
    token: str,
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
    max_retries: int = 3,
) -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=max_retries,
        backoff_factor=1.0,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
        raise_on_status=False,
    )
    adapter = TimeoutHTTPAdapter(
        timeout_seconds=timeout_seconds,
        max_retries=retry,
        pool_connections=4,
        pool_maxsize=4,
    )
    session.mount("https://", adapter)
    session.headers.update(
        {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": DEFAULT_API_VERSION,
        }
    )
    return session


def _safe_float(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _acceptance_rate(accepted: float, suggestions: float) -> float:
    if suggestions <= 0:
        return 0.0
    return round((accepted / suggestions) * 100, 1)


def fetch_copilot_usage(
    org: str,
    token: str,
    days: int = 28,
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    if days <= 0:
        raise ValueError("days must be a positive integer.")

    now_utc = datetime.now(timezone.utc)
    since = (now_utc - timedelta(days=days)).strftime("%Y-%m-%d")
    until = now_utc.strftime("%Y-%m-%d")
    url = f"https://api.github.com/orgs/{org}/copilot/usage"

    with build_session(token=token, timeout_seconds=timeout_seconds) as session:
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
                "Engaged Users": int(_safe_float(p.get("total_engaged_users"))),
                "Avg Suggestions/คน": round(sugg, 1),
                "Avg Acceptances/คน": round(acc, 1),
                "Acceptance Rate %": _acceptance_rate(acc, sugg),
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
                "Acceptance Rate %": _acceptance_rate(acc, sugg),
                "Lines Accepted": int(_safe_float(u.get("total_lines_accepted_count"))),
                "PRs Merged": int(_safe_float(u.get("total_prs_merged_count"))),
            }
        )

    df_phase = pd.DataFrame.from_records(phase_rows, columns=PHASE_COLUMNS)
    df_user = pd.DataFrame.from_records(user_rows, columns=USER_COLUMNS)
    return df_phase, df_user


def export_dataframe(
    df: pd.DataFrame,
    output_path: Path,
    fmt: str = "csv",
    csv_encoding: str = "utf-8",
) -> Path:
    normalized_fmt = fmt.strip().lower()
    if normalized_fmt not in SUPPORTED_EXPORT_FORMATS:
        raise ValueError(
            f"Unsupported export format '{fmt}'. Expected one of: {SUPPORTED_EXPORT_FORMATS}"
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    if normalized_fmt == "csv":
        df.to_csv(output_path, index=False, encoding=csv_encoding)
    else:
        try:
            df.to_parquet(output_path, index=False)
        except ImportError as exc:
            raise RuntimeError(
                "Parquet export requires 'pyarrow' or 'fastparquet' to be installed."
            ) from exc

    return output_path


def export_usage_reports(
    df_phase: pd.DataFrame,
    df_user: pd.DataFrame,
    output_dir: Path,
    prefix: str = "copilot_usage",
    formats: tuple[str, ...] = ("csv", "parquet"),
    csv_encoding: str = "utf-8",
) -> dict[str, Path]:
    exported: dict[str, Path] = {}
    seen_formats: set[str] = set()

    for fmt in formats:
        normalized_fmt = fmt.strip().lower()
        if normalized_fmt in seen_formats:
            continue
        seen_formats.add(normalized_fmt)

        ext = "parquet" if normalized_fmt == "parquet" else "csv"
        phase_path = output_dir / f"{prefix}_phase.{ext}"
        user_path = output_dir / f"{prefix}_users.{ext}"

        exported[f"phase_{normalized_fmt}"] = export_dataframe(
            df_phase, phase_path, normalized_fmt, csv_encoding=csv_encoding
        )
        exported[f"users_{normalized_fmt}"] = export_dataframe(
            df_user, user_path, normalized_fmt, csv_encoding=csv_encoding
        )

    return exported


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch and export GitHub Copilot usage reports.")
    parser.add_argument(
        "--org",
        default=os.environ.get("GITHUB_ORG", "Zyntro-Media-AI"),
        help="GitHub organization name (default: GITHUB_ORG or Zyntro-Media-AI)",
    )
    parser.add_argument("--days", type=int, default=28, help="Lookback window in days (default: 28)")
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT_SECONDS,
        help="HTTP timeout in seconds (default: 30)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Optional directory to write exported reports",
    )
    parser.add_argument(
        "--prefix",
        default="copilot_usage",
        help="Output filename prefix (default: copilot_usage)",
    )
    parser.add_argument(
        "--formats",
        nargs="+",
        default=["csv"],
        choices=list(SUPPORTED_EXPORT_FORMATS),
        help="Export formats when --output-dir is set (default: csv)",
    )
    parser.add_argument(
        "--csv-encoding",
        default="utf-8",
        help="CSV encoding, e.g. utf-8 or utf-8-sig (default: utf-8)",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise RuntimeError("Missing GITHUB_TOKEN or GH_TOKEN environment variable.")

    data = fetch_copilot_usage(
        org=args.org,
        token=token,
        days=args.days,
        timeout_seconds=args.timeout,
    )
    df_phase, df_user = build_dataframes(data)

    print(df_phase.head())
    print(df_user.head())

    if args.output_dir is not None:
        exported = export_usage_reports(
            df_phase=df_phase,
            df_user=df_user,
            output_dir=args.output_dir,
            prefix=args.prefix,
            formats=tuple(args.formats),
            csv_encoding=args.csv_encoding,
        )
        for key, path in exported.items():
            print(f"Exported {key}: {path}")


if __name__ == "__main__":
    main()
