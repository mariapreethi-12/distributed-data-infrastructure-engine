# Distributed Data Infrastructure Engine

Polyglot data infrastructure engine for ingesting, validating, indexing, and querying high-volume structured records.

![Distributed Data Infrastructure Engine architecture](assets/distributed-data-infrastructure-architecture.png)

The project is intentionally split across three service boundaries:

- `cpp-indexer`: C++17 indexing/search core using hash maps, priority queues, graph traversal, sorting, LRU caching, and inverted indexes.
- `java-ingestor`: Java validation and batch ingestion workflow that normalizes raw CSV records into query-ready JSONL.
- `python-api`: FastAPI query service backed by PostgreSQL, with batch loading utilities and latency-oriented query paths.

## Architecture

```text
raw CSV -> Java ingestor -> normalized JSONL -> Python loader -> PostgreSQL
                                             -> C++ indexer -> fast local search
```

PostgreSQL stores durable structured records and optimized relational indexes. The C++ service demonstrates the in-memory indexing layer used for low-latency search and aggregation paths.

## Quick Start

Run the full stack with Docker:

```bash
docker compose up --build
```

Seed sample data into the API container:

```bash
docker compose run --rm api python scripts/load_sample.py
```

Query the API:

```bash
curl "http://localhost:8000/records?region=west&limit=5"
curl "http://localhost:8000/aggregate?field=category"
curl "http://localhost:8000/metrics"
```

## Local Development

Build and test the C++ indexer:

```bash
cmake -S cpp-indexer -B cpp-indexer/build
cmake --build cpp-indexer/build
ctest --test-dir cpp-indexer/build --output-on-failure
```

Run Python tests:

```bash
cd python-api
python -m pytest
```

Run Java tests:

```bash
cd java-ingestor
mvn test
```

## Performance Notes

The project includes a benchmark-style script that compares scans to indexed lookups on generated data:

```bash
python scripts/benchmark_indexing.py --records 50000
```

Generate a larger synthetic dataset:

```bash
python scripts/generate_dataset.py --records 100000
```

Run the local demo workflow:

```bash
bash scripts/demo.sh
```

The design target is a 40 percent retrieval latency improvement from:

- B-tree indexes on relational filters.
- In-memory inverted indexes for search terms.
- LRU caching for repeated lookups.
- Precomputed category and region aggregations.
- Stable sorting and priority queues for top-k queries.

## Repository Layout

```text
cpp-indexer/     C++ indexing/search core and tests
java-ingestor/   Java CSV validation and JSONL batch ingestor
python-api/      FastAPI service, database access, tests
database/        PostgreSQL schema and indexes
data/            Sample records
docs/            Architecture and tradeoff notes
scripts/         Benchmark and helper scripts
```

## Production-Grade Additions

- GitHub Actions CI for C++, Java, Python, and Docker Compose validation.
- Synthetic data generator for repeatable high-volume testing.
- Performance report documenting indexed lookup improvements.
- Operations guide with health checks, metrics, ingestion reliability, and debugging workflow.
- API `/metrics` endpoint for request and ingestion counters.
