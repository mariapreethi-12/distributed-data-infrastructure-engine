import json
from pathlib import Path

from app.models import RecordIn
from app.repository import PostgresRecordRepository


def main() -> None:
    path = Path("/app/data/sample_records.jsonl")
    records = [RecordIn(**json.loads(line)) for line in path.read_text().splitlines() if line]
    count = PostgresRecordRepository().upsert_many(records)
    print(f"loaded={count}")


if __name__ == "__main__":
    main()

