import json, os, urllib.request

def generate(system, question, evidence):
    """Return (answer, model, tokens). Provider: offline (default), ollama or groq."""
    provider = os.getenv("LLM_PROVIDER", "offline")
    if provider == "offline":
        top = evidence[0]
        return f"{top['text']} [{top['id']}]", "offline-extractive", 0
    ctx = "\n".join(f"[{c['id']}] {c['text']}" for c in evidence)
    msgs = [{"role": "system", "content": system},
            {"role": "user", "content": f"Evidence:\n{ctx}\n\nQuestion: {question}"}]
    headers = {"Content-Type": "application/json", "User-Agent": "resolve"}
    if provider == "groq":
        url, model = "https://api.groq.com/openai/v1/chat/completions", os.environ["GROQ_MODEL"]
        headers["Authorization"] = "Bearer " + os.environ["GROQ_API_KEY"]
    else:
        url, model = "http://localhost:11434/v1/chat/completions", os.getenv("OLLAMA_MODEL", "qwen3.5:4b")
    req = urllib.request.Request(url, json.dumps({"model": model, "messages": msgs}).encode(), headers)
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.load(r)
    return data["choices"][0]["message"]["content"].strip(), model, data.get("usage", {}).get("total_tokens", 0)
