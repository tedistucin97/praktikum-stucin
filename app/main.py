"""URL shortener: FastAPI, PostgreSQL i Redis."""

import logging
import re
import secrets
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

import cache
import db
from config import settings

logger = logging.getLogger(__name__)

CODE_RE = re.compile(r"^[A-Za-z0-9_-]{4,32}$")
RESERVED_CODES = {"health", "shorten", "stats", "docs", "redoc", "openapi.json"}
CODE_ATTEMPTS = 5


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        db.init_db()
    except Exception as exc:
        logger.warning("Inicijalizacija baze nije uspjela (%s)", exc.__class__.__name__)
    yield


app = FastAPI(title="praktikum-url-shortener", lifespan=lifespan)


class ShortenIn(BaseModel):
    url: HttpUrl


@app.get("/")
def root() -> dict:
    return {
        "name": "praktikum-url-shortener",
        "message": "URL shortener praktikuma",
        "version": settings.app_version,
    }


@app.post("/shorten", status_code=201)
def shorten(payload: ShortenIn, request: Request) -> dict:
    original_url = str(payload.url)
    for _ in range(CODE_ATTEMPTS):
        short_code = secrets.token_urlsafe(6)
        if short_code in RESERVED_CODES:
            continue
        try:
            db.insert_url(short_code, original_url)
        except db.DuplicateShortCode:
            continue
        base = str(request.base_url).rstrip("/")
        return {
            "short_code": short_code,
            "short_url": f"{base}/{short_code}",
            "original_url": original_url,
        }
    raise HTTPException(status_code=500, detail="Nije moguće generirati jedinstveni kod")


@app.get("/health")
def health(response: Response) -> dict:
    postgres_ok = db.check_postgres()
    redis_ok = cache.check_redis()
    healthy = postgres_ok and redis_ok
    response.status_code = 200 if healthy else 503
    return {
        "status": "ok" if healthy else "unavailable",
        "postgres": "ok" if postgres_ok else "unavailable",
        "redis": "ok" if redis_ok else "unavailable",
    }


@app.get("/stats/{short_code}")
def stats(short_code: str) -> dict:
    row = _load_row(short_code)
    created_at = row["created_at"]
    if isinstance(created_at, datetime):
        created_at = created_at.isoformat()
    return {
        "short_code": row["short_code"],
        "original_url": row["original_url"],
        "visits": row["visits"],
        "created_at": created_at,
    }


@app.get("/{short_code}")
def redirect_to_url(short_code: str) -> RedirectResponse:
    original_url = _lookup_original_url(short_code)
    _record_visit(short_code)
    return RedirectResponse(url=original_url, status_code=302)


def _load_row(short_code: str) -> dict:
    if CODE_RE.fullmatch(short_code) is None:
        raise HTTPException(status_code=404, detail="Kratki kod ne postoji")
    row = db.get_url(short_code)
    if row is None:
        raise HTTPException(status_code=404, detail="Kratki kod ne postoji")
    return row


def _lookup_original_url(short_code: str) -> str:
    if CODE_RE.fullmatch(short_code) is None:
        raise HTTPException(status_code=404, detail="Kratki kod ne postoji")
    try:
        cached = cache.get_cached_url(short_code)
    except Exception as exc:
        logger.warning("Redis cache nije pročitan (%s)", exc.__class__.__name__)
        cached = None
    if cached:
        return cached

    row = db.get_url(short_code)
    if row is None:
        raise HTTPException(status_code=404, detail="Kratki kod ne postoji")
    original_url = row["original_url"]
    try:
        cache.set_cached_url(short_code, original_url)
    except Exception as exc:
        logger.warning("URL nije spremljen u Redis (%s)", exc.__class__.__name__)
    return original_url


def _record_visit(short_code: str) -> None:
    """Povećaj trajni brojač u bazi i uskladi Redis.

    PostgreSQL je izvor istine. Redis INCR je brzi brojač; ako je ključ bio
    prazan, INCR krene od 1 i tada se postavi na vrijednost iz baze.
    """
    visits = db.increment_visits(short_code)
    if visits is None:
        return
    try:
        cached_visits = cache.incr_counter(short_code)
        if cached_visits < visits:
            cache.set_counter(short_code, visits)
    except Exception as exc:
        logger.warning("Redis brojač nije ažuriran (%s)", exc.__class__.__name__)
