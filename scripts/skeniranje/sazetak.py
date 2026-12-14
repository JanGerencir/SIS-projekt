"""Broj nalaza po alatu i ozbiljnosti iz izvještaja u reports/VERZIJA/ -> sazetak.md i sazetak.json.

  python3 scripts/skeniranje/sazetak.py v1
"""
import collections
import json
import re
import sys
from pathlib import Path

VER = sys.argv[1]
D = Path("reports") / VER
rows = []          # (alat, izvještaj, {ozbiljnost: broj}, ukupno)


def load(path):
    p = D / path
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def add(tool, report, counter):
    rows.append((tool, report, dict(counter), sum(counter.values())))


if (g := load("gitleaks/gitleaks.json")) is not None:
    add("Gitleaks", "povijest Gita", collections.Counter(f["RuleID"] for f in g))
if s := load("semgrep/semgrep.json"):
    add("Semgrep", "kod", collections.Counter(r["extra"]["severity"] for r in s["results"]))
if b := load("bandit/bandit.json"):
    add("Bandit", "kod", collections.Counter(r["issue_severity"] for r in b["results"]))
for name, label in (("ovisnosti", "requirements"), ("slika", "Docker slika"),
                    ("dockerfile", "Dockerfile")):
    if t := load(f"trivy/trivy-{name}.json"):
        c = collections.Counter()
        for r in t.get("Results") or []:
            for v in (r.get("Vulnerabilities") or []) + (r.get("Misconfigurations") or []):
                c[v["Severity"]] += 1
        add("Trivy", label, c)
RISK = {"0": "Informational", "1": "Low", "2": "Medium", "3": "High"}
for name, label in (("zap-baseline", "baseline"), ("zap-aktivni-a", "aktivni A, bez prijave"),
                    ("zap-aktivni-b", "aktivni B, administrator")):
    if z := load(f"zap/{name}.json"):
        alerts = [a for site in z.get("site", []) for a in site.get("alerts", [])]
        add("ZAP", label, collections.Counter(RISK[a["riskcode"]] for a in alerts))
if sq := load("sonarqube/issues.json"):
    add("SonarQube", "problemi (pipeline)",
        collections.Counter(f'{i["type"]}/{i["severity"]}' for i in sq["issues"]))
if (h := load("sonarqube/hotspots.json")) is not None:
    add("SonarQube", "security hotspots",
        collections.Counter(x["vulnerabilityProbability"] for x in h.get("hotspots", [])))
if dep := load("dependabot/alerts.json"):
    unique = {(a["package"].lower(), a["id"]): a["severity"] for a in dep if a["state"] == "open"}
    add("Dependabot", "otvoreni alerti (jedinstveni)", collections.Counter(unique.values()))
junit = D / "pytest" / "junit.xml"
if junit.exists():
    # samo brojevi iz zaglavlja <testsuite ...>, bez XML parsera
    head = re.search(r"<testsuite\b[^>]*>", junit.read_text(encoding="utf-8")).group(0)
    attr = {k: int(v) for k, v in re.findall(r'\b(tests|failures|errors)="(\d+)"', head)}
    total, failed = attr["tests"], attr["failures"] + attr["errors"]
    add("pytest", "testovi", collections.Counter({"pao": failed, "prošao": total - failed}))
napadi = D / "napadi" / "sve.txt"
if napadi.exists():
    add("Skripte napada", "9 napada",
        collections.Counter(re.findall(r"REZULTAT \S+: (RANJIVO|ZAŠTIĆENO|NIJE IZVEDENO)",
                                       napadi.read_text(encoding="utf-8"))))
curl_md = D / "rucni" / "curl.md"
if curl_md.exists():
    text = curl_md.read_text(encoding="utf-8")
    add("Ručni testovi", "WSTG (curl)",
        collections.Counter({"prošao": text.count("| prošao |"), "pao": text.count("| **PAO** |")}))
alerts = D / "nadzor" / "alerts.log"
if alerts.exists():
    add("Nadzor", "alarmi", collections.Counter(
        "pravilo " + json.loads(line)["rule"] for line in alerts.read_text().splitlines() if line))

lines = [f"# Sažetak nalaza: {VER}", "", "| Alat | Izvještaj | Ukupno | Po ozbiljnosti |",
         "|---|---|---|---|"]
for tool, report, counts, total in rows:
    detail = ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) or "–"
    lines.append(f"| {tool} | {report} | {total} | {detail} |")
(D / "sazetak.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
(D / "sazetak.json").write_text(json.dumps(
    [{"alat": t, "izvjestaj": r, "ukupno": n, "po_ozbiljnosti": c} for t, r, c, n in rows],
    ensure_ascii=False, indent=1), encoding="utf-8")
print("\n".join(lines))
