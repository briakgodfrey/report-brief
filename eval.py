import csv
import re
import sys
from pathlib import Path

from summarize import summarize

ROUTE_ID = re.compile(r"\bR\d+\b")
NUMBER = re.compile(r"\d+(?:\.\d+)?")
WORD_NUMBERS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
    "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
}
WORD_NUMBER = re.compile(r"\b(" + "|".join(WORD_NUMBERS) + r")\b", re.IGNORECASE)


def numbers_in(text: str) -> set[float]:
    """Every number in the text, written as digits or as words, ignoring route IDs."""
    text = ROUTE_ID.sub("", text)
    found = {float(n) for n in NUMBER.findall(text)}
    found |= {float(WORD_NUMBERS[w.lower()]) for w in WORD_NUMBER.findall(text)}
    return found


def worst_routes(csv_text: str) -> set[str]:
    """Routes tied for the lowest completion rate. Empty if every stop was completed."""
    rows = list(csv.DictReader(csv_text.splitlines()))
    rates = {r["route"]: int(r["completed_stops"]) / int(r["planned_stops"]) for r in rows}
    lowest = min(rates.values())
    if lowest == 1:
        return set()
    return {route for route, rate in rates.items() if rate == lowest}


def evaluate(csv_text: str, summary: str) -> list[str]:
    problems = []
    unknown = numbers_in(summary) - numbers_in(csv_text)
    if unknown:
        problems.append(f"Numbers not in the data: {sorted(unknown)}")
    first_sentence = summary.split(". ")[0]
    expected = worst_routes(csv_text)
    if expected and not any(route in first_sentence for route in expected):
        problems.append(f"First sentence should lead with one of {sorted(expected)}")
    return problems


def run_file(path: Path, runs: int) -> int:
    csv_text = path.read_text()
    passed = 0
    print(f"\n=== {path.name} ===")
    for i in range(1, runs + 1):
        summary = summarize(csv_text)
        problems = evaluate(csv_text, summary)
        passed += not problems
        print(f"\nRun {i}: {'PASS' if not problems else 'FAIL'}\n{summary}")
        for p in problems:
            print(f"  - {p}")
    return passed


if __name__ == "__main__":
    files = [Path(sys.argv[1])] if len(sys.argv) > 1 else sorted(Path("data").glob("*.csv"))
    runs = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    total = sum(run_file(f, runs) for f in files)
    print(f"\n{total}/{len(files) * runs} runs passed")
