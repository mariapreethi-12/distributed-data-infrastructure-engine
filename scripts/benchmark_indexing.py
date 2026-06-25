import argparse
import random
import time
from collections import defaultdict


def build_records(count: int) -> list[dict]:
    categories = ["payments", "orders", "inventory", "support"]
    regions = ["west", "east", "central", "south"]
    return [
        {
            "id": f"rec-{idx:07d}",
            "category": random.choice(categories),
            "region": random.choice(regions),
            "score": random.random() * 100,
        }
        for idx in range(count)
    ]


def timed(fn):
    start = time.perf_counter()
    value = fn()
    return value, time.perf_counter() - start


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--records", type=int, default=50000)
    args = parser.parse_args()

    records = build_records(args.records)
    index = defaultdict(list)
    for record in records:
        index[(record["region"], record["category"])].append(record)

    target = ("west", "payments")
    scan_result, scan_seconds = timed(
        lambda: [r for r in records if (r["region"], r["category"]) == target]
    )
    indexed_result, indexed_seconds = timed(lambda: list(index[target]))
    improvement = 0 if scan_seconds == 0 else (scan_seconds - indexed_seconds) / scan_seconds * 100

    print(f"records={args.records}")
    print(f"scan_matches={len(scan_result)} scan_seconds={scan_seconds:.6f}")
    print(f"indexed_matches={len(indexed_result)} indexed_seconds={indexed_seconds:.6f}")
    print(f"lookup_improvement={improvement:.2f}%")


if __name__ == "__main__":
    main()

