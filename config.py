"""ABDULLOH NEXUS — konfiguratsiya.

Barcha maxfiy qiymatlar faqat muhit o'zgaruvchilaridan (.env) olinadi.
Kod ichida hech qanday token yoki parol saqlanmaydi.
"""
from __future__ import annotations

import os
from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from utils.db_url import normalize_database_url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
        populate_by_name=True,
    )

    # --- Telegram ---
    bot_token: SecretStr
    # Vergul bilan ajratilgan raqamli Telegram ID lar: "123456789,987654321"
    admin_ids_raw: str = Field(default="", alias="ADMIN_IDS")

    # --- Ishga tushirish rejimi ---
    bot_mode: Literal["polling", "webhook"] = "polling"
    webhook_base_url: str = ""          # masalan: https://bot.example.com
    webhook_path: str = "/webhook"
    webhook_secret: SecretStr = SecretStr("")
    web_host: str = "0.0.0.0"
    web_port: int = 8080                # health-check (polling) yoki webhook server
    # Vercel kabi serverless platformalar (Vercel'da avtomatik yoqiladi: VERCEL=1)
    serverless_mode: bool = False

    # --- Ma'lumotlar bazasi ---
    database_url: str = "sqlite+aiosqlite:///./nexus.db"
    db_echo: bool = False
    db_pool_size: int = 10
    db_max_overflow: int = 20

    # --- Redis (ixtiyoriy) ---
    redis_url: str = ""

    # --- Sun'iy intellekt (OpenAI-compatible API) ---
    ai_api_key: SecretStr = SecretStr("")
    ai_base_url: str = "https://api.openai.com/v1"
    ai_model: str = "gpt-4o-mini"
    ai_max_tokens: int = 1200
    ai_timeout: int = 60
    ai_daily_limit: int = 30            # bir foydalanuvchi uchun kunlik so'rovlar
    ai_cooldown_seconds: int = 3
    ai_history_size: int = 10           # chat rejimida saqlanadigan xabarlar soni

    # --- Umumiy ---
    timezone: str = "Asia/Tashkent"
    default_language: Literal["uz", "ru", "en"] = "uz"
    log_level: str = "INFO"
    log_dir: str = "logs"
    throttle_rate: float = 0.6          # sekund, bir foydalanuvchi uchun
    broadcast_rate: int = 25            # sekundiga xabar

    # --- Iqtisod ---
    daily_reward_base: int = 50
    daily_reward_step: int = 10
    daily_reward_xp: int = 25
    referral_reward_coins: int = 150
    referral_reward_xp: int = 50
    referral_welcome_coins: int = 50
    referral_daily_limit: int = 10
    game_daily_coin_limit: int = 60     # kuniga tanga beradigan o'yinlar soni
    community_goal: int = 300           # jamoaviy kunlik maqsad (yutilgan o'yinlar)

    @field_validator("database_url")
    @classmethod
    def _normalize_database_url(cls, value: str) -> str:
        return normalize_database_url(value)

    @field_validator("admin_ids_raw")
    @classmethod
    def _validate_admin_ids(cls, value: str) -> str:
        for part in value.replace(";", ",").split(","):
            part = part.strip()
            if part and not part.lstrip("-").isdigit():
                raise ValueError("ADMIN_IDS faqat raqamli Telegram ID lardan iborat bo'lishi kerak")
        return value

    @property
    def admin_ids(self) -> frozenset[int]:
        parts = [p.strip() for p in self.admin_ids_raw.replace(";", ",").split(",")]
        return frozenset(int(p) for p in parts if p)

    @property
    def webhook_url(self) -> str:
        return self.webhook_base_url.rstrip("/") + self.webhook_path

    @property
    def ai_enabled(self) -> bool:
        return bool(self.ai_api_key.get_secret_value().strip())

    @property
    def serverless(self) -> bool:
        return self.serverless_mode or os.environ.get("VERCEL") == "1"

    @property
    def ai_timeout_effective(self) -> int:
        # Serverless funksiyaning vaqt chegarasidan oshmasligi uchun
        return min(self.ai_timeout, 40) if self.serverless else self.ai_timeout

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]


settings = get_settings()
