import json, math, re
from collections import Counter
from pathlib import Path

STOP = set("a an the is are was be i my me we you your it to of on in for and or do does can how what where when if this that with have has not get take long will".split())

SYNONYMS = json.loads((Path(__file__).resolve().parent.parent / "data" / "synonyms.json").read_text())

def stem(w):
    for suffix in ("ing", "ed", "es", "s"):
        if w.endswith(suffix) and len(w) - len(suffix) >= 3:
            w = w[: -len(suffix)]
            break
    return w[:-1] if w.endswith("e") and len(w) > 3 else w

def tokens(text):
    words = [SYNONYMS.get(w, w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]
    return [stem(w) for w in words]

def load(folder):
    chunks = []
    for f in sorted(Path(folder).glob("*.md")):
        text = f.read_text()
        superseded = "status: superseded" in text.split("\n## ")[0]
        for n, part in enumerate(text.split("\n## ")[1:], 1):
            title, body = part.split("\n", 1)
            chunks.append({"id": f"{f.stem}-{n}", "title": title, "text": body.strip(), "doc": text.split("\n", 1)[0].lstrip("# ").strip(), "superseded": superseded})
    return chunks

def current(chunks):
    return [c for c in chunks if not c.get("superseded")]

def search(query, chunks, k=3):
    docs = [Counter(tokens(c.get("doc", "") + " " + c["title"] + " " + c["text"])) for c in chunks]
    avg = sum(sum(d.values()) for d in docs) / len(docs)
    q = set(tokens(query))
    out = []
    for c, d in zip(chunks, docs):
        score = 0.0
        for t in q:
            df = sum(t in x for x in docs)
            if d[t]:
                idf = math.log(1 + (len(docs) - df + 0.5) / (df + 0.5))
                score += idf * d[t] * 2.2 / (d[t] + 1.2 * (0.25 + 0.75 * sum(d.values()) / avg))
        if score:
            out.append({**c, "score": round(score, 3), "coverage": len(q & set(d)) / len(q)})
    return sorted(out, key=lambda c: -c["score"])[:k]

def rerank(query, hits, bonus=0.5):
    """Second-stage ordering: BM25 score plus a bonus for query words in the section title."""
    q = set(tokens(query))
    scored = [{**h, "final": h["score"] + bonus * len(q & set(tokens(h["title"])))} for h in hits]
    return sorted(scored, key=lambda h: -h["final"])
