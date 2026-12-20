#!/usr/bin/env python3
"""Gated-RMS level lock for cartoon shorts.

    python3 mix.py voice.mp3 music.wav sfx.wav [-o mix_raw.wav]

Music and SFX are set to exactly 50 % (-6 dB) of the voice's gated RMS, with SFX
peaks capped at 0.7x the voice peak. No ducking, no compression; only a single
linear gain per stem and a soft peak limiter on the whole mix. finish.sh does
the final loudness normalisation. Prints measured levels in dB vs the voice.
"""
import argparse, subprocess, wave
import numpy as np

SR = 48000

def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def gated_rms(x):
    peak = float(np.max(np.abs(x))) + 1e-9
    gate = peak * 0.01                      # -40 dBFS gate
    n = SR // 10                            # 100 ms frames
    frames = x[:len(x) // n * n].reshape(-1, n)
    r = np.sqrt(np.mean(frames ** 2, axis=1))
    keep = r[r > gate]
    return float(np.mean(keep)) if len(keep) else float(np.mean(r))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("voice"); ap.add_argument("music"); ap.add_argument("sfx")
    ap.add_argument("-o", "--out", default="mix_raw.wav")
    a = ap.parse_args()
    v, mu, sf = load(a.voice), load(a.music), load(a.sfx)
    N = max(len(v), len(mu), len(sf))
    v = np.pad(v, (0, N - len(v))); mu = np.pad(mu, (0, N - len(mu))); sf = np.pad(sf, (0, N - len(sf)))

    vr, mr, sr = gated_rms(v), gated_rms(mu), gated_rms(sf)
    vp, mp, sp = float(np.max(np.abs(v))), float(np.max(np.abs(mu))), float(np.max(np.abs(sf)))
    gm = (vr * 0.5) / max(mr, 1e-9)
    gs = min((vr * 0.5) / max(sr, 1e-9), (vp * 0.7) / max(sp, 1e-9))
    mix = v + mu * gm + sf * gs
    peak = float(np.max(np.abs(mix)))
    if peak > 0.99:                         # single soft peak limiter on the whole mix
        mix = np.tanh(mix / 0.99) * 0.99
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    db = lambda x: 20 * np.log10(max(x, 1e-9))
    print(f"voice rms {db(vr):6.1f} dBFS  peak {db(vp):6.1f} dBFS")
    print(f"music rms {db(mr):6.1f} dBFS -> {db(gm * mr) - db(vr):6.1f} dB vs voice (target -6.0) gain {gm:.3f}")
    print(f"sfx   rms {db(sr):6.1f} dBFS -> {db(gs * sr) - db(vr):6.1f} dB vs voice (target <= -6.0) gain {gs:.3f}")
    print(f"wrote {a.out} ({len(pcm)/SR:.2f} s)")

if __name__ == "__main__":
    main()
