# Sažetak nalaza: v1

| Alat | Izvještaj | Ukupno | Po ozbiljnosti |
|---|---|---|---|
| Gitleaks | povijest Gita | 8 | curl-auth-user: 3, generic-api-key: 5 |
| Semgrep | kod | 10 | ERROR: 1, MEDIUM: 4, WARNING: 5 |
| Bandit | kod | 7 | HIGH: 1, LOW: 3, MEDIUM: 3 |
| Trivy | requirements | 8 | HIGH: 1, LOW: 1, MEDIUM: 6 |
| Trivy | Docker slika | 198 | HIGH: 48, LOW: 69, MEDIUM: 65, UNKNOWN: 16 |
| Trivy | Dockerfile | 0 | – |
| ZAP | baseline | 10 | Informational: 7, Low: 2, Medium: 1 |
| ZAP | aktivni A, bez prijave | 6 | Informational: 5, Medium: 1 |
| ZAP | aktivni B, administrator | 7 | High: 2, Informational: 4, Medium: 1 |
| SonarQube | problemi (pipeline) | 34 | BUG/MAJOR: 2, CODE_SMELL/MAJOR: 18, VULNERABILITY/BLOCKER: 1, VULNERABILITY/CRITICAL: 2, VULNERABILITY/MAJOR: 11 |
| SonarQube | security hotspots | 0 | – |
| Dependabot | otvoreni alerti (jedinstveni) | 8 | high: 1, low: 1, medium: 6 |
| pytest | testovi | 94 | pao: 36, prošao: 58 |
| Skripte napada | 9 napada | 9 | RANJIVO: 9 |
| Ručni testovi | WSTG (curl) | 27 | pao: 14, prošao: 13 |
| Nadzor | alarmi | 2 | pravilo a: 1, pravilo b: 1 |
