# Matrica otkrivanja: v1

Kod: commit d2554fb (`v1-ranjiva`) + popravak okruženja za ZAP job (healthcheck nadzora).
Lokalno: Gitleaks 8.30.1, Semgrep 1.188.0, Bandit 1.9.4, Trivy 0.77.0, ZAP 2.17.1, pytest 9.2.0.
SonarQube Cloud i Dependabot: rezultati s GitHuba (pipeline run 49173953456, Dependabot alerti 1–16).

Oznake: **da** pronađeno · **djelomično** pronađen dio greške · ne · – alat ne pokriva tu vrstu greške.

| # | Greška | Gitleaks | Semgrep | Bandit | SonarQube | Trivy | Dependabot | ZAP | pytest | Ručno | Nadzor |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | SQL injection u pretrazi | – | **da** | **da** | ne | – | – | **da**¹ | **da** | **da** | ne |
| 2 | XSS (opis, upit pretrage) | – | ne | ne | **da** | – | – | **djelomično**² | **da** | **da**³ | ne |
| 3 | CSRF isključen | – | ne | ne | **da** | – | – | **da** | **da** | **da**⁴ | ne |
| 4 | Nesiguran upload | – | ne | ne | ne | – | – | ne | **da** | **da** | ne⁵ |
| 5 | MD5 lozinke i zadani admin | ne | **djelomično**⁶ | **da** | **da** | – | – | ne | **da** | **da** | ne |
| 6 | IDOR (projekt, dokument) | – | ne | ne | ne | – | – | ne | **da** | **da** | ne⁷ |
| 7 | Ranjiva biblioteka (Werkzeug 3.0.1) | – | – | – | – | **da** | **da** | ne | ne | **da**⁸ | – |
| 8 | Tajne u kodu | **djelomično**⁹ | ne | **da** | **djelomično**¹⁰ | ne | – | ne | **da** | **da** | – |
| 9 | Debug način (`app.run(debug=True)`) | – | ne¹¹ | ne¹¹ | ne | ne | – | ne | **da** | **da** | – |
| | **Pronađeno (da + djelomično)** | 1 | 2 | 3 | 4 | 1 | 1 | 3 | 8 | 9 | 0 |

1. Samo aktivni scan B (prijavljen): pravilo 40018, High, `q=%27` (greška iz baze u odgovoru). Baseline i scan A pretragu ne vide jer je iza prijave.
2. Reflektirani XSS u pretrazi (40012, High, 7 instanci); pohranjeni XSS u opisu projekta nije pronađen.
3. U kodu da; u pregledniku inline skripta blokirana CSP-om (P-01, P-02), ali izvršena u lancu s uploadom JS-a (P-03).
4. U kodu da (M-23–M-25); u pregledniku nije iskoristiv s drugog sjedišta jer je kolačić SameSite=Lax (P-04).
5. **Nadzor ne vidi**: v1 ne provjerava tip pa nikad ne bilježi `upload_rejected` (pravilo c).
6. MD5 da (`md5-used-as-password`, `insecure-hash-algorithm-md5`), zadana lozinka admina ne.
7. IDOR u v1 ne bilježi `access_denied`, pa pravilo b ne vidi napad; okida se samo na odbijanje uloge (403).
8. Skripta 07 potvrđuje verziju u pokrenutom kontejneru, a CVE dolazi iz Trivyja.
9. `SECRET_KEY` (generic-api-key); lozinka baze u `app/__init__.py` i `db/init/02-app-user.sh` nije pronađena.
10. Lozinka baze (python:S2068, secrets:S2068); `SECRET_KEY` nije pronađen.
11. Semgrep i Bandit u `run.py` nalaze samo `host="0.0.0.0"` (avoid_app_run_with_bad_host, B104). Bandit B201 ne okida jer `run.py` ne importira `flask`.

## Pipeline (CI) na v1

