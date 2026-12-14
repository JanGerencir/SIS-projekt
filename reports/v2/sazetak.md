# Sažetak nalaza: v2

| Alat | Izvještaj | Ukupno | Po ozbiljnosti |
|---|---|---|---|
| Gitleaks | povijest Gita | 0 | – |
| Semgrep | kod | 2 | WARNING: 2 |
| Bandit | kod | 0 | – |
| Trivy | requirements | 0 | – |
| Trivy | Docker slika | 190 | HIGH: 47, LOW: 68, MEDIUM: 59, UNKNOWN: 16 |
| Trivy | Dockerfile | 0 | – |
| ZAP | baseline | 9 | Informational: 7, Low: 2 |
| ZAP | aktivni A, bez prijave | 5 | Informational: 5 |
| ZAP | aktivni B, administrator | 4 | Informational: 4 |
| SonarQube | problemi (pipeline) | 31 | CODE_SMELL/MAJOR: 31 |
| SonarQube | security hotspots | 0 | – |
| Dependabot | otvoreni alerti (jedinstveni) | 0 | – |
| pytest | testovi | 110 | pao: 0, prošao: 110 |
| Skripte napada | 9 napada | 9 | ZAŠTIĆENO: 9 |
| Ručni testovi | WSTG (curl) | 27 | pao: 0, prošao: 27 |
| Nadzor | alarmi | 3 | pravilo a: 1, pravilo b: 1, pravilo c: 1 |
