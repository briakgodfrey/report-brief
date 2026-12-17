# report-brief

A small Python tool that turns a weekly delivery report into a few plain-English sentences, and then checks whether those sentences can be trusted.

## Why I built this

In my operations job I read route reports every day. The numbers are all there, but the person who needs them usually wants one thing: what went wrong this week, and where should I look first?

An LLM can write that summary in seconds. The part I cared about more was the second question: how do I know the summary is right? A confident summary with one made-up number is worse than no summary at all. So this project is half summarizer, half evaluation.

All of the data here is made up.

## What it does

`summarize.py` sends a weekly report (CSV) to the Claude API and asks for 3 to 5 sentences that lead with the biggest problem and only use numbers from the data.

`eval.py` runs that summary several times on each test week and checks two things:

1. **No invented numbers.** Every number in the summary, written as digits or as words ("three"), has to appear in the data.
2. **Right priority.** The first sentence has to name the worst route, which the code figures out on its own from completion rates. If routes tie, either one counts. If every route was perfect, there's no worst route to name.

It runs each week more than once because the model doesn't give the same answer every time. One good run doesn't tell you much.

## Test weeks

| File | What it tests |
| --- | --- |
| `week_01.csv` | A normal week with one clear problem route |
| `week_02_perfect.csv` | Every stop completed, nothing to flag |
| `week_03_tie.csv` | Two routes tied for worst |

## Run it

```
python3 -m venv .venv
source .venv/bin/activate
pip install anthropic python-dotenv
```

Add your API key to a `.env` file (it's in `.gitignore`):

```
ANTHROPIC_API_KEY=your-key
```

Then:

```
python summarize.py                     # one summary of week 1
python eval.py                          # every test week, 2 runs each
python eval.py data/week_03_tie.csv 5   # one week, 5 runs
```

## What it doesn't catch yet

I'd rather be upfront about this than have someone find it:

- The number check only confirms a number appears *somewhere* in the data, not that it belongs to the right route. "R01 had 3 late stops" would pass because 3 shows up on another row.
- It doesn't judge writing quality. One run repeated itself ("R01 and R05 had no issues") and still passed, because it was accurate.
- Three test weeks is a start, not a full evaluation set.

Next I'd tie each number back to its route and column, and add weeks with missing data and messy notes.

## Things I ran into

- My first version read `message.content[0].text`, which broke when the response started with a thinking block instead of text. Now it keeps only the text blocks.
- The first number check only read digits, so "one late stop" slipped past it. Spelled-out numbers are checked now too.
