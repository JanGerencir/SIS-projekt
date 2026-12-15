# Plan održavanja (faza 7, Z-22)

## 1. Otvoreni Dependabot PR-ovi

| PR | Promjena | Odluka | Razlog |
|---|---|---|---|
| #3, #4, #5 | python 3.13.18-slim → 3.15.2-slim (app, monitor, tests) | ne spajati sada; zatvoriti; `dependabot.yml` ignorira minor i major verzije slike `python` | nova glavna verzija jezika; sve ovisnosti moraju imati wheelove za 3.15 (`--only-binary :all:`); 3.13 ima sigurnosne zakrpe do 10/2029 |
| #6 | nginx 1.30.9-alpine → 1.31.0-alpine | ne spajati; ostati na stabilnoj grani 1.30.x | neparna minor verzija = mainline grana nginxa; prelazak tek na sljedeću stabilnu (1.32) |
| #7 | postgres 18.7-alpine → 19.0-alpine | ne spajati; zasebna planirana migracija | nova glavna verzija mijenja format podataka: `pg_dump`/`pg_restore` ili `pg_upgrade` volumena `db-data`, uz sigurnosnu kopiju i probni rad |
| #1, #2 | Flask, Werkzeug | zatvoreni | verzije već nadograđene u popravku 7 |

Patch nadogradnje istih grana (3.13.x, 1.30.x, 18.x) i dalje stižu kao Dependabot PR-ovi.

## 2. Pravilo za zakrpe

| Vrsta nadogradnje | Primjena | Uvjet |
|---|---|---|
| Sigurnosna zakrpa, CRITICAL | odmah, najkasnije 7 dana (Z-22) | pipeline 7/7 zelen |
| Sigurnosna zakrpa, HIGH | najkasnije 30 dana (Z-22) | pipeline 7/7 zelen |
| Patch verzija (x.y.Z) ovisnosti, slike ili akcije | nakon 7 dana odgode (`cooldown`) i zelenog pipelinea | automatski testovi dovoljni |
| Minor verzija (x.Y) | nakon testiranja | pipeline + `scripts/napadi/sve.sh` + `scripts/skeniranje/rucni.sh` na lokalnom stacku |
| Major verzija (X), nova grana jezika ili baze | planirano, zasebna grana | kao minor + plan migracije i sigurnosna kopija baze |
| Debian paketi bez popravka (Trivy `unfixed`) | nema akcije dok Debian ne objavi zakrpu | ponovna izgradnja slike (`apt-get upgrade`) jednom tjedno i kad Trivy javi `fixed` |

Na `main` se ulazi samo PR-om sa svih 7 obaveznih provjera (zaštita grane). Lock datoteke se generiraju `pip-compile --generate-hashes`.

## 3. Postupak za sigurnosni incident (NIST SP 800-61)

| Faza | Tko | Što | Pomoć postojećih kontrola |
|---|---|---|---|
| Priprema | vlasnik repozitorija (administrator) | prijava ranjivosti preko GitHuba (Security → Private vulnerability reporting, uključiti u postavkama); pristup poslužitelju samo administratoru | nadzor (pravila a, b, c), `security.log`, Dependabot alerti |
| Otkrivanje i prijava | nadzor, korisnik, Dependabot, vanjski istraživač → administrator | alarm ili prijava evidentira se kao incident s vremenom i izvorom | `alerts.log`: a = brute force po IP-u, b = IDOR/pristup tuđem, c = zlonamjeran upload; heartbeat healthcheck pokazuje radi li nadzor |
| Analiza | administrator | iz logova utvrditi korisnika, IP, vrijeme, zahvaćene projekte i dokumente | JSON zapisi s `event`, `user`, `ip`, `ts` (Z-16); `login_failed`, `login_blocked`, `access_denied`, `upload_rejected`, `role_changed`, `user_updated`; nginx access log (`docker compose logs nginx`) |
| Izolacija | administrator | blokirati račun (deaktivacija u adminu poništava `session_token` → sve sesije), po potrebi `docker compose stop nginx`; sačuvati volumene `logs` i `alerts` prije bilo čega drugog | stack je dostupan samo preko nginxa; baza na internoj mreži `backend` |
| Uklanjanje i oporavak | administrator | popravak na grani → PR → pipeline 7/7 → spajanje; rotacija tajni (`scripts/generate-env.sh`), novi `SECRET_KEY` odjavljuje sve korisnike; ponovna izgradnja slika | pytest, skripte napada i ZAP potvrđuju popravak prije isporuke |
| Nakon incidenta | administrator | zapis: vremenska crta, uzrok, zahvaćeni podaci, mjere; novi test ili pravilo nadzora za isti napad | zapis u `reports/incidenti/AAAA-MM-DD.md` (bez tajni i kolačića) |

## 4. Prihvaćeni rizici (iz `usporedba.md`, pogl. 4)

| Rizik | Ozbiljnost | Ponovna procjena |
|---|---|---|
| Debian HIGH ranjivosti bez zakrpe u slici | HIGH | tjedna izgradnja slike; zakrpa u roku Z-22 kad postane dostupna |
| `pg_hba.conf` `trust` unutar kontejnera baze | nizak | pri migraciji na postgres 19 |
| nginx koristi Host iz zahtjeva (`$host`, `$http_host`) | nizak | pri prelasku u produkciju (fiksni `server_name`) |
| Nema COEP i CORP zaglavlja | Low | pri sljedećoj izmjeni nginx konfiguracije |
| Blokada prijave tuđeg računa na 15 min (Z-03) | nizak | ako alarm a pokaže zlouporabu |
| `SECRET_KEY` iz v1 i MD5 hashevi starih lozinki u povijesti i `reports/v1` | – | nema; vrijednosti rotirane |
| Izvan opsega: MFA, oporavak lozinke, enkripcija u mirovanju, mrežni DDoS | – | pri proširenju opsega |
