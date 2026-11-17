# AI log

Za svako značajnije korištenje AI alata dodaj jedan zapis (najnoviji na vrh). Ne treba roman — tri do pet rečenica je dovoljno.

Ocjenjuje se **iskrenost i kritičnost**, ne koliko si AI koristio.

---

## Predložak

### YYYY-MM-DD · lab-XX · kratki naslov

- **Alat:** (npr. ChatGPT, Claude, Copilot, Cursor)
- **Za što:** što si tražio
- **Što je predložio:** ukratko ili poveznica na commit
- **Što sam provjerio / ispravio:** što nije radilo, što si promijenio, kako si testirao
- **Što sam naučio:**

---

## Zapisi

<!-- Tvoji zapisi ispod ove linije. -->

### 2026-11-17 · lab-03 · URL shortener

- **Alat:** Cursor
- **Za što:** zamjena placeholder API-ja URL shortenerom s FastAPI-jem, PostgreSQL-om i Redisom, plus testovi, CI i dokumentacija za lab-03
- **Što je predložio:** module `config.py`, `db.py` i `cache.py`, endpointi `/shorten`, `/{short_code}`, `/stats/{short_code}` i `/health`, te mockane pytest provjere da unit testovi ne trebaju lokalne servise
- **Što sam provjerio / ispravio:** `make test` (12 prošlo, 2 integracijska preskočena) i `make lint` prolaze. Integracijski testovi protiv lokalnog PostgreSQL-a i Redisa prolaze. Uživo `/health` vraća 200 kad oba servisa rade, a 503 kad je baza ili Redis nedostupan. Skraćivanje, HTTP 302 i brojač posjeta rade. Prva ručna provjera redirecta izgledala je kao 404 jer klijent slijedi preusmjeravanje do odredišta; API ipak vraća 302
- **Što sam naučio:** PostgreSQL drži trajni broj posjeta, a Redis cache i `INCR` samo ubrzavaju čitanje. Ako se brojač vodi isključivo u Redisu, restart ga briše, zato `/stats` čita bazu

### 2026-11-04 · lab-02 · Bash automatizacija i provjera diska

- **Alat:** ChatGPT
- **Za što:** koristio sam AI za učenje Linux naredbi, bash skripti, exit kodova, health check provjera i CRON automatizacije te za pomoć pri izradi vlastite skripte za provjeru zauzeća diska
- **Što je predložio:** primjer `healthcheck.sh` skripte za provjeru API-ja i `disk-check.sh` skripte koja pomoću naredbi `df` i `awk` provjerava zauzeće diska i upozorava kada ono dosegne 80%
- **Što sam provjerio / ispravio:** ručno sam testirao dostupnost API-ja, simulirao njegov pad, provjerio izlazne kodove 0 i 1 te automatsko izvršavanje pomoću Crona. Skriptu za disk testirao sam s pragovima 80% i 1%, vratio prag na 80% i provjerio da se može uspješno pokrenuti dvaput zaredom
- **Što sam naučio:** naučio sam osnove bash skripti, korištenje varijabli i `if` uvjeta, značenje izlaznih kodova, zapisivanje rezultata u log i automatizaciju zadataka pomoću CRONa
