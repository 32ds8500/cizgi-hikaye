#!/usr/bin/env python3
"""Script + voice timings -> shot plan that actually matches the story.

    python3 auto_storyboard.py script.txt work/phrases.json web/storyboard.json

Turkish suffix-tolerant keyword matching, a story-wide setting and cast, and
per-phrase scene / light / expression / motion choices.
"""
import json, re, sys

script = open(sys.argv[1], encoding="utf-8").read()
timing = json.load(open(sys.argv[2], encoding="utf-8"))
out = sys.argv[3]

def hit(text, *words):
    """Suffix-tolerant: 'ağacın' matches 'ağaç', 'koştu' matches 'koş'."""
    t = " " + text.lower().replace("ı", "i").replace("ş", "s").replace("ğ", "g") + " "
    for w in words:
        w = w.lower().replace("ı", "i").replace("ş", "s").replace("ğ", "g")
        if w in t: return True
        stem = w[:4]
        if len(stem) >= 3 and any(tok.startswith(stem) for tok in t.split()):
            return True
    return False

SCENE_WORDS = {
    "sea":    ["deniz", "gemi", "kıyı", "dalga", "balık", "sahil", "liman", "su", "tekne"],
    "forest": ["orman", "ağaç", "yaprak", "dal", "çalı", "ağac", "gölge"],
    "bridge": ["köprü", "nehir", "dere", "geçit", "kıprü"],
    "town":   ["sokak", "şehir", "kasaba", "mahalle", "dükkan", "pazar", "ev", "cadde"],
    "room":   ["oda", "masa", "kapı", "pencere", "mutfak", "evde", "yatak", "sandalye"],
    "desert": ["çöl", "kum", "deve", "vaha", "çölde"],
    "sky":    ["gökyüzü", "bulut", "uçak", "kuş", "yıldız", "gökte", "hava"],
}
CAST_WORDS = {
    "cocuk":  ["çocuk", "küçük", "oğlan", "kız", "bebek"],
    "nine":   ["babaanne", "anneanne", "nine", "yaşlı kadın"],
    "dede":   ["dede", "ihtiyar", "yaşlı adam", "büyükbaba"],
    "kadin":  ["kadın", "kız", "anne", "gelin", "kızı", "eş"],
    "legion": ["asker", "romalı", "kalkan", "mızrak", "muhafız"],
    "workA":  ["işçi", "ustafa", "marangoz", "önlük", "tamirci"],
    "toga":   ["kral", "padişah", "hükümdar", "saray", "bey"],
}
EXPR_WORDS = {
    "shock":    ["şaşkın", "şaşırdı", "hayret", "vay", "şok", "donakaldı"],
    "grin":     ["mutlu", "sevin", "güldü", "gülümse", "neşe", "sevindi", "gülümsedi"],
    "stern":    ["sinir", "kızgın", "öfke", "hayır", "asla", "ısrar"],
    "nervous":  ["kork", "ürper", "titredi", "endişe", "telaş"],
    "snore":    ["uyur", "horlar", "uyumuş", "uykusu"],
}

def scene_of(t, default):
    for name, words in SCENE_WORDS.items():
        if hit(t, *words): return name
    return default

def cast_of(t, default):
    for name, words in CAST_WORDS.items():
        if hit(t, *words): return name
    return default

def expr_of(t):
    for name, words in EXPR_WORDS.items():
        if hit(t, *words): return name
    return "neutral"

def anim_of(t):
    if hit(t, "koş", "yürü", "geçti", "gitti", "uçtu", "sürdü", "aradı", "dolaştı"): return "walk"
    if hit(t, "düştü", "devrildi", "düşüyor"): return "fall"
    return "idle"

def fx_of(t):
    if hit(t, "rüzgar", "rüzgâr", "yaprak", "uçtu"): return "leaves"
    if hit(t, "koş", "toz"): return "dust"
    return None

