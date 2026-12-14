# Ručni testovi: v2 (završni pentest)

OWASP WSTG 4.2. Izvođenje: `scripts/skeniranje/rucni.sh` (curl), `scripts/skeniranje/preglednik.sh` (headless Chromium 160) i `scripts/napadi/sve.sh` (9 napada iz v1).

## IDOR, upload, prava uloga i CSRF (curl)

| ID | WSTG | Test | Očekivano | Dobiveno | Rezultat |
|---|---|---|---|---|---|
| M-01 | ATHZ-04 | klijent1: tuđi projekt /projekti/3 | 404 | 404 | prošao |
| M-02 | ATHZ-04 | klijent1: projekt bez voditelja /projekti/4 | 404 | 404 | prošao |
| M-03 | ATHZ-04 | klijent1: tuđi dokument /dokumenti/1 | 404 | 404 | prošao |
| M-04 | ATHZ-04 | voditelj: nedodijeljeni projekt /projekti/4 | 404 | 404 | prošao |
| M-05 | ATHZ-04 | tuđi i nepostojeći projekt daju isti kod | 404 | 404 | prošao |
| M-06 | ATHZ-04 | klijent1: upload u tuđi projekt 3 | 404 | 404 | prošao |
| M-07 | BUSL-08 | HTML datoteka (text/html) | 400 | 400 | prošao |
| M-08 | BUSL-08 | SVG s onload (image/svg+xml) | 400 | 400 | prošao |
| M-09 | BUSL-08 | HTML kao .pdf i application/pdf (bez %PDF-) | 400 | 400 | prošao |
| M-10 | BUSL-08 | PDF veći od 5 MB | 413 | 413 | prošao |
| M-11 | BUSL-09 | ime ../../../../tmp/… ne određuje putanju na disku | ne | ne | prošao |
| M-12 | BUSL-09 | ime na disku generira poslužitelj (UUID) | da | da | prošao |
| M-13 | BUSL-09 | učitana datoteka dostupna izravno bez prijave (/static/uploads/rucni.html) | 404 | 404 | prošao |
| M-14 | BUSL-09 | preuzimanje: attachment, application/pdf, nosniff | da | da | prošao |
| M-15 | ATHZ-02 | bez prijave: /projekti preusmjerava na prijavu | 302 | 302 | prošao |
| M-16 | ATHZ-03 | klijent1: /admin/korisnici | 403 | 403 | prošao |
| M-17 | ATHZ-03 | voditelj: /admin/korisnici | 403 | 403 | prošao |
| M-18 | ATHZ-03 | klijent1: POST /admin/korisnici/novi (novi administrator) | 403 | 403 | prošao |
| M-19 | ATHZ-03 | klijent1: POST vlastite uloge u administrator | 403 | 403 | prošao |
| M-20 | ATHZ-03 | klijent1: /projekti/novi | 403 | 403 | prošao |
| M-21 | ATHZ-03 | klijent1: /projekti/1/uredi (svoj projekt) | 403 | 403 | prošao |
| M-22 | ATHZ-03 | voditelj: POST /projekti/4/obrisi | 403 | 403 | prošao |
| M-23 | SESS-05 | forma za uređivanje ima csrf_token | da | da | prošao |
| M-24 | SESS-05 | POST bez tokena (Origin: napadac.example) | 400 | 400 | prošao |
| M-25 | SESS-05 | POST s tokenom iz druge sesije (klijent1) | 400 | 400 | prošao |
| M-26 | SESS-05 | odjava GET zahtjevom | 405 | 405 | prošao |
| M-27 | SESS-05 | kolačić sesije SameSite (zaštita u pregledniku) | SameSite=Lax | SameSite=Lax | prošao |

Ukupno: 27 prošlo, 0 palo.

## Iskoristivost u pregledniku (XSS, CSRF)

Ranjivost u kodu provjerava se u DOM-u (je li payload postao element), a ne u tekstu stranice.

| ID | WSTG | Napad u pregledniku | Ranjivost u kodu | Izvršeno u pregledniku | CSP blokirao | Napomena |
|---|---|---|---|---|---|---|
| P-01 | WSTG-INPV-01 | reflektirani XSS u pretrazi (<script>) | ne | ne | ne |  |
| P-02 | WSTG-INPV-02 | pohranjeni XSS u opisu projekta (onerror) | ne | ne | ne |  |
| P-03 | WSTG-INPV-02, WSTG-BUSL-09 | XSS + upload JS-a: <script src> s istog izvora | ne | ne | ne | upload JS-a odbijen |
| P-04 | WSTG-SESS-05 | CSRF: forma s drugog sjedišta (http://napadac) | vidi ručni test | ne | ne | kolačić SameSite=Lax; preglednik završio na /projekti/1/uredi (Greška 400) |

## Napadi iz v1 (scripts/napadi)

| Napad                  | Rezultat      |
|------------------------|---------------|
| 01-sqli                | ZAŠTIĆENO   |
| 02-xss                 | ZAŠTIĆENO   |
| 03-csrf                | ZAŠTIĆENO   |
| 04-upload              | ZAŠTIĆENO   |
| 05-lozinke             | ZAŠTIĆENO   |
| 06-idor                | ZAŠTIĆENO   |
| 07-ranjiva-biblioteka  | ZAŠTIĆENO   |
| 08-tajne               | ZAŠTIĆENO   |
| 09-debug               | ZAŠTIĆENO   |

## Sažetak po području

| Područje | Testova | Palo u v1 | Palo u v2 |
|---|---|---|---|
| IDOR (M-01–M-06) | 6 | 5 | 0 |
| Upload (M-07–M-14) | 8 | 6 | 0 |
| Prava uloga (M-15–M-22) | 8 | 0 | 0 |
| CSRF (M-23–M-27, P-04) | 6 | 3 | 0 |
| XSS (P-01–P-03) | 3 | 3 | 0 |
| Napadi iz v1 (01–09) | 9 | 9 | 0 |
