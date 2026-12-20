"""Generic synthesized music bed + SFX STEMS, timed to work/phrases.json.
Rewrite the CUES list for your story; the synths stay. Then: python3 mix.py voice.mp3 music.wav sfx.wav
"""
import json, os, subprocess, wave
import numpy as np

SR = 48000
DUR = json.load(open("work/phrases.json"))["duration"] if os.path.exists("work/phrases.json") else float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "voice.mp3"], capture_output=True, text=True).stdout)
N = int(DUR * SR); t_all = np.arange(N) / SR
rng = np.random.default_rng(7)
midi = lambda m: 440 * 2 ** ((m - 69) / 12)

def env(n, a=0.005, r=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
def lp(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / (1 + (f / cutoff) ** 4), len(x)).astype(np.float32)
def hp(x, cutoff):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * (1 - 1 / (1 + (f / cutoff) ** 4)), len(x)).astype(np.float32)
def place(buf, sig, t0, gain=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i < N and j > i: buf[i:j] += sig[:j - i] * gain
def noise(d): return rng.standard_normal(int(d * SR)).astype(np.float32)

def pluck(f, dur=0.35, bright=0.5):
    t = np.arange(int(dur * SR)) / SR
    s = sum(bright ** k * np.sin(2 * np.pi * f * (k + 1) * t) / (k + 1) for k in range(6))
    return (s * env(len(t), 0.003, dur * 0.35)).astype(np.float32)
def brass(fs, dur):
    t = np.arange(int(dur * SR)) / SR; s = np.zeros(len(t))
    for f in fs:
        ph = 2 * np.pi * f * t + 0.003 * np.sin(2 * np.pi * 5 * t)
        s += sum(np.sin((k + 1) * ph) / (k + 1) ** 1.3 for k in range(8))
    a = np.minimum(1, t / 0.08) * np.minimum(1, (dur - t) / 0.15).clip(0)
    return lp((s * a).astype(np.float32), 1800) / len(fs)
def drum(kind):
    if kind == "kick":
        t = np.arange(int(0.35 * SR)) / SR; f = 50 + 90 * np.exp(-t * 30)
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)).astype(np.float32)
    t = np.arange(int(0.18 * SR)) / SR
    return hp((rng.standard_normal(len(t)) * np.exp(-t * 28) * 0.6 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 20) * 0.5).astype(np.float32), 300)
def whoosh(d=0.5):
    t = np.arange(int(d * SR)) / SR
    return (lp(noise(d), 1500) * np.sin(np.pi * t / d) ** 2 * 0.6).astype(np.float32)
def ting():
    t = np.arange(int(1.2 * SR)) / SR
    return (sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(2093, 4), (3136, 6), (4186, 8)]) * 0.3).astype(np.float32)
def sting():
    t = np.arange(int(2.0 * SR)) / SR
    low = np.sin(2 * np.pi * 41 * t) * np.exp(-t * 1.5) * 1.2
    stab = brass([midi(45), midi(48), midi(51)], 1.4)
    s = low + lp(noise(2.0), 900) * np.exp(-t * 6) * 0.8
    s[:len(stab)] += stab * 2.2 * np.exp(-t[:len(stab)] * 2)
    return s.astype(np.float32)

# ---------- music: gentle loop, stops at the twist ----------
phr = json.load(open("work/phrases.json"))["phrases"] if os.path.exists("work/phrases.json") else []
stop = phr[-1]["s"] if phr else DUR * 0.8
music = np.zeros(N, np.float32)
prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (55, [55, 59, 62]), (52, [52, 56, 59])]
beat = 60 / 100; bar = 0; tt = 0.0
while tt < stop:
    root, ch = prog[bar % 4]
    place(music, brass([midi(m) for m in ch], beat * 3.9), tt, 0.10)
    for b in range(4):
        if tt + b * beat >= stop: break
        place(music, drum("kick" if b % 2 == 0 else "snare"), tt + b * beat, 0.5 if b % 2 == 0 else 0.3)
        place(music, pluck(midi(root - 12)), tt + b * beat, 0.35)
    bar += 1; tt += beat * 4
i0 = int(max(0, stop - 0.08) * SR); music[i0:] *= np.linspace(1, 0, N - i0) ** 8

# ---------- SFX: one cue per phrase + sting on the last one ----------
sfx = np.zeros(N, np.float32)
for i, p in enumerate(phr):
    if i == len(phr) - 1: place(sfx, sting(), p["s"], 0.85)
    elif i % 2 == 0: place(sfx, whoosh(0.5), p["s"], 0.45)
    else: place(sfx, ting(), p["s"], 0.35)

def write_stem(path, sig):
    fade = int(0.04 * SR); sig = sig.copy(); sig[-fade:] *= np.linspace(1, 0, fade)
    pcm = (np.clip(sig, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print("stem", path, round(len(pcm) / SR, 2), "s")

write_stem("music.wav", music)
write_stem("sfx.wav", sfx)
print("next: python3 mix.py voice.mp3 music.wav sfx.wav")
