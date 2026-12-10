"""DATABASE_URL ni asyncpg uchun moslash (Neon, Supabase, Railway kabi provayderlar uchun)."""
from __future__ import annotations

from urllib.parse import parse_qsl, urlencode

_SSL_ON = {"require", "verify-ca", "verify-full"}
_DROP = {"channel_binding", "options", "target_session_attrs"}


def normalize_database_url(url: str) -> str:
    """postgres://...?sslmode=require&channel_binding=require  ->  postgresql+asyncpg://...?ssl=require

    asyncpg drayveri `sslmode` va `channel_binding` parametrlarini tushunmaydi,
    shuning uchun ular asyncpg'ning `ssl` parametriga aylantiriladi.
    """
    url = (url or "").strip()
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            url = "postgresql+asyncpg://" + url[len(prefix):]
            break
    if not url.startswith("postgresql+asyncpg://") or "?" not in url:
        return url
    base, query = url.split("?", 1)
    params = []
    for key, value in parse_qsl(query, keep_blank_values=True):
        if key == "sslmode":
            if value in _SSL_ON:
                params.append(("ssl", "require"))
        elif key not in _DROP:
            params.append((key, value))
    return base + ("?" + urlencode(params) if params else "")
