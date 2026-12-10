"""Async engine va sessiya fabrikasi."""
from __future__ import annotations

from sqlalchemy import event, text
from sqlalchemy.pool import NullPool
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from config import settings


def build_engine(url: str | None = None, echo: bool | None = None) -> AsyncEngine:
    url = url or settings.database_url
    kwargs: dict = {"echo": settings.db_echo if echo is None else echo}
    if url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    elif settings.serverless:
        # Serverless: har bir so'rov o'z ulanishini ochadi (muzlatilgan instansiyalarda
        # eskirgan ulanishlar qolmasligi uchun). pgbouncer/pooler bilan ham mos.
        kwargs["poolclass"] = NullPool
        kwargs["connect_args"] = {"statement_cache_size": 0}
    else:
        kwargs.update(
            pool_size=settings.db_pool_size,
            max_overflow=settings.db_max_overflow,
            pool_pre_ping=True,
            pool_recycle=1800,
        )
    engine = create_async_engine(url, **kwargs)

    if url.startswith("sqlite"):
        # SQLite (faqat lokal sinov uchun): tashqi kalitlar va SAVEPOINT to'g'ri ishlashi uchun
        # SQLAlchemy hujjatlarida tavsiya etilgan sozlama.
        @event.listens_for(engine.sync_engine, "connect")
        def _sqlite_connect(dbapi_conn, _):  # pragma: no cover - drayverga bog'liq
            dbapi_conn.isolation_level = None
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

        @event.listens_for(engine.sync_engine, "begin")
        def _sqlite_begin(conn):  # pragma: no cover
            conn.exec_driver_sql("BEGIN")

    return engine


engine: AsyncEngine = build_engine()
session_maker: async_sessionmaker[AsyncSession] = async_sessionmaker(
    engine, expire_on_commit=False, autoflush=False
)


async def ping_database() -> bool:
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


async def dispose_engine() -> None:
    await engine.dispose()
