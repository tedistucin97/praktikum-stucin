# URL shortener

Jednostavan servis za skraćivanje URL-ova. Korisnik pošalje dugu adresu, dobije kratki kod i kasnije se preko tog koda preusmjeri na original. Svako preusmjeravanje broji se u statistici.

Aplikacija ima tri dijela:

- **FastAPI** — REST API (`/`, `/shorten`, `/{short_code}`, `/stats/{short_code}`, `/health`)
- **PostgreSQL** — trajna pohrana kratkog koda, originalnog URL-a i broja posjeta
- **Redis** — cache originalnog URL-a i zrcalo brojača

## Arhitektura

```
klijent
   │
   ▼
FastAPI  ──SELECT/INSERT/UPDATE──►  PostgreSQL (tablica urls)
   │
   └── GET/SET/INCR ──►  Redis
         url:{kod}       cache originalnog URL-a, TTL 1 sat
         counter:{kod}   zrcalo broja posjeta, bez TTL-a
```

PostgreSQL je izvor istine za URL-ove i statistiku. Redis ubrzava preusmjeravanje i drži brojač usklađen s bazom. Ako Redis nije dostupan, preusmjeravanje i dalje čita URL iz baze, a `/health` vraća 503.

Tok preusmjeravanja:

1. Probaj `url:{kod}` u Redisu.
2. Ako ključa nema, pročitaj URL iz PostgreSQL-a i spremi ga u Redis na jedan sat.
3. Povećaj `visits` u PostgreSQL-u (`UPDATE ... RETURNING`).
4. Napravi `INCR counter:{kod}`. Ako je Redis brojač manji od baze (ključ je bio prazan pa je `INCR` krenuo od 1), postavi ga na vrijednost iz baze.
5. Vrati HTTP 302 na originalni URL.

`GET /stats/{kod}` uvijek čita broj posjeta iz PostgreSQL-a. Restart ili pražnjenje Redisa zato ne briše statistiku.

## Instalacija

Iz korijena repozitorija:

```bash
make install
source .venv/bin/activate
```

`make install` stvara `.venv` i instalira `app/requirements-dev.txt` (aplikacija, pytest i ruff).

## PostgreSQL i Redis

Ovaj projekt koristi već postojeće kontejnere. Ne briši ih i ne diraj volumene.

| Servis | Kontejner | Image | Adresa |
| --- | --- | --- | --- |
| PostgreSQL | `praktikum-postgres` | `postgres:16` | `127.0.0.1:5434` |
| Redis | `praktikum-redis` | `redis:7` | `127.0.0.1:6380` |

Baza i korisnik su `app`. Podaci PostgreSQL-a ostaju u volumenu `praktikum-pgdata`.

Pokretanje ako su kontejneri zaustavljeni:

```bash
docker start praktikum-postgres
docker start praktikum-redis
```

Provjera:

```bash
docker exec praktikum-postgres psql -U app -d app -c 'SELECT 1'
docker exec praktikum-redis redis-cli ping
```

Ako kontejnera još nema, primjer stvaranja (lozinku uskladi s `.env`; donja vrijednost je samo predložak):

```bash
docker run -d --name praktikum-postgres \
  -e POSTGRES_USER=app \
  -e POSTGRES_PASSWORD=promijeni-me \
  -e POSTGRES_DB=app \
  -p 127.0.0.1:5434:5432 \
  -v praktikum-pgdata:/var/lib/postgresql/data \
  postgres:16

docker run -d --name praktikum-redis \
  -p 127.0.0.1:6380:6379 \
  redis:7
```

Ako kontejner već postoji, nemoj ga stvarati ponovno. Tablica `urls` nastaje pri pokretanju API-ja (`CREATE TABLE IF NOT EXISTS`) i ne briše postojeće retke.

## Konfiguracija

Kopiraj predložak i upiši lozinku koja odgovara kontejneru:

```bash
cp .env.example .env
```

`.env` je u `.gitignore` i ne ide u Git. Predložak sadrži samo razvojne vrijednosti.

