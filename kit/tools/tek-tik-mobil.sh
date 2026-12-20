#!/data/data/com.termux/files/usr/bin/bash
# TEK DOKUNUŞ: metin -> ücretsiz ses -> otomatik sahne planı -> çizgi film -> MP4 -> aç
# Termux:Widget kısayolu veya herhangi bir yerden: bash ~/tek-tik-cizgi-hikaye.sh
set -e
export PATH="$PREFIX/bin:$PATH"
export PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-$HOME/.pw-browsers}"

KIT="${KIT:-$HOME/cizgi-kit/cizgi-hikaye/kit}"
PROJ="$HOME/cizgi-hikaye-mobil"
METIN="$PROJ/metin.txt"
VIDEO="$PROJ/out/CizgiHikaye.mp4"
# Android oynatıcıları Termux'un özel alanındaki dosyayı açamadığı için
# paylaşımlı Downloads klasörüne kopyalayıp oradan açıyoruz.
PAYLASIM="$HOME/storage/downloads/Cizgi-Hikaye.mp4"
OYNATICI="$HOME/storage/downloads/Cizgi-Hikaye-oynat.html"
[ -d "$HOME/storage/downloads" ] || mkdir -p "$HOME/storage/downloads"

# İlk çalıştırma: projeyi kur, rastgele bir Türkçe hikâye seç
if [ ! -f "$PROJ/web/index.html" ]; then
  bash "$KIT/tools/setup2d.sh" "$PROJ"
fi
if [ ! -f "$METIN" ]; then
  cp "$(find "$KIT/example/hikayeler" -name '*.txt' | shuf -n 1)" "$METIN"
fi

# Araçları ve motoru güncel tut
for f in "$KIT/tools/"*.py "$KIT/tools/"*.sh "$KIT/tools/"*.mjs; do cp -f "$f" "$PROJ/"; done
cp -f "$KIT/engine/"*.js "$PROJ/web/"

cd "$PROJ"
MD5=$(md5sum "$METIN" | cut -d' ' -f1)

# Metin aynıysa ve video hazırsa sadece aç (tek dokunuş = anında oynat)
if [ -f "$VIDEO" ] && [ "$(cat .md5 2>/dev/null || true)" = "$MD5" ]; then
  cp -f "$VIDEO" "$PAYLASIM"
  python3 make_player.py "$PAYLASIM" "$OYNATICI"
  termux-open "$OYNATICI"
  exit 0
fi

echo "🎬 Çizgi hikâye hazırlanıyor..."
if [ ! -f voice.mp3 ] || [ "$(cat .md5 2>/dev/null || true)" != "$MD5" ]; then
  echo "1/4  Ücretsiz seslendirme (edge-tts)..."
  python3 tts.py "$METIN" -o voice.mp3 --timing work
  echo "2/4  Otomatik sahne planı..."
  python3 auto_storyboard.py "$METIN" work/phrases.json storyboard.json
  cp storyboard.json web/storyboard.json
  echo "$MD5" > .md5
  rm -rf frames stills
else
  echo "1/4  Ses hazır, 2/4 sahne planı hazır."
fi

echo "3/4  Kareler çiziliyor ve ses miksleniyor..."
bash build.sh "CizgiHikaye" "$METIN"

echo "4/4  Video hazır, tarayıcı oynatıcısı açılıyor..."
cp -f "$VIDEO" "$PAYLASIM"
python3 make_player.py "$PAYLASIM" "$OYNATICI"
termux-open "$OYNATICI"
