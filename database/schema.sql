CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE TABLE IF NOT EXISTS records (
    id TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    region TEXT NOT NULL,
    source_system TEXT NOT NULL,
    event_time TIMESTAMPTZ NOT NULL,
    score DOUBLE PRECISION NOT NULL CHECK (score >= 0),
    title TEXT NOT NULL,
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    search_text TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_records_region_category ON records (region, category);
CREATE INDEX IF NOT EXISTS idx_records_event_time ON records (event_time DESC);
CREATE INDEX IF NOT EXISTS idx_records_score ON records (score DESC);
CREATE INDEX IF NOT EXISTS idx_records_payload_gin ON records USING GIN (payload);
CREATE INDEX IF NOT EXISTS idx_records_search_trgm ON records USING GIN (search_text gin_trgm_ops);

CREATE TABLE IF NOT EXISTS ingestion_audit (
    batch_id UUID PRIMARY KEY,
    record_count INTEGER NOT NULL,
    rejected_count INTEGER NOT NULL,
    started_at TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ NOT NULL,
    notes TEXT NOT NULL DEFAULT ''
);
