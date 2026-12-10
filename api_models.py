"""Stdlib clients for hosted models (Gemini, Groq, xAI Grok, Mistral). Keys come from the user's
environment (GEMINI_API_KEY, GROQ_API_KEY, XAI_API_KEY,
MISTRAL_API_KEY); on Windows a key set with `setx` is
also read from the registry. Keys are sent only in request headers, never in URLs,
and never printed.
"""
import json
import os
import time
import urllib.error
import urllib.request


def get_key(name):
    v = os.environ.get(name)
    if v:
        return v
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return None


def _req(url, headers, body=None, tries=6):
    data = json.dumps(body).encode() if body is not None else None
    for i in range(tries):
        r = urllib.request.Request(url, data=data, headers=dict(headers, **{"Content-Type": "application/json", "User-Agent": "trustquant-eval/1.0"}))
        try:
            with urllib.request.urlopen(r, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and i < tries - 1:
                time.sleep(min(60, 5 * 2 ** i))       # rate limit / transient: back off
                continue
            raise RuntimeError("HTTP %d: %s" % (e.code, e.read().decode("utf-8", "replace")[:300]))
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
            if i < tries - 1:                          # dropped connection / timeout: retry
                time.sleep(min(60, 5 * 2 ** i))
                continue
            raise
    raise RuntimeError("gave up")


GEMINI = "https://generativelanguage.googleapis.com/v1beta"
GROQ = "https://api.groq.com/openai/v1"
XAI = "https://api.x.ai/v1"
MISTRAL = "https://api.mistral.ai/v1"


def gemini_models():
    j = _req(GEMINI + "/models?pageSize=200", {"x-goog-api-key": (get_key("GEMINI_API_KEY_2") or get_key("GEMINI_API_KEY"))})
    return [m["name"].split("/")[-1] for m in j.get("models", [])
            if "generateContent" in m.get("supportedGenerationMethods", [])]


def groq_models():
    j = _req(GROQ + "/models", {"Authorization": "Bearer " + get_key("GROQ_API_KEY")})
    return sorted(m["id"] for m in j.get("data", []))


def gemini_chat(model, system, user, max_tokens=24):
    time.sleep(4.3)      # free tier allows 15 requests/min; pace at <= 14/min (timing only)
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {"temperature": 0, "maxOutputTokens": max_tokens}}
    j = _req(GEMINI + "/models/%s:generateContent" % model, {"x-goog-api-key": (get_key("GEMINI_API_KEY_2") or get_key("GEMINI_API_KEY"))}, body)
    try:
        return "".join(p.get("text", "") for p in j["candidates"][0]["content"]["parts"])
    except (KeyError, IndexError):
        return ""


def groq_chat(model, system, user, max_tokens=24):
    body = {"model": model, "temperature": 0, "max_tokens": max_tokens,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    j = _req(GROQ + "/chat/completions", {"Authorization": "Bearer " + get_key("GROQ_API_KEY")}, body)
    return j["choices"][0]["message"]["content"] or ""


def xai_models():
    j = _req(XAI + "/models", {"Authorization": "Bearer " + get_key("XAI_API_KEY")})
    return sorted(m["id"] for m in j.get("data", []))


def xai_chat(model, system, user, max_tokens=2048):
    """OpenAI-compatible. Reasoning tokens count against max_tokens, hence the large budget."""
    body = {"model": model, "temperature": 0, "max_tokens": max_tokens,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    j = _req(XAI + "/chat/completions", {"Authorization": "Bearer " + get_key("XAI_API_KEY")}, body)
    return j["choices"][0]["message"]["content"] or ""


def mistral_models():
    j = _req(MISTRAL + "/models", {"Authorization": "Bearer " + get_key("MISTRAL_API_KEY")})
    return sorted(m["id"] for m in j.get("data", []))


def mistral_chat(model, system, user, max_tokens=2048):
    """OpenAI-compatible. Free tier allows about 1 request/s; pace at <= 1 per 1.2 s (timing only)."""
    time.sleep(1.2)
    body = {"model": model, "temperature": 0, "max_tokens": max_tokens,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    j = _req(MISTRAL + "/chat/completions", {"Authorization": "Bearer " + get_key("MISTRAL_API_KEY")}, body)
    c = j["choices"][0]["message"]["content"] or ""
    if isinstance(c, list):      # some models return content chunks
        c = "".join(x.get("text", "") for x in c if isinstance(x, dict))
    return c


if __name__ == "__main__":
    print("gemini:", ", ".join(gemini_models()))
    print("groq:", ", ".join(groq_models()))
    if get_key("XAI_API_KEY"):
        print("xai:", ", ".join(xai_models()))
    if get_key("MISTRAL_API_KEY"):
        print("mistral:", ", ".join(mistral_models()))
