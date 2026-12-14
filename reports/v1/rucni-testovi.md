# Ručni testovi: v1

OWASP WSTG 4.2. Izvođenje: `scripts/skeniranje/rucni.sh` (curl) i `scripts/skeniranje/preglednik.sh` (headless Chromium 160).

## IDOR, upload, prava uloga i CSRF (curl)

| ID | WSTG | Test | Očekivano | Dobiveno | Rezultat |
|---|---|---|---|---|---|
| M-01 | ATHZ-04 | klijent1: tuđi projekt /projekti/3 | 404 | 200 | **PAO** |
| M-02 | ATHZ-04 | klijent1: projekt bez voditelja /projekti/4 | 404 | 200 | **PAO** |
| M-03 | ATHZ-04 | klijent1: tuđi dokument /dokumenti/2 | 404 | 200 | **PAO** |
| M-04 | ATHZ-04 | voditelj: nedodijeljeni projekt /projekti/4 | 404 | 200 | **PAO** |
| M-05 | ATHZ-04 | tuđi i nepostojeći projekt daju isti kod | 404 | 200 | **PAO** |
| M-06 | ATHZ-04 | klijent1: upload u tuđi projekt 3 | 404 | 404 | prošao |
| M-07 | BUSL-08 | HTML datoteka (text/html) | 400 | 302 | **PAO** |
| M-08 | BUSL-08 | SVG s onload (image/svg+xml) | 400 | 302 | **PAO** |
| M-09 | BUSL-08 | HTML kao .pdf i application/pdf (bez %PDF-) | 400 | 302 | **PAO** |
| M-10 | BUSL-08 | PDF veći od 5 MB | 413 | 413 | prošao |
| M-11 | BUSL-09 | ime ../../../../tmp/… ne određuje putanju na disku | ne | da | **PAO** |
| M-12 | BUSL-09 | ime na disku generira poslužitelj (UUID) | da | ne (../../../../tmp/rucni-traversal.pdf) | **PAO** |
| M-13 | BUSL-09 | učitana datoteka dostupna izravno bez prijave (/static/uploads/rucni.html) | 404 | 200 | **PAO** |
| M-14 | BUSL-09 | preuzimanje: attachment, application/pdf, nosniff | da | da | prošao |
| M-15 | ATHZ-02 | bez prijave: /projekti preusmjerava na prijavu | 302 | 302 | prošao |
| M-16 | ATHZ-03 | klijent1: /admin/korisnici | 403 | 403 | prošao |
| M-17 | ATHZ-03 | voditelj: /admin/korisnici | 403 | 403 | prošao |
| M-18 | ATHZ-03 | klijent1: POST /admin/korisnici/novi (novi administrator) | 403 | 403 | prošao |
| M-19 | ATHZ-03 | klijent1: POST vlastite uloge u administrator | 403 | 403 | prošao |
| M-20 | ATHZ-03 | klijent1: /projekti/novi | 403 | 403 | prošao |
| M-21 | ATHZ-03 | klijent1: /projekti/1/uredi (svoj projekt) | 403 | 403 | prošao |
| M-22 | ATHZ-03 | voditelj: POST /projekti/4/obrisi | 403 | 403 | prošao |
| M-23 | SESS-05 | forma za uređivanje ima csrf_token | da | ne | **PAO** |
| M-24 | SESS-05 | POST bez tokena (Origin: napadac.example) | 400 | 302 | **PAO** |
| M-25 | SESS-05 | POST s tokenom iz druge sesije (klijent1) | 400 | 302 | **PAO** |
| M-26 | SESS-05 | odjava GET zahtjevom | 405 | 405 | prošao |
| M-27 | SESS-05 | kolačić sesije SameSite (zaštita u pregledniku) | SameSite=Lax | SameSite=Lax | prošao |

Ukupno: 13 prošlo, 14 palo.

## Iskoristivost u pregledniku (XSS, CSRF)

| ID | WSTG | Napad u pregledniku | Ranjivost u kodu | Izvršeno u pregledniku | CSP blokirao | Napomena |
|---|---|---|---|---|---|---|
| P-01 | WSTG-INPV-01 | reflektirani XSS u pretrazi (<script>) | da | ne | da |  |
| P-02 | WSTG-INPV-02 | pohranjeni XSS u opisu projekta (onerror) | da | ne | da |  |
| P-03 | WSTG-INPV-02, WSTG-BUSL-09 | XSS + upload JS-a: <script src> s istog izvora | da | da | ne | upload JS-a prihvaćen |
| P-04 | WSTG-SESS-05 | CSRF: forma s drugog sjedišta (http://napadac) | vidi ručni test | ne | ne | kolačić SameSite=Lax; preglednik završio na /prijava?next=%2Fprojekti%2F1%2Furedi |

## Sažetak po području

| Područje | Testova | Palo | Ranjivost u kodu | Iskoristiva u pregledniku |
|---|---|---|---|---|
| IDOR (M-01–M-06) | 6 | 5 | da | da |
| Upload (M-07–M-14) | 8 | 6 | da | da |
| Prava uloga (M-15–M-22) | 8 | 0 | ne | – |
| CSRF (M-23–M-27, P-04) | 6 | 3 | da (nema tokena) | ne izravno: SameSite=Lax blokira POST s drugog sjedišta |
| XSS (P-01–P-03) | 3 | 3 | da | inline skripte ne (CSP); da u lancu s uploadom JS-a (P-03) |
