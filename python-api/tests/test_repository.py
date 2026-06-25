from datetime import datetime, timezone

from app.models import RecordIn
from app.repository import InMemoryRecordRepository


def make_record(record_id: str, category: str, region: str, score: float) -> RecordIn:
    return RecordIn(
        id=record_id,
        category=category,
        region=region,
        source_system="billing",
        event_time=datetime(2026, 6, 1, tzinfo=timezone.utc),
        score=score,
        title=f"{category} {region} indexed record",
        payload={"score": score},
    )


def test_filters_and_aggregates_records():
    repo = InMemoryRecordRepository()
    repo.upsert_many(
        [
            make_record("rec-1", "payments", "west", 91.2),
            make_record("rec-2", "orders", "east", 77.5),
            make_record("rec-3", "payments", "west", 96.1),
        ]
    )

    assert len(repo.list_records(region="west", category="payments")) == 2
    assert repo.list_records(search="indexed", limit=1)[0].id in {"rec-1", "rec-2", "rec-3"}
    assert repo.aggregate("category").buckets == {"payments": 2, "orders": 1}

