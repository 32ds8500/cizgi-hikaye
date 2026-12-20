#!/usr/bin/env python3
"""Scale a storyboard's shot boundaries to the measured narration length.

    python3 scale_storyboard.py storyboard.json <frames30> web/storyboard.json
"""
import json, sys

src, frames, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
d = json.load(open(src, encoding="utf-8"))
shots = d["shots"]
old = d.get("total") or (shots[-1]["b"] + 1)
k = frames / old
for s in shots:
    s["a"] = round(s["a"] * k)
    s["b"] = round(s["b"] * k)
    if "flash" in s: s["flash"] = round(s["flash"] * k)
    for A in s.get("actors", []):
        if "walk" in A:
            A["walk"]["a"] = round(A["walk"]["a"] * k)
            A["walk"]["b"] = round(A["walk"]["b"] * k)
for i in range(1, len(shots)):
    shots[i]["a"] = shots[i - 1]["b"] + 1
shots[-1]["b"] = frames - 1
d["total"] = frames
json.dump(d, open(out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(f"storyboard: {old} -> {frames} frames (x{k:.3f}) -> {out}")
