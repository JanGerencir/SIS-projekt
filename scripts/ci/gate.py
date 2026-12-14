"""Security gate nad izvještajem alata (Z-20). Ispisuje sažetak i vraća 1 ako ima blokirajućih nalaza.

  gate.py semgrep semgrep.json   blokira nalaz razine ERROR (u novijem Semgrepu i HIGH, CRITICAL)
  gate.py bandit bandit.json     blokira nalaz visoke ozbiljnosti (HIGH)
  gate.py zap zap.json           blokira upozorenje razine High
"""
import json
import sys
from collections import Counter
from pathlib import Path

REPORTS_DIR = Path("reports").resolve()


SEMGREP_BLOCKING = {"ERROR", "HIGH", "CRITICAL"}


def semgrep(report):
    results = report.get("results", [])
    counts = Counter(r["extra"]["severity"] for r in results)
    blocking = [f'{r["path"]}:{r["start"]["line"]} {r["check_id"]}'
                for r in results if r["extra"]["severity"] in SEMGREP_BLOCKING]
    return counts, blocking


def bandit(report):
    results = report.get("results", [])
    counts = Counter(r["issue_severity"] for r in results)
    blocking = [f'{r["filename"]}:{r["line_number"]} {r["test_id"]} {r["issue_text"]}'
                for r in results if r["issue_severity"] == "HIGH"]
    return counts, blocking


def zap(report):
    names = {"0": "Informational", "1": "Low", "2": "Medium", "3": "High"}
    alerts = [a for site in report.get("site", []) for a in site.get("alerts", [])]
    counts = Counter(names.get(a["riskcode"], a["riskcode"]) for a in alerts)
    blocking = [f'{a["pluginid"]} {a["alert"]}' for a in alerts if a["riskcode"] == "3"]
    return counts, blocking


def main():
    tools = {"semgrep": semgrep, "bandit": bandit, "zap": zap}
    tool = sys.argv[1]
    path = Path(sys.argv[2]).resolve()
    if tool not in tools or not path.is_relative_to(REPORTS_DIR):
        print("upotreba: gate.py semgrep|bandit|zap reports/<izvještaj>.json")
        return 2
    report = json.loads(path.read_text(encoding="utf-8"))
    counts, blocking = tools[tool](report)
    print(f"{tool}: nalazi po ozbiljnosti: {dict(counts) or 'nema'}")
    for item in blocking:
        print(f"  BLOKIRA: {item}")
    if blocking:
        print(f"{tool}: security gate PAO ({len(blocking)} blokirajućih nalaza)")
        return 1
    print(f"{tool}: security gate prošao")
    return 0


if __name__ == "__main__":
    sys.exit(main())
