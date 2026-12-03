"""Generate a reproducible synthetic funnel, or assemble its BigQuery version."""

import argparse
import csv
from pathlib import Path
from random import Random
import sqlite3

ROOT = Path(__file__).resolve().parent
STEPS = ("view_item", "add_to_cart", "begin_checkout", "purchase")


def synthetic_events():
    rng = Random(42)
    segments = (
        ("desktop", 160, (0.65, 0.75, 0.72)),
        ("mobile", 240, (0.54, 0.65, 0.46)),
    )
    for device, session_count, continuation in segments:
        for index in range(session_count):
            session_id = f"{device}-{index}"
            event_time = (1_700_000_000 + 2_000 * index) * 1_000_000
            yield session_id, device, STEPS[0], event_time, 1
            for stage, probability in zip(STEPS[1:], continuation):
                if rng.random() >= probability:
                    break
                event_time += rng.randint(15, 120) * 1_000_000
                yield session_id, device, stage, event_time, 1


def query_funnel(events):
    with sqlite3.connect(":memory:") as db:
        db.execute(
            """CREATE TABLE events (
                session_id TEXT NOT NULL, device TEXT NOT NULL, event_name TEXT NOT NULL,
                event_micros INTEGER NOT NULL, entry_eligible INTEGER NOT NULL
            )"""
        )
        db.executemany("INSERT INTO events VALUES (?, ?, ?, ?, ?)", events)
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute((ROOT / "sql/funnel.sql").read_text())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bigquery-sql", action="store_true", help="Print the BigQuery version")
    args = parser.parse_args()
    if args.bigquery_sql:
        source = (ROOT / "sql/ga4_source.sql").read_text().rstrip()
        funnel = (ROOT / "sql/funnel.sql").read_text()
        print(source + ",\n" + funnel[funnel.index("distinct_events AS"):], end="")
        return

    rows = query_funnel(synthetic_events())
    path = ROOT / "results/funnel.csv"
    with path.open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(f"{row['segment']:>7}: {row['views']:>3} viewed, {row['carts']:>3} carted, "
              f"{row['checkouts']:>3} started checkout, {row['purchases']:>3} purchased"
              f" ({row['end_to_end_pct']:.2f}% of views)")
    print(f"Saved {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
