"""Summarize equally spaced synthetic checks over one shared observation window."""
import csv
from collections import defaultdict
from pathlib import Path


def summarize(rows):
    checks = defaultdict(dict)
    for row in rows:
        service = row["service"].strip()
        tick = int(row["tick"])
        result = row["result"]
        if not service or tick < 1 or result not in ("up", "down"):
            raise ValueError("Invalid service, tick or result")
        if tick in checks[service]:
            raise ValueError("Duplicate sample")
        checks[service][tick] = result
    if not checks:
        raise ValueError("No samples")
    start = min(min(series) for series in checks.values())
    stop = max(max(series) for series in checks.values())
    report = {}
    for service, series in sorted(checks.items()):
        longest = streak = passed = 0
        last = None
        for tick, result in sorted(series.items()):
            if result == "up":
                passed += 1
                streak = 0
            else:
                streak = streak + 1 if last == tick - 1 else 1
                longest = max(longest, streak)
            last = tick
        missing = stop - start + 1 - len(series)
        report[service] = (passed, len(series) - passed, missing, longest)
    return report


if __name__ == "__main__":
    with Path(__file__).with_name("checks.csv").open(newline="") as stream:
        totals = summarize(csv.DictReader(stream))
    print("service passed failed missing longest_failure_run")
    for name, counts in totals.items():
        print(name, *counts)
