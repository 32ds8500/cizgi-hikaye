#!/usr/bin/env python3
"""Free Turkish narration: edge-tts (neural, online) with exact word timings,
espeak-ng (offline) fallback. No paid API.

    python3 tts.py "Merhaba dünya" -o voice.mp3
    python3 tts.py script.txt -o voice.mp3 --timing work/ --voice tr-TR-EmelNeural
    python3 tts.py --list-voices
"""
import argparse, asyncio, json, os, re, subprocess, sys

DEFAULT_VOICE = "tr-TR-AhmetNeural"   # deep male narrator, reads Turkish naturally
FALLBACK_VOICE = "tr-TR-EmelNeural"   # female narrator

def phrases_from_words(words):
    """Group words ending with punctuation into phrases (for the shot plan)."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[,.;:!?…\"”']$", w["w"]):
            out.append({"text": " ".join(x["w"] for x in cur), "s": cur[0]["s"], "e": cur[-1]["e"]})
            cur = []
    if cur:
        out.append({"text": " ".join(x["w"] for x in cur), "s": cur[0]["s"], "e": cur[-1]["e"]})
    return out

def write_timing(words, timing_dir):
    if not timing_dir:
        return
    os.makedirs(timing_dir, exist_ok=True)
    phr = phrases_from_words(words)
    dur = max((w["e"] for w in words), default=0.0) + 0.15
    json.dump(words, open(os.path.join(timing_dir, "words.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    json.dump({"duration": round(dur, 3), "frames30": int(round(dur * 30)), "source": "edge-tts word boundaries",
               "phrases": phr}, open(os.path.join(timing_dir, "phrases.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"timing: {len(words)} words, {len(phr)} phrases, {dur:.2f}s -> {timing_dir}")

async def edge_sync(text, out, voice, rate, volume, timing_dir):
    import edge_tts
    comm = edge_tts.Communicate(text, voice, rate=rate, volume=volume)
    words, bounds = [], []
    with open(out, "wb") as f:
        async for chunk in comm.stream():
            # edge-tts >= 7 yields dicts; older versions yield objects with attributes
            if isinstance(chunk, dict):
                kind, data, txt = chunk.get("type"), chunk.get("data"), chunk.get("text", "")
                off, dur = chunk.get("offset", 0), chunk.get("duration", 0)
            else:
                kind, data, txt = getattr(chunk, "type", None), getattr(chunk, "data", None), getattr(chunk, "text", "")
                off, dur = getattr(chunk, "offset", 0), getattr(chunk, "duration", 0)
            if kind == "audio":
                f.write(data)
            elif kind in ("WordBoundary", "SentenceBoundary"):
                bounds.append((kind, off / 1e7, (off + dur) / 1e7, str(txt).strip()))
    for kind, s, e, txt in bounds:
        if kind == "WordBoundary":
            words.append({"w": txt, "s": round(s, 3), "e": round(e, 3)})
        else:
            # sentence boundary: spread its words by Turkish vowel (syllable) count
            ws = txt.split()
            if not ws: continue
            sy = [max(1, sum(1 for c in w.lower() if c in "aeıioöuüâîû")) for w in ws]
            tot, t = sum(sy), s
            for w, n in zip(ws, sy):
                d = (e - s) * n / tot
                words.append({"w": w, "s": round(t, 3), "e": round(t + d, 3)}); t += d
    if not words:
        raise RuntimeError("edge-tts returned no speech boundaries")
    write_timing(words, timing_dir)
    return "edge-tts (" + ("word" if bounds[0][0] == "WordBoundary" else "sentence") + " boundaries)"

def espeak_sync(text, out, voice, rate, timing_dir):
    # Offline fallback: no neural voices / word boundaries, timing by silence alignment later.
    lang = "tr" if voice.startswith("tr") else "en"
    subprocess.run(["espeak-ng", "-v", lang, "-s", str(int(165 * (1 + int(rate.rstrip('%')) / 100 if rate else 0))),
                    "-w", out, text], check=True)
    if timing_dir:
        print("espeak-ng: no word boundaries; run python3 timing.py for alignment")
    return "espeak-ng"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text", nargs="?", help="narration text, or a path to a UTF-8 .txt script")
    ap.add_argument("-o", "--out", default="voice.mp3")
    ap.add_argument("--voice", default=DEFAULT_VOICE)
    ap.add_argument("--rate", default="+0%", help="edge-tts rate, e.g. +10%%")
    ap.add_argument("--volume", default="+0%")
    ap.add_argument("--timing", help="write words.json + phrases.json into this dir")
    ap.add_argument("--list-voices", action="store_true")
    a = ap.parse_args()
    if a.list_voices:
        try:
            import edge_tts
            async def go():
                for v in await edge_tts.list_voices():
                    if v["Locale"].startswith("tr"):
                        print(v["ShortName"], "-", v["Gender"], "-", v.get("FriendlyName", ""))
            asyncio.run(go())
        except Exception as e:
            print("voice list unavailable:", e, file=sys.stderr)
        return
    if not a.text:
        ap.error("give the narration text or a .txt file")
    text = open(a.text, encoding="utf-8").read() if os.path.isfile(a.text) else a.text
    text = re.sub(r"\s+", " ", text).strip()
    try:
        src = asyncio.run(edge_sync(text, a.out, a.voice, a.rate, a.volume, a.timing))
    except Exception as e:
        print(f"edge-tts failed ({e}); trying espeak-ng offline", file=sys.stderr)
        src = espeak_sync(text, a.out, a.voice, a.rate, a.timing)
    print(f"{src}: {a.out} ({os.path.getsize(a.out)} bytes) -> {a.voice}")

if __name__ == "__main__":
    main()
