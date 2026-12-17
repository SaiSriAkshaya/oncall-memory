# On-call Memory: an incident response agent that learns (Hindsight)

An on-call assistant that **remembers every past incident** (symptoms, root cause, fix, and whether the fix worked) and uses that history to triage new alerts. The UI shows the same alert answered **without memory** and **with memory** side by side.

## Run it
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # add HINDSIGHT_API_KEY and GROQ_API_KEY
python -m scripts.seed      # load 12 synthetic incidents (or use the button in the UI)
uvicorn app.server:app --reload
```
Open http://localhost:8000. With no keys, it runs in offline mode (keyword memory, no LLM) so you can still click through the flow.

## How Hindsight memory is used
| Step | Hindsight call | Where |
|---|---|---|
| Remember incidents | `retain` | `app/memory.py`, `agent.seed()`, `agent.log_outcome()` |
| Recall similar incidents for a new alert | `recall` | `agent.triage()` |
| Learn patterns across incidents | `reflect` | `agent.insights()` |

Without memory the LLM gives generic advice. With memory it cites past incidents (e.g. INC-101: Redis pool too small) and avoids fixes that failed before (e.g. INC-102: restarting pods). Logging new outcomes makes later answers better.

## Demo script (60 seconds)
1. Load past incidents.
2. Click the **payments-api** sample, then Triage. Left: generic. Right: "matches INC-101, raise the pool size; don't just restart (INC-102)".
3. Log a new outcome, run a similar alert, and show the answer improve.
4. Click "What has it learned?" to show `reflect` output.

## Notes
- LLM calls are plain completions (no function calling) with retry and model fallback (`gpt-oss-120b`, then `qwen3-32b`), so tool-call errors can't break it.
- I wrote the Hindsight client calls from memory of its docs. If a method signature differs, adjust only `HindsightMemory` in `app/memory.py` (docs: https://hindsight.vectorize.io/).
- Ideas to extend: ingest real alerts from a webhook, per-team memory banks, a feedback button on each answer.
