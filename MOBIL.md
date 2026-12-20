# Mobil: TEK DOKUNUŞLA çizgi hikâye videosu

Telefonda (Termux) kurulum bir kez yapılır, sonrasında **ana ekrandaki widget'a
dokunmak yeterli**. Metni değiştirmediysen dokunuş videoyu anında açar; metni
değiştirdiysen yeni videoyu üretir ve açar.

## Bir kez kurulum
```bash
# 1) Zip'i ~/
cizgi-kit/ içine çıkar (yani ~/cizgi-kit/cizgi-hikaye/kit/... olsun)
# 2) Gerekli paketler (zaten kuruluysa atla)
pkg install -y python-numpy python-pillow chromium nodejs-lts ffmpeg
npm i -g playwright
# 3) Tek-tık betiğini ve widget kısayolunu kur
cp ~/cizgi-kit/cizgi-hikaye/kit/tools/tek-tik-mobil.sh ~/tek-tik-cizgi-hikaye.sh
chmod +x ~/tek-tik-cizgi-hikaye.sh
mkdir -p ~/.shortcuts
cp ~/cizgi-kit/cizgi-hikaye/kit/tools/tek-tik-kisayol.sh ~/.shortcuts/Cizgi-Hikaye-Video.sh
chmod +x ~/.shortcuts/Cizgi-Hikaye-Video.sh
```
Sonra ana ekranda **boş bir yere uzun bas → Widget'lar → Termux:Widget →
Cizgi-Hikaye-Video** seç. (Termux:Widget eklentisi zaten kurulu.)

## Kullanım
1. **Widget'a dokun** → rastgele seçilmiş bir Türkçe hikâyeden video üretilir
   ve oynatıcı açılır (~2-3 dk; ilk sefer TTS + kurulum dahil).
2. Kendi metnini kullanmak için:
   ```bash
   nano ~/cizgi-hikaye-mobil/metin.txt
   ```
   Kaydet, widget'a dokun. Sahne planı (mekan, ışık, oyuncu, ifade, hareket)
   metindeki anahtar kelimelerden **otomatik** çıkarılır.
3. Aynı metinle tekrar dokunursan video yeniden üretilmez, **hemen açılır**.

## Çıktılar
- `~/cizgi-hikaye-mobil/out/CizgiHikaye.mp4` — 1080×1920, 30 fps dikey video
- `~/cizgi-hikaye-mobil/out/qa_sheet.jpg` — kalite kontrol görseli
- `~/cizgi-hikaye-mobil/storyboard.json` — sahne planı (elle düzenlenebilir)

## Notlar
- Seslendirme `edge-tts` ile ücretsizdir ve internet ister. Çevrimdışı için
  `pkg install espeak` yeterli (kalite düşer).
- Çizim tamamen ücretsizdir: Python + canvas + sistem Chromium.
- `kit/example/hikayeler/` klasörüne kendi `.txt` hikâyelerini eklersen
  widget her seferinde bunlardan birini rastgele seçer.
