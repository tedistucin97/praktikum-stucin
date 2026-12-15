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
### 2026-12-15 · lab-08 · Ansible

- **Alat:** ChatGPT
- **Za što:** Pomoc pri izradi Ansible vjezbovnog okruzenja, inventoryja, playbookova, Jinja2 templatea i handlera.
- **Što je predložio:** Tri Ubuntu Docker kontejnera, SSH autentikaciju, pet playbookova i site.yml za automatiziranu konfiguraciju servera.
- **Što sam provjerio / ispravio:** Provjerio sam SSH komunikaciju, sintaksu playbookova, Nginx health endpointe i dostupnost PostgreSQL-a. Rijesio sam konflikt Ansiblea 2.10.8 s novijom verzijom Jinja2 pomocu PYTHONNOUSERSITE=1. Ponovno sam kreirao servere i dva puta pokrenuo site.yml. Prvo pokretanje rezultiralo je s ukupno 26 promjena, a drugo s changed=0 na svim serverima. Oba pokretanja zavrsila su bez gresaka.
- **Što sam naučio:** Razliku izmedu imperativnih naredbi i deklarativne konfiguracije, idempotentnost, inventory grupe, Ansible module, varijable, handlere, templateove, facts, petlje i uvjete.

### 2026-12-15 · lab-07 · Continuous Delivery i GHCR

- **Alat:** ChatGPT
- **Za što:** pomoć pri nadogradnji CI pipelinea s publish jobom, konfiguraciji GHCR-a, verzioniranju Docker imagea i staging okruženju
- **Što je predložio:** publish job s `needs: build`, objavu samo na push u main, autentikaciju pomoću `GITHUB_TOKEN`, tagove s punim SHA-om i latest, multi-platform build te `compose.staging.yaml` za pokretanje imagea iz GHCR-a
- **Što sam provjerio / ispravio:** lokalno sam provjerio Compose konfiguracije, lint, testove (12 passed, 2 skipped) i izgradio testni image koji ispravno vraća verziju `lab07-test`. Objava na GHCR i završni staging test slijede nakon mergea u main
- **Što sam naučio:** naučio sam razliku između CI i CD pipelinea, kako se Docker image objavljuje u registry, kako se verzionira pomoću SHA-a commita i kako Compose override omogućava pokretanje aplikacije iz gotovog imagea umjesto lokalnog buildanja


### 2026-12-15 · lab-06 · Continuous Integration

- **Alat:** ChatGPT
- **Za što:** pomoć pri nadogradnji GitHub Actions workflowa, konfiguraciji cachea, zaštiti glavne grane i testiranju neuspješnog CI pipelinea
- **Što je predložio:** dodavanje build joba s `needs: test`, pip i Docker cachea, `push: false`, concurrency konfiguracije te postavljanje required checks za test i build
- **Što sam provjerio / ispravio:** lokalno sam pokrenuo `make test` (12 uspješnih i 2 preskočena testa) i `make lint`. Oba CI joba uspješno su prošla na GitHubu. Zbog ograničenja privatnog repozitorija promijenio sam vidljivost na Public i aktivirao branch protection. Namjerno sam promijenio očekivani HTTP status s 200 na 201, čime je test pao, build bio preskočen, a merge blokiran. Nakon toga vratio sam ispravan test pomoću `git revert` i ponovno uspješno pokrenuo lokalne testove
- **Što sam naučio:** naučio sam kako GitHub Actions izvršava jobove, kako cache ubrzava CI, kako `needs` određuje redoslijed izvršavanja i kako required checks sprječavaju merge neispravnog koda


### 2026-12-15 · lab-05 · Docker Compose