| Varijabla | Značenje | Primjer |
| --- | --- | --- |
| `APP_VERSION` | verzija u odgovoru `GET /` | `dev` |
| `POSTGRES_USER` | korisnik baze | `app` |
| `POSTGRES_PASSWORD` | lozinka baze | vrijednost iz kontejnera |
| `POSTGRES_DB` | ime baze | `app` |
| `POSTGRES_HOST` | host baze | `127.0.0.1` |
| `POSTGRES_PORT` | port na hostu | `5434` |
| `REDIS_URL` | adresa Redisa | `redis://127.0.0.1:6380/0` |

`make run` učitava `.env` prije pokretanja. Aplikacija istu datoteku čita i preko `python-dotenv`, pa lokalne vrijednosti vrijede i kad se API pokrene iz `app/`. Već postavljene varijable okruženja imaju prednost. Spajanje na bazu i Redis ima timeout od 2 sekunde, tako da `/health` ne čeka beskonačno.

## Pokretanje API-ja

```bash
source .venv/bin/activate
make run
```

API sluša na <http://127.0.0.1:8000>. Interaktivna dokumentacija je na <http://127.0.0.1:8000/docs>.

## Primjeri zahtjeva

Osnovni podaci:

```bash
curl -s http://127.0.0.1:8000/
```

```json
{
  "name": "praktikum-url-shortener",
  "message": "URL shortener praktikuma",
  "version": "dev"
}
```

Skraćivanje:

```bash
curl -s -X POST http://127.0.0.1:8000/shorten \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://example.com/neka-dugacka-adresa"}'
```

```json
{
  "short_code": "a1b2c3d4",
  "short_url": "http://127.0.0.1:8000/a1b2c3d4",
  "original_url": "https://example.com/neka-dugacka-adresa"
}
```

Neispravan URL vraća HTTP 422. Preusmjeravanje vraća HTTP 302. `--max-redirs 0` ostavlja odgovor na kratkom kodu, bez otvaranja odredišta:

```bash
curl -s -o /dev/null -D - --max-redirs 0 http://127.0.0.1:8000/a1b2c3d4
```

Nepostojeći kod vraća HTTP 404. Statistika:

```bash
curl -s http://127.0.0.1:8000/stats/a1b2c3d4
```

```json
{
  "short_code": "a1b2c3d4",
  "original_url": "https://example.com/neka-dugacka-adresa",
  "visits": 1,
  "created_at": "2026-11-17T16:00:00+00:00"
}
```

## Health

`GET /health` radi `SELECT 1` prema PostgreSQL-u i `PING` prema Redisu. U odgovoru nema lozinki ni connection stringova.

Oba servisa rade, HTTP 200:

```json
{"status": "ok", "postgres": "ok", "redis": "ok"}
```

PostgreSQL ili Redis nisu dostupni, HTTP 503:

```json
{"status": "unavailable", "postgres": "unavailable", "redis": "ok"}
```

Polja `postgres` i `redis` pokazuju koji je dio pao. `unavailable` znači da provjera nije uspjela unutar timeouta.

## Testiranje

Unit testovi koriste mockove i ne trebaju lokalnu bazu ni Redis:

```bash
make test
make lint
```

Isti testovi rade u GitHub Actions, bez `.env` i bez dodatnih servisa u workflowu.

Integracijski testovi pogađaju stvarne kontejnere. Na kraju obrišu samo redak i Redis ključeve koje su sami stvorili. Pokreni ih ručno, nakon `docker start`:

```bash
RUN_INTEGRATION=1 python -m pytest -q app/tests/test_integration.py
```

## Ograničenja

