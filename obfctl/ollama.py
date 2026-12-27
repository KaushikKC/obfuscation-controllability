"""Minimal Ollama chat client. To add another provider, supply a function with this signature."""
import json
import re
import urllib.request

URL = "http://localhost:11434/api/chat"


def chat(model: str, messages: list[dict], *, temperature=0.7, seed=0, max_tokens=300, schema=None) -> str:
    body = {"model": model, "messages": messages, "stream": False,
            "options": {"temperature": temperature, "seed": seed, "num_predict": max_tokens, "num_ctx": 4096}}
    if schema:
        body["format"] = schema
    req = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        text = json.load(r)["message"]["content"]
    return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
