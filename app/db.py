"""PostgreSQL pohrana skraćenih URL-ova.

Shema se stvara s CREATE TABLE IF NOT EXISTS i ne briše postojeće retke.
"""

import logging

import psycopg
from psycopg.errors import UniqueViolation
from psycopg.rows import dict_row

from config import settings

logger = logging.getLogger(__name__)


class DuplicateShortCode(Exception):
    """Kratki kod već postoji. Pozivatelj treba generirati novi."""


def connect() -> psycopg.Connection:
    timeout_ms = settings.connect_timeout_seconds * 1000
    return psycopg.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        dbname=settings.postgres_db,
        user=settings.postgres_user,
        password=settings.postgres_password,
        connect_timeout=settings.connect_timeout_seconds,
        options=f"-c statement_timeout={timeout_ms}",
        row_factory=dict_row,
    )


def init_db() -> None:
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS urls (
                    id BIGSERIAL PRIMARY KEY,
                    short_code TEXT NOT NULL UNIQUE,
                    original_url TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    visits INTEGER NOT NULL DEFAULT 0
                )
                """
            )


def check_postgres() -> bool:
    try:
        with connect() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        return True
    except Exception as exc:
        logger.warning("PostgreSQL nije dostupan (%s)", exc.__class__.__name__)
        return False


def insert_url(short_code: str, original_url: str) -> None:
    try:
        with connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO urls (short_code, original_url)
                    VALUES (%s, %s)
                    """,
                    (short_code, original_url),
                )
    except UniqueViolation as exc:
        raise DuplicateShortCode(short_code) from exc


def get_url(short_code: str) -> dict | None:
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT short_code, original_url, visits, created_at
                FROM urls
                WHERE short_code = %s
                """,
                (short_code,),
            )
            return cur.fetchone()


def increment_visits(short_code: str) -> int | None:
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE urls
                SET visits = visits + 1
                WHERE short_code = %s
                RETURNING visits
                """,
                (short_code,),
            )
            row = cur.fetchone()
    if row is None:
        return None
    return int(row["visits"])
