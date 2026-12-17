import os
import re

SYSTEM = (
    "You are an on-call incident assistant. Reply in this exact shape, max 90 words:\n"
    "Likely cause: ...\nRecommended fix: ...\nAvoid: ...\n"
    "If past incidents are provided, base your answer on them and cite their IDs."
)


def available():
    return bool(os.getenv("GROQ_API_KEY"))


def chat(user, retries=2):
    """Plain completion (no function calling) with retry + model fallback."""
    from openai import OpenAI
    client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url="https://api.groq.com/openai/v1")
    models = [os.getenv("LLM_MODEL", "openai/gpt-oss-120b"), "qwen/qwen3-32b"]
    last = None
    for model in models:
        for _ in range(retries):
            try:
                r = client.chat.completions.create(
                    model=model, temperature=0.2,
                    messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
                )
                text = r.choices[0].message.content or ""
                return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
            except Exception as e:
                last = e
    raise RuntimeError(f"LLM failed: {last}")
