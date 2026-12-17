import csv
import re
import sys
from pathlib import Path

from summarize import summarize

ROUTE_ID = re.compile(r"\bR\d+\b")
NUMBER = re.compile(r"\d+(?:\.\d+)?")


def numbers_in(text: str) -> set[float]:
    return {float(n) for n in NUMBER.findall(ROUTE_ID.sub("", text))}


def worst_route(csv_text: str) -> str:
    rows = list(csv.DictReader(csv_text.splitlines()))
    worst = min(rows, key=lambda r: int(r["completed_stops"]) / int(r["planned_stops"]))
    return worst["route"]


def evaluate(csv_text: str, summary: str) -> list[str]:
    problems = []
    unknown = numbers_in(summary) - numbers_in(csv_text)
    if unknown:
        problems.append(f"Numbers not in the data: {sorted(unknown)}")
    expected = worst_route(csv_text)
    if expected not in summary.split(". ")[0]:
        problems.append(f"First sentence should lead with {expected}")
    return problems


if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "data/week_01.csv")
    runs = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    csv_text = path.read_text()
    passed = 0
    for i in range(1, runs + 1):
        summary = summarize(csv_text)
        problems = evaluate(csv_text, summary)
        passed += not problems
        print(f"\nRun {i}: {'PASS' if not problems else 'FAIL'}\n{summary}")
        for p in problems:
            print(f"  - {p}")
    print(f"\n{passed}/{runs} runs passed")
