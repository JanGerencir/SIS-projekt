| ID | WSTG | Napad u pregledniku | Ranjivost u kodu | Izvršeno u pregledniku | CSP blokirao | Napomena |
|---|---|---|---|---|---|---|
| P-01 | WSTG-INPV-01 | reflektirani XSS u pretrazi (<script>) | ne | ne | ne |  |
| P-02 | WSTG-INPV-02 | pohranjeni XSS u opisu projekta (onerror) | ne | ne | ne |  |
| P-03 | WSTG-INPV-02, WSTG-BUSL-09 | XSS + upload JS-a: <script src> s istog izvora | ne | ne | ne | upload JS-a odbijen |
| P-04 | WSTG-SESS-05 | CSRF: forma s drugog sjedišta (http://napadac) | vidi ručni test | ne | ne | kolačić SameSite=Lax; preglednik završio na /projekti/1/uredi (Greška 400) |
