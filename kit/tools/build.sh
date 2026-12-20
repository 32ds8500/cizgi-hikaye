#!/usr/bin/env bash
# Uçtan uca üretim: bash build.sh "Video Başlığı" [script.txt]
# Girdiler: web/storyboard.json (sahne planı) + Türkçe metin. Çıktı: out/<Başlık>.mp4
# Ücretsiz kaynaklar: edge-tts (veya espeak-ng), Python + ffmpeg + Playwright/Chromium.
set -e
TITLE="${1:?video başlığı gerekli}"; SCRIPT="${2:-script.txt}"
[ -f storyboard.json ] || { echo "HATA: storyboard.json bulunamadı (sahne planını yazın)."; exit 1; }
[ -d web ] || { echo "HATA: web/ klasörü yok. Önce bash tools/setup2d.sh <proje>."; exit 1; }

echo "[1/5] Türkçe seslendirme (ücretsiz TTS)"
[ -f voice.mp3 ] || python3 tts.py "$SCRIPT" -o voice.mp3 --timing work

echo "[2/5] Zamanlama"
[ -f work/phrases.json ] || python3 timing.py voice.mp3 "$SCRIPT" --out work
FRAMES=$(python3 -c "import json;d=json.load(open('work/phrases.json'));print(d.get('frames30') or int(round(d['duration']*30)))")
echo "      $FRAMES kare ($((FRAMES/30)) s)"
python3 scale_storyboard.py storyboard.json "$FRAMES" web/storyboard.json
python3 make_subs.py work/words.json web/subs.json

echo "[3/5] Kareler çiziliyor (2D motor, RESUME=1 ile kaldığın yerden devam)"
RESUME=1 node render.mjs frames "0-$((FRAMES-1))"

echo "[4/5] Müzik + efektler ve miks (sesin %50'si)"
python3 audio.py
python3 mix.py voice.mp3 music.wav sfx.wav

echo "[5/5] MP4 + QA"
bash finish.sh "$TITLE"
