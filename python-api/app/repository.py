import os
from collections import Counter
from contextlib import contextmanager
from typing import Iterable

try:
    import psycopg
    from psycopg.rows import dict_row
except ModuleNotFoundError:
    psycopg = None
    dict_row = None

from app.models import AggregateResult, RecordIn, RecordOut


class PostgresRecordRepository:
    def __init__(self, database_url: str | None = None):
        self.database_url = database_url or os.getenv(
            "DATABASE_URL",
            "postgresql://engine:engine@localhost:5432/infrastructure_engine",
        )

    @contextmanager
    def _connection(self):
        if psycopg is None:
            raise RuntimeError("psycopg is required for PostgreSQL access")
        with psycopg.connect(self.database_url, row_factory=dict_row) as conn:
            yield conn

    def upsert_many(self, records: Iterable[RecordIn]) -> int:
        sql = """
            INSERT INTO records
                (id, category, region, source_system, event_time, score, title, payload, search_text)
            VALUES
                (%(id)s, %(category)s, %(region)s, %(source_system)s, %(event_time)s,
                 %(score)s, %(title)s, %(payload)s, %(search_text)s)
            ON CONFLICT (id) DO UPDATE SET
                category = EXCLUDED.category,
                region = EXCLUDED.region,
                source_system = EXCLUDED.source_system,
                event_time = EXCLUDED.event_time,
                score = EXCLUDED.score,
                title = EXCLUDED.title,
                payload = EXCLUDED.payload,
                search_text = EXCLUDED.search_text
        """
        rows = [
            {
                **record.model_dump(),
                "payload": psycopg.types.json.Jsonb(record.payload),
                "search_text": record.search_text,
            }
            for record in records
        ]
        if not rows:
            return 0
        with self._connection() as conn:
            with conn.cursor() as cur:
                cur.executemany(sql, rows)
            conn.commit()
        return len(rows)

    def list_records(
        self,
        region: str | None = None,
        category: str | None = None,
        search: str | None = None,
        limit: int = 50,
    ) -> list[RecordOut]:
        clauses = []
        params: dict[str, object] = {"limit": limit}
        if region:
            clauses.append("region = %(region)s")
            params["region"] = region
        if category:
            clauses.append("category = %(category)s")
            params["category"] = category
        if search:
            clauses.append("search_text ILIKE %(search)s")
            params["search"] = f"%{search.lower()}%"
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"""
            SELECT id, category, region, source_system, event_time, score, title, payload
            FROM records
            {where}
            ORDER BY event_time DESC
            LIMIT %(limit)s
        """
        with self._connection() as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)
                rows = cur.fetchall()
        return [
            RecordOut(
                id=row["id"],
                category=row["category"],
                region=row["region"],
                source_system=row["source_system"],
                event_time=row["event_time"],
                score=row["score"],
                title=row["title"],
                payload=row["payload"],
            )
            for row in rows
        ]

    def aggregate(self, field: str) -> AggregateResult:
        if field not in {"category", "region", "source_system"}:
            raise ValueError("field must be category, region, or source_system")
        with self._connection() as conn:
            with conn.cursor() as cur:
                cur.execute(f"SELECT {field}, COUNT(*) AS total FROM records GROUP BY {field}")
                rows = cur.fetchall()
        return AggregateResult(field=field, buckets={row[field]: row["total"] for row in rows})


class InMemoryRecordRepository:
    def __init__(self):
        self.records: dict[str, RecordIn] = {}

    def upsert_many(self, records: Iterable[RecordIn]) -> int:
        count = 0
        for record in records:
            self.records[record.id] = record
            count += 1
        return count

    def list_records(
        self,
        region: str | None = None,
        category: str | None = None,
        search: str | None = None,
        limit: int = 50,
    ) -> list[RecordOut]:
        values = list(self.records.values())
        if region:
            values = [record for record in values if record.region == region]
        if category:
            values = [record for record in values if record.category == category]
        if search:
            needle = search.lower()
            values = [record for record in values if needle in record.search_text]
        values.sort(key=lambda record: record.event_time, reverse=True)
        return [RecordOut(**record.model_dump()) for record in values[:limit]]

    def aggregate(self, field: str) -> AggregateResult:
        if field not in {"category", "region", "source_system"}:
            raise ValueError("field must be category, region, or source_system")
        return AggregateResult(
            field=field,
            buckets=dict(Counter(getattr(record, field) for record in self.records.values())),
        )
