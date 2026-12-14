#!/usr/bin/env bash
# Lokalno pokretanje alata iz pipelinea (iste verzije i postavke), izvještaji u reports/VERZIJA/.
#   scripts/skeniranje/staticki.sh v1
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT" || exit 2
VERZIJA=${1:?navedi verziju, npr. v1}
OUT=reports/$VERZIJA
mkdir -p "$OUT"/{gitleaks,semgrep,bandit,trivy,pytest}

# iste slike kao u .github/workflows/security.yml
eval "$(grep -E '^  (GITLEAKS|SEMGREP|BANDIT|TRIVY|ZAP)_IMAGE:' .github/workflows/security.yml \
        | sed -E 's/^  ([A-Z_]+): (.*)$/\1=\2/')"

echo "== Gitleaks (cijela povijest Gita)"
docker run --rm -v "$PWD:/repo" -w /repo \
  -e GIT_CONFIG_COUNT=1 -e GIT_CONFIG_KEY_0=safe.directory -e GIT_CONFIG_VALUE_0='*' \
  "$GITLEAKS_IMAGE" git /repo --config /repo/.gitleaks.toml --no-banner --redact --exit-code 0 \
  --report-format json --report-path "$OUT/gitleaks/gitleaks.json" 2>&1 | tail -1

echo "== Semgrep"
docker run --rm -v "$PWD:/src" -w /src "$SEMGREP_IMAGE" semgrep scan \
  --config p/python --config p/flask --config p/owasp-top-ten --config p/secrets \
  --metrics=off --exclude reports --quiet \
  --json --output "$OUT/semgrep/semgrep.json" --text-output="$OUT/semgrep/semgrep.txt"

echo "== Bandit"
for fmt in json txt; do
  docker run --rm -v "$PWD:/src" -w /src "$BANDIT_IMAGE" -r . -x ./tests,./reports,./.git \
    -f "$fmt" -o "$OUT/bandit/bandit.$fmt" --exit-zero -q
done

echo "== Trivy (ovisnosti, slika, Dockerfile)"
docker compose build -q app
trivy() { docker run --rm -v trivy-cache:/root/.cache/ -v "$PWD:/src" -w /src \
            -v /var/run/docker.sock:/var/run/docker.sock "$TRIVY_IMAGE" --quiet "$@"; }
for fmt in json table; do
  ext=$([ "$fmt" = json ] && echo json || echo txt)
  trivy fs --scanners vuln --format "$fmt" -o "$OUT/trivy/trivy-ovisnosti.$ext" /src
  trivy image --format "$fmt" -o "$OUT/trivy/trivy-slika.$ext" sis-projekt-app:local
  trivy config --format "$fmt" -o "$OUT/trivy/trivy-dockerfile.$ext" /src
done

echo "== pytest"
PYTEST_OUT="$ROOT/$OUT/pytest" docker compose -f docker-compose.test.yml run --rm -T tests \
  > "$OUT/pytest/pytest.txt" 2>&1
tail -1 "$OUT/pytest/pytest.txt"
docker compose -f docker-compose.test.yml down -v >/dev/null 2>&1

echo "== skripte napada"
mkdir -p "$OUT/napadi"
scripts/napadi/sve.sh > "$OUT/napadi/sve.txt" 2>&1
sed -n '/SAŽETAK/,$p' "$OUT/napadi/sve.txt"
exit 0
