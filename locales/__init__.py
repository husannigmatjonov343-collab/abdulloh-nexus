"""Ko'p tilli matnlar: t(lang, key, **kwargs)."""
from __future__ import annotations

import logging

from locales.texts import TEXTS

logger = logging.getLogger(__name__)

LANGUAGES = ("uz", "ru", "en")
LANGUAGE_LABELS = {"uz": "🇺🇿 O'zbekcha", "ru": "🇷🇺 Русский", "en": "🇬🇧 English"}


def normalize_lang(code: str | None) -> str:
    if not code:
        return "uz"
    code = code.lower()[:2]
    return code if code in LANGUAGES else "uz"


def t(lang: str, key: str, **kwargs: object) -> str:
    entry = TEXTS.get(key)
    if entry is None:
        logger.error("Tarjima kaliti topilmadi: %s", key)
        return key
    text = entry.get(lang) or entry["uz"]
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            logger.error("Tarjimani formatlashda xato: %s", key)
            return text
    return text
