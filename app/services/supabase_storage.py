from __future__ import annotations

import os
from dataclasses import dataclass
import httpx


@dataclass(frozen=True)
class SupabaseConfig:
    url: str
    service_role_key: str
    bucket: str = "snapzreview-assets"

    @classmethod
    def from_env(cls) -> "SupabaseConfig | None":
        url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
        key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()
        bucket = os.getenv("SUPABASE_STORAGE_BUCKET", "snapzreview-assets").strip()
        if not url or not key:
            return None
        return cls(url=url, service_role_key=key, bucket=bucket)


async def upload_object(
    cfg: SupabaseConfig,
    object_path: str,
    content: bytes,
    content_type: str = "application/octet-stream",
) -> str:
    clean_path = object_path.lstrip("/")
    endpoint = f"{cfg.url}/storage/v1/object/{cfg.bucket}/{clean_path}"
    headers = {
        "Authorization": f"Bearer {cfg.service_role_key}",
        "apikey": cfg.service_role_key,
        "Content-Type": content_type,
        "x-upsert": "true",
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        res = await client.post(endpoint, headers=headers, content=content)
        res.raise_for_status()

    return f"{cfg.url}/storage/v1/object/public/{cfg.bucket}/{clean_path}"
