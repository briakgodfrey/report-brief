import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()

SYSTEM = (
    "You summarize weekly delivery reports for an operations manager. "
    "Write 3 to 5 short sentences in plain English. "
    "Lead with the most important problem. "
    "Only use numbers that appear in the data; never estimate or invent figures."
)

def summarize(csv_text: str) -> str:
    client = anthropic.Anthropic()
    message = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=400,
        system=SYSTEM,
        messages=[{"role": "user", "content": f"Weekly report:\n\n{csv_text}"}],
    )
    return "".join(b.text for b in message.content if b.type == "text")

if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "data/week_01.csv")
    print(summarize(path.read_text()))
