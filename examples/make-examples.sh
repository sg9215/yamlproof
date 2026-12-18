#!/usr/bin/env bash
# Regenerate every committed example artifact from the fixtures with
# the committed engine. Byte-replayable: running this twice produces
# identical bytes, which CI proves.
set -euo pipefail
cd "$(dirname "$0")/.."

mkdir -p examples/reports
rm -f examples/reports/*.md examples/reports/*.json
rm -f examples/fixtures/norway.yaml.proof.yaml

for stem in norway broken-structure hostile clean; do
  python3 yamlproof.py audit "examples/fixtures/$stem.yaml" \
    -o "examples/reports/$stem.report.md" \
    --report-json "examples/reports/$stem.report.json" > /dev/null \
    || true
done

# the consent repair of the coercion showcase: the repaired copy plus
# the receipt (before/after verdicts) are both committed
python3 yamlproof.py repair examples/fixtures/norway.yaml --yes \
  -o examples/fixtures/norway.yaml.proof.yaml \
  > examples/reports/norway.repair.md || true

echo "examples regenerated"
