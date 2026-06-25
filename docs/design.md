# System Design

## Goals

- Ingest structured records from batch feeds.
- Reject malformed records before they reach storage.
- Maintain query-ready relational and in-memory indexes.
- Support search, filtering, aggregation, and top-k retrieval.
- Keep service boundaries explicit for scalability and debugging.

## Components

### Java Ingestor

The Java ingestor owns CSV parsing, field validation, normalization, and rejection reporting. It emits JSONL so downstream jobs can stream records without loading a full batch into memory.

### Python API

The API owns PostgreSQL reads/writes, health checks, aggregate endpoints, and request-level validation. It uses parameterized SQL and relational indexes for common filters.

### C++ Indexer

The C++ indexer owns in-memory lookup paths. It builds:

- `unordered_map` primary-key lookup.
- Region/category compound buckets.
- Inverted term index for text search.
- LRU cache for hot queries.
- Priority queue for top-k scoring.
- Graph traversal over source-system relationships.

## Tradeoffs

- PostgreSQL remains the source of truth because it provides durability, constraints, and operational visibility.
- C++ indexing adds complexity, but isolates latency-sensitive CPU work.
- JSONL is simple and streamable, but schema evolution needs versioned validation rules.
- Docker Compose is sufficient for local development; production deployment would split services across independently scaled containers.

## Fault Tolerance

- Validation rejects bad records before persistence.
- Database constraints prevent duplicate IDs and invalid scores.
- Services expose health endpoints for orchestration.
- Batch ingestion audit rows track accepted and rejected counts.

