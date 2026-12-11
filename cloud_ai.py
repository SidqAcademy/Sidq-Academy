"""Explicit opt-in cloud text adapters. No automatic calls or retries."""
import json
import os
from urllib.request import Request, urlopen

def generate(provider, model, prompt, *, allow_cloud=False, timeout=30):
    if not allow_cloud:
        raise ValueError("Cloud transmission requires explicit opt-in")
    if not isinstance(prompt, str) or not prompt.strip() or not isinstance(model, str) or not model.strip():
        raise ValueError("Nonempty prompt and model required")
    if provider == "gemini":
        from urllib.parse import quote
        key = os.environ.get("GEMINI_API_KEY")
        url = "https://generativelanguage.googleapis.com/v1beta/models/" + quote(model, safe="") + ":generateContent"
        headers = {"x-goog-api-key": key}
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
    elif provider == "openrouter":
        key = os.environ.get("OPENROUTER_API_KEY")
        url = "https://openrouter.ai/api/v1/chat/completions"
        if not model.endswith(":free") and model != "openrouter/free":
            raise ValueError("Only explicitly free OpenRouter models are supported")
        headers = {"Authorization": "Bearer " + (key or "")}
        payload = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    else:
        raise ValueError("Unsupported provider")
    if not key:
        raise ValueError("Missing API key")
    headers["Content-Type"] = "application/json"
    request = Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    with urlopen(request, timeout=timeout) as response:
        result = json.load(response)
    if provider == "gemini":
        return result["candidates"][0]["content"]["parts"][0]["text"]
    return result["choices"][0]["message"]["content"]
