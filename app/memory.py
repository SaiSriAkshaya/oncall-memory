"""Memory layer. Hindsight is the real backend; LocalMemory is an offline fallback
so the demo still runs without API keys (keyword matching only, no learning)."""
import json
import os
import re
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BANK = os.getenv("HINDSIGHT_BANK_ID", "oncall-memory")


def _words(text):
    return set(re.findall(r"[a-z0-9]{3,}", text.lower()))


class LocalMemory:
    name = "local-fallback"

    def __init__(self, path="data/local_memory.json"):
        self.path = Path(path)
        self.items = json.loads(self.path.read_text()) if self.path.exists() else []

    def retain(self, content):
        self.items.append(content)
        self.path.parent.mkdir(exist_ok=True)
        self.path.write_text(json.dumps(self.items))

    def recall(self, query, k=4):
        q = _words(query)
        scored = [(len(q & _words(t)), t) for t in self.items]
        scored = [s for s in scored if s[0] > 0]
        scored.sort(key=lambda s: -s[0])
        return [t for _, t in scored[:k]]

    def reflect(self, query):
        return None

    def count(self):
        return len(self.items)


class HindsightMemory:
    name = "hindsight"

    def __init__(self):
        from hindsight_client import Hindsight
        self.c = Hindsight(
            base_url=os.getenv("HINDSIGHT_BASE_URL", "https://api.hindsight.vectorize.io"),
            api_key=os.getenv("HINDSIGHT_API_KEY"),
        )
        self._count = 0

    def retain(self, content):
        self.c.retain(bank_id=BANK, content=content)
        self._count += 1

    def recall(self, query, k=5):
        res = self.c.recall(bank_id=BANK, query=query)
        return [r.text for r in res.results][:k]

    def reflect(self, query):
        return self.c.reflect(bank_id=BANK, query=query).text

    def count(self):
        return self._count


def get_memory():
    if os.getenv("HINDSIGHT_API_KEY"):
        try:
            return HindsightMemory()
        except Exception as e:  # missing package, bad config
            print(f"[memory] Hindsight unavailable ({e}); using local fallback")
    return LocalMemory()
