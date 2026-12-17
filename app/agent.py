import json
from pathlib import Path

from . import llm
from .memory import get_memory

memory = get_memory()
DATA = Path(__file__).resolve().parent.parent / "data" / "incidents.json"


def format_incident(i):
    status = "WORKED" if i["worked"] else "FAILED"
    return (f"Incident {i['id']} ({i['date']}) on {i['service']}. Symptoms: {i['symptoms']}. "
            f"Root cause: {i['root_cause']}. Fix tried: {i['fix']}. Outcome: {status}.")


def seed():
    for inc in json.loads(DATA.read_text()):
        memory.retain(format_incident(inc))
    return len(json.loads(DATA.read_text()))


def _offline_answer(alert, memories):
    if not memories:
        return ("Likely cause: unclear from the alert alone.\n"
                "Recommended fix: check recent deploys, restart the affected pods, scale up.\n"
                "Avoid: making several changes at once.")
    return "Closest past incidents:\n" + "\n".join(f"- {m}" for m in memories[:3])


def _answer(alert, memories):
    if not llm.available():
        return _offline_answer(alert, memories)
    ctx = ("Past incidents from memory:\n" + "\n".join(f"- {m}" for m in memories) + "\n\n") if memories else ""
    try:
        return llm.chat(f"{ctx}New alert: {alert}")
    except Exception as e:
        return _offline_answer(alert, memories) + f"\n(LLM unavailable: {e})"


def triage(alert):
    memories = memory.recall(alert)
    return {
        "without_memory": _answer(alert, []),
        "with_memory": _answer(alert, memories),
        "memories": memories,
    }


def log_outcome(service, alert, root_cause, fix, worked):
    text = (f"New incident on {service}. Symptoms: {alert}. Root cause: {root_cause}. "
            f"Fix tried: {fix}. Outcome: {'WORKED' if worked else 'FAILED'}.")
    memory.retain(text)
    return text


def insights():
    out = memory.reflect(
        "Across all incidents, which fixes are most reliable per service, and which "
        "common first responses (like restarts) tend to fail? Be brief.")
    return out or "Reflect needs the Hindsight backend. Add HINDSIGHT_API_KEY to .env."
