"""Opt-in local Ollama adapter; no cloud calls, secrets, or student data."""
import json
from urllib.request import Request, urlopen

def generate(prompt, model, timeout=60):
    if not isinstance(prompt, str) or not prompt.strip() or not isinstance(model, str) or not model.strip():
        raise ValueError("prompt and model required")
    request = Request("http://127.0.0.1:11434/api/generate",
        data=json.dumps({"model": model, "prompt": prompt, "stream": False}).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=timeout) as response:
        result = json.load(response)
    if not isinstance(result.get("response"), str):
        raise ValueError("invalid model response")
    return result["response"]
