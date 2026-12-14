# Matrica otkrivanja: v2

Kod: oznaka `v2-sigurna` (commit 75af805). Alati, verzije i postavke isti kao za v1 (`reports/v1/matrica.md`).
SonarQube Cloud: grana `main` (isti commit), javni API. Pipeline: run 49405721477, svi jobovi prošli.

Oznake: **da** greška i dalje pronađena · ne · – alat ne pokriva tu vrstu greške. U zagradi je rezultat za v1.

| # | Greška | Gitleaks | Semgrep | Bandit | SonarQube | Trivy | Dependabot | ZAP | pytest | Ručno | Nadzor |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | SQL injection u pretrazi | – | ne (da) | ne (da) | ne (ne) | – | – | ne (da) | ne (da) | ne (da) | – |
| 2 | XSS (opis, upit pretrage) | – | ne (ne) | ne (ne) | ne (da) | – | – | ne (djelomično) | ne (da) | ne (da) | – |
| 3 | CSRF isključen | – | ne (ne) | ne (ne) | ne (da) | – | – | ne (da) | ne (da) | ne (da) | – |
| 4 | Nesiguran upload | – | ne (ne) | ne (ne) | ne (ne) | – | – | ne (ne) | ne (da) | ne (da) | alarm c¹ |
| 5 | MD5 lozinke i zadani admin | ne (ne) | ne (djelomično) | ne (da) | ne (da) | – | – | ne (ne) | ne (da) | ne (da) | – |
| 6 | IDOR (projekt, dokument) | – | ne (ne) | ne (ne) | ne (ne) | – | – | ne (ne) | ne (da) | ne (da) | bilježi² |
| 7 | Ranjiva biblioteka | – | – | – | – | ne (da) | ne (da) | ne (ne) | – | ne (da) | – |
| 8 | Tajne u kodu | ne³ (djelomično) | ne (ne) | ne (da) | ne (djelomično) | ne (ne) | – | ne (ne) | ne (da) | ne (da) | – |
| 9 | Debug način | – | ne (ne) | ne (ne) | ne (ne) | ne (ne) | – | ne (ne) | ne (da) | ne (da) | – |
| | **Pronađeno u v2 (v1)** | 0 (1) | 0 (2) | 0 (3) | 0 (4) | 0 (1) | 0 (1) | 0 (3) | 0 (8) | 0 (9) | – |

1. Odbijeni upload sada se bilježi kao `upload_rejected` i nadzor diže alarm (pravilo c); u v1 nadzor ga nije vidio.
2. Pokušaj pristupa tuđem objektu bilježi se kao `access_denied`, pa ga vidi pravilo b; u v1 IDOR nije ostavljao trag.
3. Nalaz iz v1 ostaje u povijesti Gita; označen je u `.gitleaksignore` nakon rotacije ključa (vidi `usporedba.md`).

Potvrda popravka po grešci: pytest 110/110, skripte napada 9/9 ZAŠTIĆENO, ručni testovi 27/27, testovi u pregledniku 4/4 (`rucni-testovi.md`).

## Pipeline (CI) na v2

| Job | Rezultat |
|---|---|
| Gitleaks | prošao |
| Semgrep | prošao (2 × WARNING) |
| Bandit | prošao (0 nalaza) |
| pytest | prošao (110/110, pokrivenost 94,9 %) |
| SonarQube | prošao (Quality Gate OK, ocjene A, 0 ranjivosti, 0 hotspots) |
| Trivy | prošao (HIGH bez popravka u Debianu izvan gatea) |
| ZAP baseline | prošao (0 High, 0 Medium) |

## Ostali nalazi

| Alat | Nalaz | Gdje | Ozbiljnost | Ocjena |
|---|---|---|---|---|
| Semgrep | request-host-used ×2 (`$host`, `$http_host`) | `nginx/nginx.conf` | WARNING | prihvaćen rizik (vidi `usporedba.md`) |
| Trivy | 46 HIGH bez popravka + 1 fix_deferred (perl-base) | Debian u slici | HIGH | nepopravljivo dok Debian ne objavi zakrpu |
| ZAP | 90004 nedostaju COEP i CORP | sve stranice | Low | dodatni, nije u Z-13 |
| ZAP | 10031 `next` u atributu | `/prijava` | Informational | lažno pozitivan (kao u v1) |
| ZAP | 10104, 10111, 10112, 10015, 10049 | razno | Informational | informativno |
| SonarQube | 31 code smells | razno | MAJOR | kvaliteta, ocjena održavanja A |
| SonarQube | S2068 `PASSWORD_METHOD` | `app/passwords.py:8` | MAJOR | lažno pozitivan, označen u SonarQube Cloudu |
| Bandit | B105, B104 | `app/passwords.py`, `scripts/skeniranje/preglednik.py` | LOW, MEDIUM | lažno pozitivni, `# nosec` uz obrazloženje |
