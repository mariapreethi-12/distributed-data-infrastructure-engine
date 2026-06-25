import unittest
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


class InMemoryRepositoryTest(unittest.TestCase):
    def test_filters_and_aggregates_records(self):
        repo = InMemoryRecordRepository()
        repo.upsert_many(
            [
                make_record("rec-1", "payments", "west", 91.2),
                make_record("rec-2", "orders", "east", 77.5),
                make_record("rec-3", "payments", "west", 96.1),
            ]
        )

        self.assertEqual(len(repo.list_records(region="west", category="payments")), 2)
        self.assertIn(repo.list_records(search="indexed", limit=1)[0].id, {"rec-1", "rec-2", "rec-3"})
        self.assertEqual(repo.aggregate("category").buckets, {"payments": 2, "orders": 1})


if __name__ == "__main__":
    unittest.main()