| Job | Rezultat | Uzrok |
|---|---|---|
| Gitleaks | pao | greška 8 (`SECRET_KEY`) + 7 lažno pozitivnih |
| Semgrep | pao | greška 1 (`avoid-sqlalchemy-text`, ERROR) |
| Bandit | pao | greška 5 (B324 MD5, HIGH) |
| pytest | pao | 34 testa, greške 1–6, 8, 9 |
| SonarQube | pao | Quality Gate: security rating E, reliability C, pokrivenost 75,1 % < 80 % |
| Trivy | pao | greška 7 (CVE-2024-34069, HIGH) |
| ZAP baseline | pao | **okruženje**: `docker compose --wait` na runneru odbija servis bez healthchecka (nadzor); popravljeno |

## Ostali nalazi

| Alat | Nalaz | Gdje | Ozbiljnost | Ocjena |
|---|---|---|---|---|
| Gitleaks | generic-api-key ×4 (testne lozinke) | `tests/` | – | lažno pozitivan |
| Gitleaks | curl-auth-user ×3 (`-u "$SONAR_TOKEN:"`, varijabla) | `security.yml` | – | lažno pozitivan |
| Bandit | B108 `/tmp/monitor.heartbeat` | `monitor/monitor.py` | MEDIUM | lažno pozitivan (privatni tmpfs kontejnera) |
| SonarQube | S8707 path traversal iz argumenta naredbe | `scripts/ci/gate.py` | MAJOR | lažno pozitivan (CI skripta, ulaz iz workflowa) |
| SonarQube | S5863 ista izraza u assertu | `tests/test_auth.py:20` | MAJOR | lažno pozitivan (test soli: dva poziva iste funkcije) |
| ZAP | 10031 korisnički kontrolirana vrijednost atributa (`next`) | `/prijava` | Informational | lažno pozitivan (`/projekti` je poveznica u zaglavlju, ne odraz parametra) |
| ZAP | 10104, 10111, 10112, 10015, 10049 | razno | Informational | informativno |
| Semgrep | request-host-used ×2 (`$host`, `$http_host`) | `nginx/nginx.conf` | WARNING | dodatni, nizak (Host iz zahtjeva u preusmjeravanju) |
| Semgrep | dependabot-missing-cooldown ×4 (3 dana, pravilo traži 7) | `.github/dependabot.yml` | MEDIUM | dodatni |
| Semgrep, Bandit | `host="0.0.0.0"` (B104) | `run.py` | MEDIUM | povezano s greškom 9 |
| SonarQube | S8541, S8544: `pip install` bez `--only-binary` i hasheva | `Dockerfile`, `security.yml` | MAJOR | dodatni (lanac opskrbe) |
| SonarQube | S2612 `chmod 777` | `security.yml` (ZAP) | MAJOR | dodatni, nizak (privremeni direktorij u CI-ju) |
| SonarQube | InputWithoutLabelCheck (polje pretrage bez labele) | `base.html` | MAJOR (BUG) | dodatni (pristupačnost) |
| SonarQube | 18 code smells; pokrivenost 75,1 % | razno | MAJOR | dodatni (kvaliteta, Quality Gate) |
| ZAP | 90004 nedostaju COEP i CORP | sve stranice | Low | dodatni |
| Trivy | 46 HIGH bez popravka + 1 fix_deferred (perl-base) | Debian u slici | HIGH | dodatni, izvan gatea (`--ignore-unfixed`) |
| Trivy, Dependabot | Werkzeug CVE-2024-49766, -49767, CVE-2025-66221, CVE-2026-21860, -27199, -102598; Flask CVE-2026-27205 | `requirements.txt` | MEDIUM, LOW | dio greške 7 (Dependabot: 8 jedinstvenih, 16 alerta zbog `-r requirements.txt` u `requirements-dev.txt`) |

Izvještaji: `sazetak.md` (broj nalaza po alatu i ozbiljnosti), `rucni-testovi.md`, `nadzor/nadzor.md`, `zap/statistika.md`.
