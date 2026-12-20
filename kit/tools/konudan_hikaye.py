#!/usr/bin/env python3
"""Bir konudan (kısa cümleden) Türkçe, 5 bölümlü bir anlatı metni üretir.
Ücretsiz/çevrimdışıdır; şablonlar SKILL.md'deki hook -> setting -> escalation ->
mystery -> twist yapısını izler.

    python3 konudan_hikaye.py konu.txt hikaye.txt
"""
import re, sys, random

KONU = open(sys.argv[1], encoding="utf-8").read().strip().rstrip(".!?")
OUT = sys.argv[2]

def bul(kelimeler, default):
    k = KONU.lower()
    for w in kelimeler:
        if w in k: return w
    return default

MEKAN = bul(["deniz", "gemi", "liman", "köprü", "nehir", "orman", "ağaç", "sokak", "şehir",
             "kasaba", "çöl", "kum", "saray", "kale", "okul", "hastane", "pazar", "dağ", "tren"], "kasaba")
KARAKTER = bul(["çocuk", "kız", "oğlan", "kadın", "anne", "dede", "ihtiyar", "nine", "asker",
                "kral", "padişah", "işçi", "öğretmen", "doktor", "balıkçı", "hırsız"], "adam")
NESE = bul(["şapka", "anahtar", "saat", "harita", "mektup", "yüzük", "çiçek", "balık", "para",
            "tablo", "kamera", "telefon", "kapı", "ayakkabı", "ekmek", "kitap"], "sır")

# konudaki fiile göre olay örgüsü seç
if any(w in KONU.lower() for w in ["sat", "al", "ver", "değiş", "takas"]):
    if "satan" in KONU.lower():
        _nesne = KONU.lower().split("satan")[0].strip()
        _giris = f"Bir adam {_nesne} sattığını iddia etti."
    else:
        _giris = f"{KONU} iddiasında bulundu."
    skelet = [
        _giris,
        f"Herkes {MEKAN} kenarında buna güldü; kimse inanmadı.",
        "Adam ısrar etti, günler geçtikçe her şey daha da tuhaf oldu.",
        f"Meğer mesele {NESE} değil, onun adıymış.",
        f"Ve {KARAKTER} sonunda gülümsedi: asıl şey hiç {NESE} değildi.",
    ]
elif any(w in KONU.lower() for w in ["kaybol", "bul", "ara", "yitir", "unut"]):
    skelet = [
        f"Bir {KARAKTER} {NESE} kaybetti.",
        f"{MEKAN} boyunca her yeri aradı, herkese sordu.",
        "Herkes onun gereksiz yere telaş ettiğini söyledi.",
        f"Meğer {NESE} sandsığından çok daha yakındaymış.",
        f"Ama {KARAKTER} bulunca bile gülümsemedi; çünkü asıl mesele başkaydı.",
    ]
elif any(w in KONU.lower() for w in ["düş", "uç", "kaç", "koş", "yürü", "göç"]):
    skelet = [
        f"Bir {KARAKTER}, {KONU} bir sabah sıradan bir gün başladı.",
        f"Her şey {MEKAN} kenarında başladı ve bir anda değişti.",
        "Önce biri şaşırdı, sonra herkes birbirine baktı.",
        f"Meğer {NESE} göründüğü gibi değilmiş.",
        f"Ve işin sonunda {KARAKTER} hiç beklemediği bir şey öğrendi.",
    ]
else:
    skelet = [
        f"Bir {KARAKTER} {KONU} hakkında tuhaf bir şey fark etti.",
        f"Bu tuhaf olay {MEKAN} kenarında başladı.",
        "Herkes önce güldü, sonra birden ciddileşti.",
        f"Meğer her şey {NESE} yüzündenmiş.",
        f"Ve en sonunda {KARAKTER} gülümsedi; asıl sürpriz hiç beklenmiyordu.",
    ]

metin = "\n".join(skelet) + "\n"
open(OUT, "w", encoding="utf-8").write(metin)
print(f"konu -> hikâye ({len(' '.join(skelet).split())} kelime) -> {OUT}")
for s in skelet: print(" ", s)
