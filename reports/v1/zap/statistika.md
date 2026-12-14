| Scan | Trajanje (min) | Zahtjeva (ZAP) | Odgovora nginxa | 429 limit nginxa | 429 blokada prijave | Napomena |
|---|---|---|---|---|---|---|
| baseline | 1 | – | 11 | 0 | 0 | pasivni scan, spider 1 min |
| aktivni A (bez prijave) | 36 | 1118 | 1175 | 0 | 0 | 1 thread, 2100 ms između zahtjeva, login_attempts se briše svake 2 s |
| aktivni B (administrator) | 21 | 11749 | 12403 | 36 | 51 | 1 thread, 70 ms između zahtjeva; sesija vrijedila do kraja |

- Scan A: nijedan zahtjev nije odbijen (0 × 429).
- Scan B: svih 87 odgovora 429 odnosi se na POST /prijava (36 limit nginxa, 51 blokada prijave), koji je iz scana B izuzet, ali ga je ZAP ipak gađao u 20:19–20:21; ostatak portala bez 429.
- Alarmi nadzora tijekom skeniranja: `alarmi-tijekom-skeniranja.log`.
