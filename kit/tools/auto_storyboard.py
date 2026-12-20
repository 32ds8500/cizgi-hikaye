#!/usr/bin/env python3
"""Turkish script + voice timings -> a shot plan for the 2D comic engine.

    python3 auto_storyboard.py script.txt work/phrases.json web/storyboard.json

Keyword tables pick a scene, light, cast expression and motion for each phrase.
The result is a plain storyboard.json that comic.js renders; edit it by hand anytime.
"""
import json, re, sys, random

script = open(sys.argv[1], encoding="utf-8").read()
timing = json.load(open(sys.argv[2], encoding="utf-8"))
out = sys.argv[3]
phr = timing.get("phrases") or []
if not phr:
    parts = re.findall(r"[^,.;:!?]+[,.;:!?]*", script.replace("\n", " "))
    dur = timing.get("duration", 15)
    d = dur / max(1, len(parts))
    phr = [{"text": p.strip(), "s": i * d, "e": (i + 1) * d} for i, p in enumerate(parts) if p.strip()]

def has(text, *words):
    t = text.lower()
    return any(w in t for w in words)

def scene_of(t):
    if has(t, "deniz", "gemi", "kıyı", "dalga", "balık", "sahil", "liman"): return "sea"
    if has(t, "orman", "ağaç", "ağac", "yaprak", "dallar", "çalı"): return "forest"
    if has(t, "köprü", "kpri", "nehir", "geçti", "kıprü"): return "bridge"
    if has(t, "sokak", "şehir", "kasaba", "ev", "mahalle", "dükkan", "pazar"): return "town"
    if has(t, "oda", "masa", "kapı", "pencere", "mutfak", "evde"): return "room"
    if has(t, "çöl", "kum", "deve", "çölde"): return "desert"
    if has(t, "gökyüzü", "bulut", "uçak", "kuş", "yıldız", "gökte"): return "sky"
    return "field"

def grade_of(t, i, n):
    if i == n - 1 and has(t, "ama", "fakat", "meğer", "işin aslı", "aslında", "sonunda"): return "dusk"
    if has(t, "gece", "karanlık", "ay", "yıldız"): return "night"
    if has(t, "gün batımı", "güneş", "altın", "akşam"): return "golden"
    if i < 2: return "day"
    return "day2" if i % 2 else "golden"

def cast_of(t, i):
    if has(t, "çocuk", "küçük", "oğlan", "kız"): return "cocuk"
    if has(t, "babaanne", "anneanne", "nine", "yaşlı kadın"): return "nine"
    if has(t, "dede", "ihtiyar", "yaşlı adam"): return "dede"
    if has(t, "kadın", "kız", "anne", "gelin", "kızı"): return "kadin" if i % 2 else "kadin2"
    if has(t, "asker", "romalı", "kalkan", "mızrak"): return "legion"
    if has(t, "işçi", "ustafa", "marangoz", "ö nlük"): return "workA"
    return ["adam", "adam2", "adam3"][i % 3]

def expr_of(t):
    if has(t, "şaşkın", "şaşırdı", "hayret", "vay", "ne", "?!", "şok"): return "shock"
    if has(t, "mutlu", "sevin", "güldü", "gülümse", "neşe", "sevindi"): return "grin"
    if has(t, "sinir", "kızgın", "öfke", "hayır", "asla"): return "stern"
    if has(t, "kork", "ürper", "titredi", "endişe"): return "nervous"
    if has(t, "uyur", "horlar", "uyumuş"): return "snore"
    return "neutral"

def anim_of(t):
    if has(t, "koş", "yürü", "geçti", "gitti", "uçtu", "sürdü"): return "walk"
    if has(t, "düştü", "düşüyor", "devrildi"): return "fall"
    return "idle"

def fx_of(t):
    if has(t, "rüzgâr", "rüzgar", "yaprak", "uçtu"): return "leaves"
    if has(t, "koş", "toz"): return "dust"
    return None

fps = 30
total = max(1, int(round(timing.get("duration", 15) * fps)))
# merge very short phrases into the next one, cap at 12 shots for a quick render
merged = []
for p in phr:
    if merged and (p["s"] - merged[-1]["s"]) < 0.7 and len(merged) < 11:
        merged[-1]["text"] += " " + p["text"]
        merged[-1]["e"] = p["e"]
    else:
        merged.append(dict(p))
if len(merged) > 12:
    step = len(merged) / 12
    merged = [merged[int(i * step)] for i in range(12)]

shots = []
for i, p in enumerate(merged):
    a, b = int(round(p["s"] * fps)), int(round(p["e"] * fps))
    a = max(0, a); b = min(total - 1, max(a + 1, b))
    if i: a = shots[-1]["b"] + 1
    text = p["text"].strip()
    outfit = cast_of(text, i)
    actor = {
        "outfit": outfit, "x": 1080 + (i % 3) * 110, "y": 935, "h": 555,
        "expr": expr_of(text), "anim": anim_of(text), "seed": 3 + i,
    }
    actor["L"] = "up" if has(text, "elini", "kaldırdı", "uzattı", "gösterdi") else "hang"
    if actor["anim"] == "walk":
        actor["walk"] = {"from": 900, "to": 1500, "a": a, "b": b}
    shot = {
        "id": f"s{i}", "a": a, "b": b, "scene": scene_of(text), "grade": grade_of(text, i, len(merged)),
        "camera": {"x": 1200, "y": 675, "zoom": 1.05 if i == len(merged) - 1 else 1},
        "text": text, "actors": [actor],
    }
    fx = fx_of(text)
    if fx: shot["fx"] = fx
    if i == len(merged) - 1 and has(text, "ama", "fakat", "meğer", "aslında"):
        shot["flash"] = a
    shots.append(shot)
shots[-1]["b"] = total - 1
json.dump({"fps": fps, "total": total, "title": "auto", "shots": shots},
          open(out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(f"auto storyboard: {len(shots)} sahne, {total} kare -> {out}")
for s in shots: print(f"  f{s['a']:4d}-{s['b']:4d} {s['scene']:7s} {s['grade']:6s} {s['actors'][0]['outfit']:7s} {s['text'][:48]}")
