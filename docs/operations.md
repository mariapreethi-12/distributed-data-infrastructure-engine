# Operations Guide

## Health Checks

The API exposes:

- `GET /health`: service liveness.
- `GET /metrics`: simple Prometheus-style counters and request timing.

Docker Compose also checks PostgreSQL readiness with `pg_isready` before starting API traffic.

## Ingestion Reliability

The Java ingestor validates every record before it reaches storage. Invalid rows are skipped and counted. In production, the rejected rows can be routed to a dead-letter file for replay and debugging.

Recommended production behavior:

- Include a batch ID on every ingest run.
- Persist accepted and rejected counts in `ingestion_audit`.
- Write rejected rows to immutable object storage.
- Make loads idempotent with `ON CONFLICT` upserts.
- Use structured logs with batch ID, record ID, and rejection reason.

## Debugging Workflow

1. Validate service config:

   ```bash
   docker compose config --quiet
   ```

2. Generate a reproducible dataset:

   ```bash
   python scripts/generate_dataset.py --records 50000
   ```

3. Run benchmark:

   ```bash
   python scripts/benchmark_indexing.py --records 50000
   ```

4. Inspect PostgreSQL query plans for slow filters:

   ```sql
   EXPLAIN ANALYZE
   SELECT *
   FROM records
   WHERE region = 'west' AND category = 'payments'
   ORDER BY event_time DESC
   LIMIT 50;
   ```

