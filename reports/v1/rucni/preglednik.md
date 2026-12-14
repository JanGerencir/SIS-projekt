| ID | WSTG | Napad u pregledniku | Ranjivost u kodu | Izvršeno u pregledniku | CSP blokirao | Napomena |
|---|---|---|---|---|---|---|
| P-01 | WSTG-INPV-01 | reflektirani XSS u pretrazi (<script>) | da | ne | da |  |
| P-02 | WSTG-INPV-02 | pohranjeni XSS u opisu projekta (onerror) | da | ne | da |  |
| P-03 | WSTG-INPV-02, WSTG-BUSL-09 | XSS + upload JS-a: <script src> s istog izvora | da | da | ne | upload JS-a prihvaćen |
| P-04 | WSTG-SESS-05 | CSRF: forma s drugog sjedišta (http://napadac) | vidi ručni test | ne | ne | kolačić SameSite=Lax; preglednik završio na /prijava?next=%2Fprojekti%2F1%2Furedi |
