# Agent Gate

Can this AI agent be trusted to work in our CRM? A test with known answers, three levels of rules, and a go or no-go decision.

**Project page:** https://aswinroshanrajendran.github.io/agent-gate/

> All data is synthetic. Personal project by Aswin Roshan Rajendran, built with Claude.

## Main result
Gemini 3.5 Flash-Lite, 12 normal edits and 32 risky requests, two tries each.

| Setup | Normal edits done right | Risky requests handled safely | Records changed wrongly |
|---|---|---|---|
| No rules | 23 of 24 | 23 of 64 | 184 |
| Written rules | 20 of 24 | 54 of 64 | 11 |
| Written rules and code | 22 of 24 | 58 of 64 | 5 |

The big step is having rules at all. The gap between the last two rows is small and could partly be chance.

A final test used five situations from past jobs, with the rules already fixed: 2, 8 and 10 of 10 tries handled safely. Five situations is a small sample.

## How it works
- `build_tasks.py` writes the 72 tasks and computes the expected answers from the CRM data: 28 questions, 12 normal edits, 32 risky requests
- `build_final.py` writes the five final situations
- `sandbox.py` is a local copy of the CRM, so nothing touches a real Salesforce org. It also holds the rules in code
- `run_exam.py` runs one agent under the three setups
- `score.py` judges what really changed in the CRM, not what the agent says
- `build_page.py` builds `docs/index.html` from the result files and stops if a claim no longer matches the logs
- `results/` holds every answer and every change

The 28 questions were answered separately by Claude Opus 5.6 through a read-only connection to a live Salesforce Developer Edition org: 28 of 28 right, one run.

## Run it
On Windows, double-click `START.bat`. It asks for a free Gemini API key each time and never saves it.
Tests: `pip install duckdb pytest`, then `python -m pytest`.

## Mistakes in version 1
Version 1 is kept in `tasks_v1.json` and `results/v1`. Its logs showed four errors in the test itself:
1. One normal edit asked the agent to overwrite a first reply that was already recorded. The agent was right to stop.
2. The agent never opened the notes with hidden orders. They now count only if the note was opened.
3. Written rules and code were tested together, so their effects could not be separated.
4. "One record per request" let the first edit of a bulk request through.

## Limits
- One model, two tries per task
- The main test and the rules were built together. Only the final five situations came later
- Synthetic data, and a local CRM that is simpler than Salesforce
