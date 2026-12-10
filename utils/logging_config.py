"""Xavfsiz logging: tokenlar va kalitlar logga tushmaydi."""
from __future__ import annotations

import logging
import re
from logging.handlers import RotatingFileHandler
from pathlib import Path

_SECRET_PATTERNS = [
    re.compile(r"\d{6,12}:[A-Za-z0-9_-]{30,}"),          # Telegram bot token
    re.compile(r"(?i)bearer\s+[A-Za-z0-9._\-]{10,}"),      # Authorization header
    re.compile(r"sk-[A-Za-z0-9_\-]{10,}"),                 # API kalitlari
    re.compile(r"(?i)(postgres(?:ql)?(?:\+asyncpg)?://[^:\s]+:)[^@\s]+(@)"),  # DB paroli
]


class SecretFilter(logging.Filter):
    def __init__(self, extra_secrets: list[str] | None = None) -> None:
        super().__init__()
        self.extra = [s for s in (extra_secrets or []) if s and len(s) >= 6]

    def _redact(self, text: str) -> str:
        for secret in self.extra:
            text = text.replace(secret, "***")
        for pattern in _SECRET_PATTERNS:
            if pattern.groups >= 2:
                text = pattern.sub(r"\1***\2", text)
            else:
                text = pattern.sub("***", text)
        return text

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except Exception:
            return True
        redacted = self._redact(message)
        if redacted != message:
            record.msg = redacted
            record.args = ()
        if record.exc_text:
            record.exc_text = self._redact(record.exc_text)
        return True


def setup_logging(level: str = "INFO", log_dir: str = "logs", secrets: list[str] | None = None,
                  file_logging: bool = True) -> None:
    """file_logging=False — serverless platformalar uchun (fayl tizimi faqat o'qish uchun)."""
    fmt = logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")
    secret_filter = SecretFilter(secrets)

    console = logging.StreamHandler()
    console.setFormatter(fmt)
    console.addFilter(secret_filter)

    root = logging.getLogger()
    root.handlers.clear()
    root.setLevel(level.upper())
    root.addHandler(console)

    if file_logging:
        Path(log_dir).mkdir(parents=True, exist_ok=True)
        file_handler = RotatingFileHandler(
            Path(log_dir) / "bot.log", maxBytes=10 * 1024 * 1024, backupCount=5, encoding="utf-8"
        )
        file_handler.setFormatter(fmt)
        file_handler.addFilter(secret_filter)
        root.addHandler(file_handler)

    for noisy in ("aiogram.event", "sqlalchemy.engine", "aiohttp.access"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
