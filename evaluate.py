"""Tests AI 1 on the sample tickets and prints how often it was right."""

import csv
from pathlib import Path

import agents

FILE = Path(__file__).parent / "data" / "tickets.csv"


def main():
    with FILE.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    category = urgency = 0
    for number, row in enumerate(rows, 1):
        print(f"Ticket {number} of {len(rows)}...", flush=True)
        answer = agents.sort_ticket(row["ticket"])
        category += answer["category"] == row["category"]
        urgency += answer["urgency"] == row["urgency"]
        if answer["category"] != row["category"]:
            print(f"WRONG: {row['ticket']}\n  expected {row['category']}, got {answer['category']}")
    print(f"\nCategory correct: {category} of {len(rows)} ({category / len(rows):.0%})")
    print(f"Urgency correct:  {urgency} of {len(rows)} ({urgency / len(rows):.0%})")


if __name__ == "__main__":
    main()
