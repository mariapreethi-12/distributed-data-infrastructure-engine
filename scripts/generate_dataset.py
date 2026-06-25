import argparse
import csv
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


CATEGORIES = ["payments", "orders", "inventory", "support", "risk", "shipping"]
REGIONS = ["west", "east", "central", "south"]
SOURCES = ["billing", "checkout", "warehouse", "crm", "fraud", "fulfillment"]
NOUNS = ["latency", "conversion", "replenishment", "eligibility", "scoring", "routing"]
VERBS = ["refresh", "prediction", "backfill", "recovery", "spike", "rollup"]


def build_record(idx: int, start: datetime) -> dict:
    category = random.choice(CATEGORIES)
    region = random.choice(REGIONS)
    source = random.choice(SOURCES)
    event_time = start + timedelta(seconds=idx * random.randint(1, 7))
    title = f"{category.title()} {random.choice(NOUNS)} {random.choice(VERBS)}"
    score = round(random.uniform(1, 100), 2)
    return {
        "id": f"rec-{idx:08d}",
        "category": category,
        "region": region,
        "source_system": source,
        "event_time": event_time.isoformat().replace("+00:00", "Z"),
        "score": score,
        "title": title,
        "payload": {
            "partition": f"{region}-{category}",
            "sequence": idx,
            "quality_score": score,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic infrastructure records.")
    parser.add_argument("--records", type=int, default=10000)
    parser.add_argument("--jsonl", type=Path, default=Path("data/generated_records.jsonl"))
    parser.add_argument("--csv", type=Path, default=Path("data/generated_records.csv"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)
    args.jsonl.parent.mkdir(parents=True, exist_ok=True)
    args.csv.parent.mkdir(parents=True, exist_ok=True)

    start = datetime(2026, 6, 1, tzinfo=timezone.utc)
    records = [build_record(idx, start) for idx in range(1, args.records + 1)]

    with args.jsonl.open("w", encoding="utf-8") as jsonl_file:
        for record in records:
            jsonl_file.write(json.dumps(record, separators=(",", ":")) + "\n")

    with args.csv.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=["id", "category", "region", "source_system", "event_time", "score", "title"],
        )
        writer.writeheader()
        for record in records:
            writer.writerow({key: record[key] for key in writer.fieldnames})

    print(f"generated_jsonl={args.jsonl}")
    print(f"generated_csv={args.csv}")
    print(f"records={len(records)}")


if __name__ == "__main__":
    main()

