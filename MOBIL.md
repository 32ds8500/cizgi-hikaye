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
2. **Sadece bir konu yazıp hikâyeyi sistemin kurmasını istersen:**
   ```bash
   nano ~/cizgi-hikaye-mobil/konu.txt
   ```
   Örnek: `Eyfel Kulesi'ni satan adam` veya `çölde kaybolan çocuğun haritası`
   Kaydet, widget'a dokun. Sistem konudan 5 bölümlü Türkçe bir hikâye yazar,
   seslendirir ve sahneleri hikâyeye göre seçer.
3. **Kendi metnini kullanmak için** `konu.txt`'yi boşalt (veya sil) ve
   ```bash
   nano ~/cizgi-hikaye-mobil/metin.txt
   ```
   içine hikâyeni yaz. Kaydet, widget'a dokun.

Sahne planı (mekan, ışık, oyuncu, ifade, hareket) artık Türkçe ekleri de
tanıyan anahtar kelime eşleştirmesiyle metne göre seçilir; hikâye boyunca
aynı mekân ve karakter korunur, sadece cümledeki olaya göre sahne değişir.
4. Aynı metinle tekrar dokunursan video yeniden üretilmez, **hemen açılır**.

## Karaoke alt yazı
Video, seslendirme ile **eşzamanlı karaoke alt yazı** içerir: söylenen kelime
sarıya döner, henüz söylenmeyenler gri kalır. Kelime zamanları tts.py'den gelir;
`make_subs.py` bunları `web/subs.json`'e çevirir, motor da alttaki karartılmış
kutuya çizer. Alt yazı istemezsen `web/subs.json` dosyasını silmen yeterli.

Alt yazıyı kapatmak için: `rm ~/cizgi-hikaye-mobil/web/subs.json`

## Açılış
Widget doğrudan **Mi Video** uygulamasını çağırır (seçim sormaz). Cihazda
Video uygulaması yoksa `tek-tik-mobil.sh` içindeki `-p com.miui.videoplayer`
parametresini kaldır.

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
