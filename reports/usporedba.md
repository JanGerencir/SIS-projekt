# Usporedba v1 i v2

v1: oznaka `v1-ranjiva` (+ popravak okruženja ZAP joba), v2: oznaka `v2-sigurna` (75af805).
Iste verzije alata i postavke; izvještaji u `v1/` i `v2/`, sažeci u `v1/sazetak.md` i `v2/sazetak.md`.

## 1. Broj nalaza po alatu i ozbiljnosti

| Alat | Izvještaj | v1 | v2 |
|---|---|---|---|
| Gitleaks | povijest Gita | 8 (curl-auth-user 3, generic-api-key 5) | 0 |
| Semgrep | kod | 10 (ERROR 1, MEDIUM 4, WARNING 5) | 2 (WARNING 2) |
| Bandit | kod | 7 (HIGH 1, MEDIUM 3, LOW 3) | 0 |
| Trivy | requirements | 8 (HIGH 1, MEDIUM 6, LOW 1) | 0 |
| Trivy | Docker slika | 198 (HIGH 48, MEDIUM 65, LOW 69, UNKNOWN 16) | 190 (HIGH 47, MEDIUM 59, LOW 68, UNKNOWN 16) |
| Trivy | Dockerfile | 0 | 0 |
| ZAP | baseline | 10 (Medium 1, Low 2, Informational 7) | 9 (Low 2, Informational 7) |
| ZAP | aktivni A, bez prijave | 6 (Medium 1, Informational 5) | 5 (Informational 5) |
| ZAP | aktivni B, administrator | 7 (High 2, Medium 1, Informational 4) | 4 (Informational 4) |
| SonarQube | problemi | 34 (VULNERABILITY: BLOCKER 1, CRITICAL 2, MAJOR 11; BUG 2; CODE_SMELL 18) | 31 (CODE_SMELL 31) |
| SonarQube | Quality Gate | ERROR (sigurnost E, pouzdanost C, pokrivenost 75,1 %) | OK (ocjene A, pokrivenost 94,9 %) |
| Dependabot | jedinstvene ranjivosti | 8 (high 1, medium 6, low 1) | 0 (svih 16 alerta „fixed“) |
| pytest | testovi | 94: 36 palo (u CI-ju 34) | 110: 0 palo |
| Skripte napada | 9 napada | 9 RANJIVO | 9 ZAŠTIĆENO |
| Ručni testovi | WSTG, curl | 27: 14 palo | 27: 0 palo |
| Testovi u pregledniku | XSS, CSRF | 1 od 4 izvršen (P-03) | 0 od 4 |
| Nadzor | alarmi | a, b (c: nadzor ne vidi) | a, b, c |
| Pipeline | jobovi | 6 od 7 palo | 7 od 7 prošlo |

Trivy u slici: HIGH 48 → 47 jer je nestao Werkzeug (greška 7); ostatak su Debian paketi bez popravka (vidi poglavlje 4).
SonarQube code smells 18 → 31: više koda (testovi, skripte), ocjena održavanja A.

## 2. Matrica za v2

Sve greške su popravljene: nijedan alat ni test ne nalazi više nijednu od 9 grešaka. Puna matrica s rezultatima v1 u zagradama: `v2/matrica.md`.

| # | Greška | Pronašli u v1 | v2 | Potvrda popravka |
|---|---|---|---|---|
| 1 | SQL injection | Semgrep, Bandit, ZAP, pytest, ručno | popravljeno | pytest, 01-sqli, ZAP B bez nalaza |
| 2 | XSS | SonarQube, ZAP (djelomično), pytest, ručno | popravljeno | pytest, 02-xss, P-01–P-03 |
| 3 | CSRF | SonarQube, ZAP, pytest, ručno | popravljeno | pytest, 03-csrf, M-23–M-25, P-04 |
| 4 | Nesiguran upload | pytest, ručno | popravljeno | pytest, 04-upload, M-07–M-14, alarm c |
| 5 | MD5 i zadani admin | Semgrep (djelomično), Bandit, SonarQube, pytest, ručno | popravljeno | pytest, 05-lozinke |
| 6 | IDOR | pytest, ručno | popravljeno | pytest, 06-idor, M-01–M-06 |
| 7 | Ranjiva biblioteka | Trivy, Dependabot, ručno | popravljeno | Trivy 0, Dependabot 0, 07 |
| 8 | Tajne u kodu | Gitleaks i SonarQube (djelomično), Bandit, pytest, ručno | popravljeno, tajne rotirane | pytest, 08-tajne, Gitleaks 0 |
| 9 | Debug način | pytest, ručno | popravljeno | pytest, 09-debug |

Nijedan alat sam ne nalazi sve: statički alati 0–4 od 9, ZAP 3, nadzor 0. Upload, IDOR i debug način (4, 6, 9) pronašli su samo testovi i ručno testiranje.

## 3. Lažno pozitivni nalazi

