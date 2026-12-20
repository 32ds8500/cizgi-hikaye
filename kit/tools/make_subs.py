#!/usr/bin/env python3
"""Kelime zamanlarından 2D motor için karaoke alt yazı dosyası üretir.

    python3 make_subs.py work/words.json web/subs.json

Kelime zamanı yoksa phrases.json kullanılır (kelime başına eşit süre).
"""
import json, sys, re

src, out = sys.argv[1], sys.argv[2]
words = json.load(open(src, encoding="utf-8"))
if not words:
    src2 = src.replace("words.json", "phrases.json")
    phr = json.load(open(src2, encoding="utf-8"))["phrases"]
    words = []
    for p in phr:
        ws = p["text"].split(); d = (p["e"] - p["s"]) / max(1, len(ws))
        for i, w in enumerate(ws):
            words.append({"w": w, "s": p["s"] + i * d, "e": p["s"] + (i + 1) * d})

phrases, cur = [], []
for w in words:
    cur.append({"w": w["w"], "s": w["s"], "e": w["e"]})
    if re.search(r"[,.;:!?…\"”']$", w["w"]):
        phrases.append({"text": " ".join(x["w"] for x in cur), "s": cur[0]["s"], "e": cur[-1]["e"], "words": cur})
        cur = []
if cur:
    phrases.append({"text": " ".join(x["w"] for x in cur), "s": cur[0]["s"], "e": cur[-1]["e"], "words": cur})
json.dump({"phrases": phrases}, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"karaoke: {len(phrases)} satır, {len(words)} kelime -> {out}")
