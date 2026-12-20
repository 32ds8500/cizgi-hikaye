#!/usr/bin/env bash
# Hızlı 2D çizgi-hikaye projesi oluşturur: bash tools/setup2d.sh <proje_dizini>
# WebGL/three.js gerekmez; sadece canvas + Playwright Chromium.
set -e
KIT="$(cd "$(dirname "$0")/.." && pwd)"; P="${1:?proje dizini gerekli}"
mkdir -p "$P/web" "$P/work" "$P/stills" "$P/out" "$P/node_modules"
cp "$KIT"/engine/*.js "$KIT"/engine/comic.html "$P/web/"
mv -f "$P/web/comic.html" "$P/web/index.html"
cp "$KIT"/tools/* "$P/" 2>/dev/null || true
cp "$KIT"/example/demo/storyboard.json "$P/storyboard.json" 2>/dev/null || true
cp "$KIT"/example/demo/script.txt "$P/script.txt" 2>/dev/null || true
cp "$KIT"/example/demo/audio.py "$P/audio.py" 2>/dev/null || true
[ -f "$P/storyboard.json" ] && cp "$P/storyboard.json" "$P/web/storyboard.json" || true

# toon tabanı: Pen / baş / yüz kütüphanesi (MIT, mromidev/claude-animated-shorts)
if [ ! -f "$KIT/vendor/toon.ts" ]; then
  mkdir -p "$KIT/vendor"
  TMP="$(mktemp -d)"; git clone -q --depth 1 https://github.com/mromidev/claude-animated-shorts "$TMP/cas"
  cp "$TMP/cas/templates/bridge/toon.ts" "$KIT/vendor/toon.ts"; rm -rf "$TMP"
fi
node -e "const m=require('node:module'),fs=require('fs');fs.writeFileSync('$P/web/toonbase.js',m.stripTypeScriptTypes(fs.readFileSync('$KIT/vendor/toon.ts','utf8'),{mode:'transform'}))"
cat "$P/web/toonbase.js" "$P/web/roman.js" > "$P/web/toon.js"

[ -e "$P/node_modules/playwright" ] || ln -sf "$(npm root -g)/playwright" "$P/node_modules/playwright"
echo "hazır: $P  (sonra: cd $P && bash build.sh 'Başlık')"
