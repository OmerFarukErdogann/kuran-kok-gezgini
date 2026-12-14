# 02_top_roots.py
# Amac: Kuran'da en sik gecen kokleri bulmak.
# Calistirma (proje klasorunde):  python etl/02_top_roots.py

import sys
from pathlib import Path
from collections import Counter  # Counter: "sayac". Her seyin kac kez gectigini tutar.

# Kendi yazdigimiz modulden arapcaya fonksiyonunu aliyoruz.
from buckwalter import arapcaya

sys.stdout.reconfigure(encoding="utf-8")  # Windows terminali Arapca yazabilsin

PROJE = Path(__file__).resolve().parent.parent
DOSYA = PROJE / "data" / "raw" / "quranic-corpus-morphology-0.4.txt"

# Sayac: anahtar kok, deger kac kez gectigi.  ornek: {"rHm": 339, ...}
kok_sayaci = Counter()

with open(DOSYA, encoding="utf-8") as f:
    for satir in f:
        if not satir.startswith("("):
            continue
        konum, form, etiket, ozellikler = satir.rstrip("\n").split("\t")

        for ozellik in ozellikler.split("|"):
            if ozellik.startswith("ROOT:"):
                kok = ozellik[len("ROOT:"):]
                kok_sayaci[kok] += 1  # bu kokun sayisini 1 artir

# most_common(10): en cok gecen 10 tanesini buyukten kucuge verir.
print("Sira  Kok   Buckwalter  Gecme sayisi")
print("----  ----  ----------  ------------")
for sira, (kok, sayi) in enumerate(kok_sayaci.most_common(10), start=1):
    print(f"{sira:>4}  {arapcaya(kok):<4}  {kok:<10}  {sayi:>12}")

print()
print("Toplam koklu kelime :", sum(kok_sayaci.values()))
print("Farkli kok sayisi   :", len(kok_sayaci))
