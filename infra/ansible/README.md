# Lab 08 – Ansible

Automatizirana konfiguracija triju Ubuntu 22.04 servera
pokrenutih u Docker kontejnerima.

## Serveri

| Server | Grupa | SSH port | Namjena |
| --- | --- | --- | --- |
| web1 | web | 2221 | Nginx (8081) |
| web2 | web | 2222 | Nginx (8082) |
| db1 | db | 2223 | PostgreSQL |

## Preduvjeti

- Docker i Docker Compose
- Ansible
- OpenSSH
- Ansible kolekcija community.postgresql

Testirano s Ansible 2.10.8, Jinja2 3.0.3 i
community.postgresql 1.1.1.

## Priprema SSH kljuceva

Iz korijenskog direktorija repozitorija:

```bash
mkdir -p infra/ansible/.ssh
ssh-keygen -t ed25519 -f infra/ansible/.ssh/id_ed25519 -N "" -C "praktikum-ansible"
```

Kljuc je potrebno generirati samo ako vec ne postoji.
SSH kljucevi nisu dio Git repozitorija.

## Pokretanje servera

```bash
make server-up
cd infra/ansible
export PYTHONNOUSERSITE=1
ansible all -m ping
```

PYTHONNOUSERSITE sprjecava konflikt sistemskog Ansiblea
s novijom korisnickom verzijom Jinja2.

## Playbookovi

- 01-paketi.yml – instalacija osnovnih paketa.
- 02-korisnik-i-datoteke.yml – korisnik, direktoriji i konfiguracija.
- 03-nginx.yml – Nginx, Jinja2 template, handler i health endpoint.
- 04-postgresql.yml – PostgreSQL, korisnik i baza podataka.
- 05-facts-petlje-uvjeti.yml – provjera konfiguracije.
- site.yml – pokretanje svih playbookova.

## Pokretanje kompletne konfiguracije

```bash
ansible-playbook site.yml --syntax-check
ansible-playbook site.yml
ansible-playbook site.yml
```

Drugo pokretanje mora rezultirati s changed=0.

## Rezultati testiranja

Prvo pokretanje na cistim serverima:

```text
db1  : ok=17 changed=8 unreachable=0 failed=0 skipped=1
web1 : ok=18 changed=9 unreachable=0 failed=0 skipped=1
web2 : ok=18 changed=9 unreachable=0 failed=0 skipped=1
```

Drugo pokretanje:

```text
db1  : ok=17 changed=0 unreachable=0 failed=0 skipped=1
web1 : ok=17 changed=0 unreachable=0 failed=0 skipped=1
web2 : ok=17 changed=0 unreachable=0 failed=0 skipped=1
```

## Provjera servisa

```bash
curl http://localhost:8081/health
curl http://localhost:8082/health
```

Ocekivani rezultat: ok web1 i ok web2.

## Gasenje servera

Iz korijenskog direktorija repozitorija:

```bash
make server-down
```

Gasenjem se uklanjaju vjezbovni kontejneri i njihova konfiguracija.

## Sigurnost

Serveri su dostupni samo lokalno preko 127.0.0.1.
SSH autentikacija koristi kljuceve.
Host key checking iskljucen je iskljucivo za lokalno
vjezbovno okruzenje.
Postojece staging okruzenje nije dio ove konfiguracije.