- **Alat:** ChatGPT
- **Za što:** pomoć pri konfiguraciji Docker Compose stacka za FastAPI, PostgreSQL i Redis te nadogradnji postojeće healthcheck skripte
- **Što je predložio:** `compose.yaml` s tri servisa, internom Docker mrežom, healthcheckovima, `depends_on` s uvjetom `service_healthy`, named volumeom `pgdata` i učitavanjem konfiguracije iz `.env` datoteke
- **Što sam provjerio / ispravio:** sva tri servisa uspješno sam pokrenuo naredbom `docker compose up -d --build --wait`. Testirao sam HTTP 200 i 503, izlazne kodove healthcheck skripte 0 i 1 te trajnost podataka nakon `docker compose down` i ponovnog pokretanja. Provjerio sam da je `.env` ignoriran u Gitu
- **Što sam naučio:** naučio sam kako Docker Compose upravlja servisima, internom mrežom, ovisnostima među servisima i trajnom pohranom podataka te koja je razlika između `docker compose down` i `docker compose down -v`



### 2026-11-17 · lab-04 · Dockerfile

- **Alat:** ChatGPT
- **Za što:** multi-stage Dockerfile za postojeći FastAPI, non-root korisnik, HEALTHCHECK i povezivanje kontejnera s postojećim PostgreSQL-om i Redisom
- **Što je predložio:** `python:3.12-slim` u dvije faze, ovisnosti u `/install`, korisnik `app` s UID 10001 i healthcheck preko `urllib` na `/health`
- **Što sam provjerio / ispravio:** image je 257 MB, `whoami` vraća `app`, a `praktikum-lab04-api` je `healthy`. `/health` je 200 uz bazu i Redis, a 503 kad Redis nije dostupan i tada kontejner postane `unhealthy`. `make test` i `make lint` prolaze. Poslovna logika aplikacije nije mijenjana
- **Što sam naučio:** kontejner ima vlastiti localhost, pa se PostgreSQL i Redis unutar Docker mreže zovu imenom kontejnera, a ne `localhost` i host portom

### 2026-11-17 · lab-03 · URL shortener

- **Alat:** ChatGPT
- **Za što:** koristio sam AI za objašnjenje Git grananja, rada s FastAPI-jem, PostgreSQL-om i Redisom te pomoć pri implementaciji URL shortener aplikacije, testova i CI konfiguracije
- **Što je predložio:** strukturu aplikacije s odvojenim modulima za bazu i Redis, implementaciju endpointa za skraćivanje URL-ova, preusmjeravanje, statistiku i provjeru dostupnosti servisa te automatizirane testove
- **Što sam provjerio / ispravio:** lokalno sam pokrenuo `make test` (12 uspješnih, 2 preskočena testa) i `make lint` (sve provjere prošle). Provjerena je i komunikacija s PostgreSQL-om i Redisom, uključujući HTTP 200 i 503 odgovore na `/health` endpointu
- **Što sam naučio:** naučio sam kako FastAPI komunicira s PostgreSQL bazom i Redis cacheom, razliku između trajne pohrane i privremenog cachea te kako se testovi automatski izvršavaju kroz CI


### 2026-11-04 · lab-02 · Bash automatizacija i provjera diska

- **Alat:** ChatGPT
- **Za što:** koristio sam AI za učenje Linux naredbi, bash skripti, exit kodova, health check provjera i CRON automatizacije te za pomoć pri izradi vlastite skripte za provjeru zauzeća diska
- **Što je predložio:** primjer `healthcheck.sh` skripte za provjeru API-ja i `disk-check.sh` skripte koja pomoću naredbi `df` i `awk` provjerava zauzeće diska i upozorava kada ono dosegne 80%
- **Što sam provjerio / ispravio:** ručno sam testirao dostupnost API-ja, simulirao njegov pad, provjerio izlazne kodove 0 i 1 te automatsko izvršavanje pomoću Crona. Skriptu za disk testirao sam s pragovima 80% i 1%, vratio prag na 80% i provjerio da se može uspješno pokrenuti dvaput zaredom
- **Što sam naučio:** naučio sam osnove bash skripti, korištenje varijabli i `if` uvjeta, značenje izlaznih kodova, zapisivanje rezultata u log i automatizaciju zadataka pomoću CRONa
