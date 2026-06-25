#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

python scripts/generate_dataset.py --records 10000 \
  --jsonl data/generated_records.jsonl \
  --csv data/generated_records.csv

python scripts/benchmark_indexing.py --records 50000

if command -v cmake >/dev/null 2>&1; then
  cmake -S cpp-indexer -B cpp-indexer/build
  cmake --build cpp-indexer/build
  ctest --test-dir cpp-indexer/build --output-on-failure
fi

if command -v mvn >/dev/null 2>&1; then
  (cd java-ingestor && mvn test)
fi

PYTHONPATH=python-api python -m unittest discover -s python-api/tests -p '*unittest.py'

docker compose config --quiet

echo "demo_status=ok"

