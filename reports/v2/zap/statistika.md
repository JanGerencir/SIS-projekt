| Scan | Trajanje (min) | Zahtjeva (ZAP) | Odgovora nginxa | 429 limit nginxa | 429 blokada prijave | Napomena |
|---|---|---|---|---|---|---|
| baseline | 1 | – | 11 | 0 | 0 | pasivni scan, spider 1 min |
| aktivni A (bez prijave) | 53 | 1577 | 1613 | 0 | 0 | 1 thread, 2100 ms između zahtjeva, login_attempts se briše svake 2 s |
| aktivni B (administrator) | 31 | 19780 | 19799 | 0 | 0 | 1 thread, 70 ms između zahtjeva; sesija vrijedila do kraja |

- Scan A i B: nijedan zahtjev nije odbijen (0 × 429).
- Alarmi nadzora tijekom skeniranja: `alarmi-tijekom-skeniranja.log`.