- Nema prijave, brisanja kodova ni vlastitih aliasa. Svaki zahtjev dobiva novi nasumični kod.
- Nema connection poola: svaki SQL upit otvara kratku vezu.
- Statistika se prikazuje iz PostgreSQL-a. Redis brojač može nakratko zaostati ako dva zahtjeva završe istovremeno; sljedeći posjet ga poravna. Prikazani broj i dalje dolazi iz baze.
- Ako Redis padne usred preusmjeravanja, posjet se ipak zabilježi u bazi, a cache se preskače. `/health` tada vraća 503.
- Preusmjeravanje je HTTP 302, a ne 301, da preglednik ne zapamti odredište i time zaobiđe brojač.
- Cache URL-a ističe nakon jednog sata. Brojač u Redisu nema TTL.
- Ovo nije zaštita od zlonamjernih URL-ova: API sprema adresu i klijenta preusmjerava na nju.

## Lab 04 – Dockerfile

Docker image je zapakirana aplikacija: Python, produkcijske ovisnosti i kod API-ja. Isti image pokreće se jednako na svakom računalu koje ima Docker.

`app/Dockerfile` ima dvije faze. Builder (`python:3.12-slim`) instalira ovisnosti iz `requirements.txt` u `/install`. `requirements.txt` se kopira prije koda, pa Docker ponovno koristi taj sloj kad se mijenja samo aplikacija. Runtime faza je novi `python:3.12-slim` i iz buildera preuzima samo instalirane pakete, zatim kod. pytest i ruff ne ulaze u image. `.dockerignore` izostavlja `.env`, virtualno okruženje, testove i cache.

`python:3.12-slim` je službeni Python bez kompajlera i suvišnih alata, pa je image manji od pune `python` slike i ostaje ispod 300 MB.

Proces u kontejneru radi kao korisnik `app` (UID 10001). Ako netko probije API, nema root ovlasti nad datotečnim sustavom kontejnera.

HEALTHCHECK zove `http://127.0.0.1:8000/health` preko `urllib`. HTTP 200 znači `healthy`. HTTP 503 ili nedostupan API znači neuspjeh provjere, pa nakon nekoliko pokušaja kontejner postane `unhealthy`. Provjera ne gleda samo je li proces živ: `/health` stvarno zove PostgreSQL i Redis.

Build i veličina, iz korijena repozitorija:

```bash
docker build -t praktikum-shortener:lab04 app/
docker images praktikum-shortener
docker history praktikum-shortener:lab04
```

Korisnik unutar imagea:

```bash
docker run --rm praktikum-shortener:lab04 whoami
docker run --rm praktikum-shortener:lab04 id
```

Očekivano: `app` i `uid=10001(app)`.

Kontejner ima vlastiti `localhost`, pa ne vidi PostgreSQL na `127.0.0.1:5434` ni Redis na `127.0.0.1:6380`. API, baza i Redis dijele mrežu `praktikum-lab04` i zovu se imenom kontejnera. Postojeći kontejneri ostaju i na svojoj staroj mreži; `docker network connect` samo dodaje novu.

```bash
docker start praktikum-postgres praktikum-redis
docker network create praktikum-lab04
docker network connect praktikum-lab04 praktikum-postgres
docker network connect praktikum-lab04 praktikum-redis
```

`.env` ostaje izvan imagea. Vrijednosti za host i port iz `.env` vrijede za pokretanje na računalu (`localhost` i portovi `5434` / `6380`). U kontejneru se prepisuju:

```bash
docker run -d --name praktikum-lab04-api \
  --network praktikum-lab04 \
  -p 127.0.0.1:8000:8000 \
  --env-file .env \
  -e POSTGRES_HOST=praktikum-postgres \
  -e POSTGRES_PORT=5432 \
  -e REDIS_URL=redis://praktikum-redis:6379/0 \
  praktikum-shortener:lab04
```

Provjera:

```bash
docker ps
docker inspect --format '{{.State.Health.Status}}' praktikum-lab04-api
docker logs praktikum-lab04-api
curl -s http://127.0.0.1:8000/health
```

`healthy` i HTTP 200 znače da API vidi i PostgreSQL i Redis. Zaustavljanje samo API kontejnera:

```bash
docker stop praktikum-lab04-api
docker rm praktikum-lab04-api
```
