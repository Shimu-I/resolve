import math, re
from collections import Counter
from pathlib import Path

STOP = set("a an the is are was be i my me we you your it to of on in for and or do does can how what where when if this that with have has not get take long will".split())

def tokens(text):
    return [w.rstrip("s") for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]

def load(folder):
    chunks = []
    for f in sorted(Path(folder).glob("*.md")):
        parts = f.read_text().split("\n## ")
        for n, part in enumerate(parts[1:], 1):
            title, body = part.split("\n", 1)
            chunks.append({"id": f"{f.stem}-{n}", "title": title, "text": body.strip()})
    return chunks

def search(query, chunks, k=3):
    docs = [Counter(tokens(c["title"] + " " + c["text"])) for c in chunks]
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