| Alat | Nalaz | Gdje | Zašto lažno pozitivan | Obrada |
|---|---|---|---|---|
| Gitleaks | generic-api-key ×4 | `tests/` | izmišljene lozinke testnih korisnika | `.gitleaksignore` |
| Gitleaks | curl-auth-user ×3 | `security.yml` | `-u "$SONAR_TOKEN:"` je ime varijable (GitHub secret) | `.gitleaksignore`; workflow prešao na zaglavlje `Authorization` |
| Gitleaks | curl-auth-user ×1 | `.gitleaksignore` | komentar je citirao isti obrazac | `.gitleaksignore`, komentar preformuliran |
| Gitleaks | generic-api-key ×49 | `reports/` | izvještaji citiraju nalaze (Sonar ID-evi, GPG otisak, ključ iz v1) | `.gitleaks.toml` isključuje `reports/` |
| Bandit | B105 `PASSWORD_METHOD` | `app/passwords.py` | naziv algoritma, ne lozinka | `# nosec B105` |
| Bandit | B104 `0.0.0.0` | `preglednik.py` | stranica napadača u izoliranom testnom kontejneru | `# nosec B104` |
| Bandit | B108 `/tmp/monitor.heartbeat` | `monitor/monitor.py` | privatni tmpfs kontejnera | uklonjeno premještanjem heartbeata u volumen alarma |
| SonarQube | S2068 `PASSWORD_METHOD` | `app/passwords.py:8` | isto kao B105 | označen kao False Positive u SonarQube Cloudu |
| SonarQube | S5443 `/tmp` | `monitor/monitor.py` | isto kao B108 | uklonjeno premještanjem heartbeata |
| SonarQube | S8707 path traversal | `scripts/ci/gate.py` | argument dolazi iz workflowa | putanja ograničena na `reports/` |
| SonarQube | S5863 isti izraz u assertu | `tests/test_auth.py` | test soli: dva poziva iste funkcije | dva hasha u varijablama |
| ZAP | 10031 `next` u atributu | `/prijava` | `/projekti` je poveznica u zaglavlju, ne odraz parametra | bez promjene |
| Semgrep, Bandit | XML parser (B314, B405, use-defused-xml) | `scripts/skeniranje/sazetak.py` | čita vlastiti junit izvještaj | parser zamijenjen čitanjem brojeva iz zaglavlja |

Ukupno 68 lažno pozitivnih: Gitleaks 57, Bandit 5, SonarQube 4, ZAP 1, Semgrep 1. Bez izmjene koda obrađeni su nalazi Gitleaksa (`.gitleaksignore`, `.gitleaks.toml`), SonarQube S2068 (oznaka u Cloudu) i ZAP 10031.

## 4. Nepopravljeno i zašto

| Nalaz | Ozbiljnost | Zašto ostaje | Mjera |
|---|---|---|---|
| 46 HIGH + 1 fix_deferred u Debian paketima slike | HIGH | Debian za njih još nema zakrpu | gate s `--ignore-unfixed`; `apt-get upgrade` pri izgradnji; Dependabot za `python:*-slim`; zakrpa unutar 30 dana od objave (Z-22) |
| `pg_hba.conf`: `trust` za socket i 127.0.0.1 u kontejneru baze | nizak | zadana postavka službene slike; izvana dostupno samo preko mreže `backend`, gdje vrijedi `scram-sha-256` | prihvaćen rizik; pristup kontejneru baze = administrator poslužitelja |
| Semgrep request-host-used (`$host`, `$http_host`) | nizak | Host iz zahtjeva u preusmjeravanju i prema aplikaciji; utječe samo na odgovor tom istom klijentu | prihvaćen rizik; u produkciji fiksni `server_name` i odbijanje nepoznatih hostova |
| ZAP 90004: nema COEP i CORP | Low | nisu dio Z-13; portal ne učitava resurse s drugih izvora | moguće dodati u nginx |
| Blokada prijave po korisničkom imenu | nizak | napadač može 15 min blokirati prijavu tuđeg računa (namjerni kompromis zahtjeva Z-03) | alarm a, ograničenje brzine u nginxu |
| `SECRET_KEY` iz v1 u povijesti Gita | – | povijest se ne prepisuje | ključ rotiran, nalaz u `.gitleaksignore` |
| MD5 hashevi starih testnih lozinki u `reports/v1/napadi/sve.txt` | – | izvještaj dokazuje grešku 5 | lozinke rotirane u popravku 8 |
| Dependabot PR-ovi: python 3.15, postgres 19, nginx 1.31 | – | python 3.15 i postgres 19 su nove glavne verzije (projekt je na 3.13 i 18; postgres traži migraciju podataka) | nisu spojeni; PR-ovi za Flask i Werkzeug zastarjeli jer su verzije već nadograđene |
| SonarQube 31 code smells | MAJOR | kvaliteta, ne sigurnost | ocjena održavanja A |
| Ograničenje ZAP-a na formi prijave (v2) | – | u prvih 40 minuta scana A 256 od 735 POST zahtjeva na `/prijava` odbijeno je s 400 (CSRF ili validacija), pa ti payloadi nisu stigli do provjere lozinke | pokriveno testovima za SQLi i validaciju |
| Izvan opsega (sigurnosni-zahtjevi.md, pogl. 4) | – | MFA, oporavak lozinke, enkripcija u mirovanju, mrežni DDoS | preporuka za kasnije |
