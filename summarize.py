"""
summarize.py - turn results/users_*_stats.csv into markdown tables.

    python summarize.py

Reads Locust's own percentile columns. Nothing is averaged across runs:
every row comes from exactly one run.
"""
import csv
from pathlib import Path

RESULTS = Path(__file__).parent / "results"


def load(path):
    with open(path, newline="") as f:
        return {row["Name"]: row for row in csv.DictReader(f)}


def table(row_name):
    lines = ["| Users | Requests | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) "
             "| Mean (ms) | Error rate |",
             "|---|---|---|---|---|---|---|---|"]
    for path in sorted(RESULTS.glob("users_*_stats.csv")):
        users = int(path.name.split("_")[1])
        row = load(path).get(row_name)
        if row is None:
            continue
        n = int(row["Request Count"])
        fails = int(row["Failure Count"])
        lines.append(
            f"| {users} | {n} | {float(row['Requests/s']):.1f} | {row['50%']} | {row['95%']} "
            f"| {row['99%']} | {float(row['Average Response Time']):.0f} "
            f"| {100 * fails / n:.2f}% |")
    return "\n".join(lines)


if __name__ == "__main__":
    out = ["## All requests (Aggregated)", "", table("Aggregated"), "",
           "## GET /items only (the operation named in the requirement)", "",
           table("GET /items"), ""]
    text = "\n".join(out)
    (RESULTS / "results_table.md").write_text(text)
    print(text)
