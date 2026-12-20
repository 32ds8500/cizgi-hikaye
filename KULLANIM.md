# Çizgi Hikâye – Ücretsiz Kaynaklarla Video Üretimi

Bu kit, bir Türkçe metinden **dikey (1080×1920) çizgi film tarzı kısa video** üretir.
Hiçbir ücretli API gerekmez: seslendirme `edge-tts` (ücretsiz Microsoft neural sesler),
müzik/efektler Python ile sentezlenir, çizim canvas + Chromium ile yapılır.

## Gereksinimler
- Node 22.6+ (tip soyrma) ve npm
- Python 3 + numpy + Pillow  (`pkg install python-numpy python-pillow` veya `pip install numpy pillow`)
- ffmpeg / ffprobe
- Playwright + Chromium:
  - Masaüstü: `npm i -g playwright && npx playwright install chromium`
  - Termux/Android: `pkg install chromium` ve `npm i -g playwright`
    (render.mjs sistem Chromium'unu otomatik kullanır)

## 5 dakikada ilk video
```bash
# 1) Proje oluştur (hızlı 2D motor)
bash kit/tools/setup2d.sh ~/shorts/ilk-video
cd ~/shorts/ilk-video

# 2) Türkçe metni yaz (script.txt) ve sahne planını düzenle (storyboard.json)
#    storyboard.json: her sahne için a/b kare, sahne türü, ışık, kamera, oyuncular
#    Sahne türleri: field, forest, town, sea, desert, room, bridge, sky
#    Işıklar: day, day2, golden, dusk, night, fa
#    Kıyafetler: adam, adam2, adam3, kadin, kadin2, nine, dede, cocuk,
#                legion, old, toga, civA, civB, civC, workA, workB

# 3) Ücretsiz seslendirme + zamanlama (tek satırda otomatik)
python3 tts.py script.txt -o voice.mp3 --timing work

# 4) Her şeyi üret: kareler -> müzik/SFX -> miks -> MP4 + QA
PLAYWRIGHT_BROWSERS_PATH=$HOME/.pw-browsers bash build.sh "Video Basligi" script.txt
# Çıktı: out/Video-Basligi.mp4  +  out/qa_sheet.jpg
```

`build.sh` zaten voice.mp3 ve work/phrases.json varsa TTS adımını atlar; sahne planını
gerçek ses uzunluğuna otomatik ölçekler ve `RESUME=1` ile kaldığın yerden devam eder.

## Ayrı adımlar (istersen)
```bash
python3 tts.py "Metin..." -o voice.mp3 --voice tr-TR-EmelNeural --timing work
python3 tts.py --list-voices                     # ücretsiz Türkçe sesleri listeler
python3 timing.py voice.mp3 script.txt --out work  # whisper yoksa sessizlik+hhece hizalaması
node render.mjs stills/a "0,30,60,120"          # ön izleme stilleri
python3 sheet.py stills/a stills/sheet.jpg 4    # contact sheet
python3 audio.py                                # music.wav + sfx.wav (stem)
python3 mix.py voice.mp3 music.wav sfx.wav      # müzik/SFX = sesin %50'si (−6 dB)
bash finish.sh "Video Basligi"                  # H.264 + AAC + loudness QA
```

## Ses kuralları
- `audio.py` **sadece stem yazar** (music.wav, sfx.wav); miksi elle yapma.
- `mix.py` müziği ve efektleri sesin gated-RMS'inin %50'sine (−6 dB) kilitler,
  efekt tepe değerini sesin 0,7 katıyla sınırlar. Ducking/kompresyon yoktur.
- `finish.sh` tüm mikse tek doğrusal kazanç uygular (−14 LUFS, −1 dBFS limiter).

## 3D motor (orijinal kit)
`bash kit/tools/setup.sh ~/shorts/proje3d` klasik three.js tabanlı motoru kurar
(daha sinematik ama daha yavaş; SKILL.md 3D sahne yazma kurallarını içerir).

## Dosya haritası
```
kit/engine/comic.js     2D motor: sahne planı + kamera + oyuncular + hareket
kit/engine/scenes.js    prosedürel sahne boyayıcıları ve ışık presets
kit/engine/cast_ext.js  ek kıyafetler, şapka/sakal/gözlük/atlıkuşak
kit/engine/toon.js      toonbase + roman birleşimi (setup2d.sh üretir)
kit/tools/tts.py        ücretsiz TTS + kelime/cümle zaman damgaları
kit/tools/mix.py        gated-RMS seviye kilidi
kit/tools/scale_storyboard.py  sahne planını ses uzunluğuna ölçekler
kit/tools/build.sh      uçtan uca otomatik hat
kit/example/demo/       Türkçe örnek: script + storyboard + jenerik audio.py
```
