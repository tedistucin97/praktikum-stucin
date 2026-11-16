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

### 2026-11-04 · lab-02 · Bash automatizacija i provjera diska

- **Alat:** ChatGPT
- **Za što:** koristio sam AI za učenje Linux naredbi, bash skripti, exit kodova, health check provjera i CRON automatizacije te za pomoć pri izradi vlastite skripte za provjeru zauzeća diska
- **Što je predložio:** primjer `healthcheck.sh` skripte za provjeru API-ja i `disk-check.sh` skripte koja pomoću naredbi `df` i `awk` provjerava zauzeće diska i upozorava kada ono dosegne 80%
- **Što sam provjerio / ispravio:** ručno sam testirao dostupnost API-ja, simulirao njegov pad, provjerio izlazne kodove 0 i 1 te automatsko izvršavanje pomoću Crona. Skriptu za disk testirao sam s pragovima 80% i 1%, vratio prag na 80% i provjerio da se može uspješno pokrenuti dvaput zaredom
- **Što sam naučio:** naučio sam osnove bash skripti, korištenje varijabli i `if` uvjeta, značenje izlaznih kodova, zapisivanje rezultata u log i automatizaciju zadataka pomoću CRONa
