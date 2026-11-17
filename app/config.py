"""Konfiguracija aplikacije iz varijabli okruženja.

Lokalna `.env` datoteka u korijenu repozitorija učitava se pri importu.
Već postavljene varijable okruženja imaju prednost, pa CI može raditi bez `.env`.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    app_version: str
    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str
    postgres_port: int
    redis_url: str
    connect_timeout_seconds: int = 2
    cache_ttl_seconds: int = 3600


def load_settings() -> Settings:
    return Settings(
        app_version=os.getenv("APP_VERSION", "dev"),
        postgres_user=os.getenv("POSTGRES_USER", "app"),
        postgres_password=os.getenv("POSTGRES_PASSWORD", ""),
        postgres_db=os.getenv("POSTGRES_DB", "app"),
        postgres_host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        postgres_port=int(os.getenv("POSTGRES_PORT", "5434")),
        redis_url=os.getenv("REDIS_URL", "redis://127.0.0.1:6380/0"),
    )


settings = load_settings()