# Her sahnenin zemin çizgisi farklı: ayaklar doğru yüzeye oturmalı.
GROUND_Y = {
    "field": 935, "forest": 935, "town": 935, "bridge": 935, "desert": 935,
    "room": 745,   # oda zemini GY-200'den başlar
    "sea": 815,    # su kenarı
    "sky": 1200,   # bulutların altındaki ileri zemin
}

def grade_of(t, i, n, last_twist):
    if i == n - 1 and last_twist: return "dusk"
    if hit(t, "gece", "karanlık", "yıldız"): return "night"
    if hit(t, "gün batımı", "güneş", "altın", "akşam"): return "golden"
    if i < 2: return "day"
    return "day2" if i % 2 else "golden"

# story-wide defaults from the whole script
DEFAULT_SCENE = scene_of(script, "field")
DEFAULT_CAST = cast_of(script, "adam")
CAST2 = "kadin" if DEFAULT_CAST in ("adam", "adam2", "adam3", "dede", "legion", "toga") else "adam2"

phr = timing.get("phrases") or []
if not phr:
    parts = re.findall(r"[^,.;:!?]+[,.;:!?]*", script.replace("\n", " "))
    dur = timing.get("duration", 15); d = dur / max(1, len(parts))
    phr = [{"text": p.strip(), "s": i * d, "e": (i + 1) * d} for i, p in enumerate(parts) if p.strip()]

merged = []
for p in phr:
    if merged and (p["s"] - merged[-1]["s"]) < 0.7 and len(merged) < 11:
        merged[-1]["text"] += " " + p["text"]; merged[-1]["e"] = p["e"]
    else:
        merged.append(dict(p))
if len(merged) > 12:
    step = len(merged) / 12; merged = [merged[int(i * step)] for i in range(12)]

fps = 30
total = max(1, int(round(timing.get("duration", 15) * fps)))
shots = []
for i, p in enumerate(merged):
    a, b = int(round(p["s"] * fps)), int(round(p["e"] * fps))
    a = max(0, a); b = min(total - 1, max(a + 1, b))
    if i: a = shots[-1]["b"] + 1
    text = p["text"].strip()
    sahne = scene_of(text, DEFAULT_SCENE)
    outfit = cast_of(text, DEFAULT_CAST if i % 2 == 0 else CAST2)
    actor = {
        "outfit": outfit, "x": 1100 + (i % 3) * 95, "y": GROUND_Y.get(sahne, 935), "h": 555,
        "expr": expr_of(text), "anim": anim_of(text), "seed": 3 + i,
        "L": "up" if hit(text, "elini", "kaldırdı", "uzattı", "gösterdi") else "hang",
    }
    if actor["anim"] == "walk":
        actor["walk"] = {"from": 900, "to": 1500, "a": a, "b": b}
    last = i == len(merged) - 1
    twist = hit(text, "ama", "fakat", "meğer", "aslında", "işin aslı")
    shot = {
        "id": f"s{i}", "a": a, "b": b,
        "scene": sahne,
        "grade": grade_of(text, i, len(merged), twist),
        "camera": {"x": 1200, "y": 675, "zoom": 1.05 if last else 1},
        "text": text, "actors": [actor],
    }
    fx = fx_of(text)
    if fx: shot["fx"] = fx
    if last and twist: shot["flash"] = a
    shots.append(shot)
shots[-1]["b"] = total - 1
json.dump({"fps": fps, "total": total, "title": "auto", "shots": shots},
          open(out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print(f"auto storyboard: {len(shots)} sahne, {total} kare -> {out}")
print(f"  genel mekan={DEFAULT_SCENE} karakter={DEFAULT_CAST}/{CAST2}")
for s in shots: print(f"  f{s['a']:4d}-{s['b']:4d} {s['scene']:7s} {s['grade']:6s} {s['actors'][0]['outfit']:7s} {s['text'][:46]}")
