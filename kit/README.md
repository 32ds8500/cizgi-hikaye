# cartoon-short-kit (tamamlandı)

İki motor ve ücretsiz uçtan uca hat içerir:

- **2D motor (hızlı, önerilen):** `engine/comic.js` + `engine/scenes.js` + `engine/cast_ext.js`.
  Canvas tabanlı, WebGL/three.js gerekmez, ~0.25 sn/kare.
- **3D motor (sinematik):** `engine/main.js`, `paint.js`, `roman.js`, `motion.js`
  (three.js + headless Chromium, ink/DOF/geçişler).
- **Ses:** `tools/tts.py` (edge-tts, ücretsiz Türkçe neural sesler + zaman damgaları),
  `tools/mix.py` (müzik/SFX = sesin %50'si, gated-RMS kilit), `tools/finish.sh` (MP4 + QA).
- **Otomasyon:** `tools/setup2d.sh` (2D proje kurulumu), `tools/scale_storyboard.py`
  (sahne planını ses uzunluğuna uyarlar), `tools/build.sh` (metinden MP4'e tek komut).
- **Örnek:** `example/demo/` (Türkçe "Şapka" hikâyesi: script.txt + storyboard.json + audio.py).
  Orijinal 3D örnek: `example/soldier/`.

Telefonda **tek dokunuş** için kök dizindeki **MOBIL.md** dosyasına bakın:
`tools/tek-tik-mobil.sh` + `tools/tek-tik-kisayol.sh` widget kısayolu olarak kurulur.
`tools/auto_storyboard.py` herhangi bir Türkçe metinden sahne planı üretir;
`example/hikayeler/` rastgele seçilen örnek hikâyeler içerir.

Başlangıç için kök dizindeki **KULLANIM.md** dosyasına bakın.

```bash
bash tools/setup2d.sh ~/shorts/demo && cd ~/shorts/demo
python3 tts.py script.txt -o voice.mp3 --timing work
bash build.sh "Sapka" script.txt
```
