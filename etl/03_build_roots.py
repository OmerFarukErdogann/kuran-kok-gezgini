# 03_build_roots.py
# Amac: Corpus'tan "kokler" tablosunu cikarip CSV dosyasina yazmak.
# Calistirma (proje klasorunde):  python etl/03_build_roots.py
#
# Cikti: data/processed/roots.csv
# Sutunlar:
#   root_id      -> her koke verdigimiz sira numarasi (1, 2, 3 ...)
#   root_bw      -> kokun Buckwalter yazimi   (ornek: rHm)
#   root_ar      -> kokun Arapca yazimi       (ornek: رحم)
#   letter_count -> kac harfli (3 = sulasi, 4 = rubai)
#   frequency    -> Kuran'da kac kelimede gectigi

import csv
from pathlib import Path
from collections import Counter

from buckwalter import arapcaya

PROJE = Path(__file__).resolve().parent.parent
GIRDI = PROJE / "data" / "raw" / "quranic-corpus-morphology-0.4.txt"
CIKTI_KLASORU = PROJE / "data" / "processed"
CIKTI = CIKTI_KLASORU / "roots.csv"

# 1) EXTRACT: dosyayi oku, her kokun kac kez gectigini say.
kok_sayaci = Counter()
with open(GIRDI, encoding="utf-8") as f:
    for satir in f:
        if not satir.startswith("("):
            continue
        konum, form, etiket, ozellikler = satir.rstrip("\n").split("\t")
        for ozellik in ozellikler.split("|"):
            if ozellik.startswith("ROOT:"):
                kok_sayaci[ozellik[len("ROOT:"):]] += 1

# 2) TRANSFORM: her kok icin bir tablo satiri hazirla.
# En sik gecen kok 1 numara olsun diye siklik sirasina gore diziyoruz.
satirlar = []
for sira, (kok, sayi) in enumerate(kok_sayaci.most_common(), start=1):
    satirlar.append({
        "root_id": sira,
        "root_bw": kok,
        "root_ar": arapcaya(kok),
        "letter_count": len(kok),
        "frequency": sayi,
    })

# 3) LOAD (simdilik dosyaya): CSV olarak yaz.
CIKTI_KLASORU.mkdir(parents=True, exist_ok=True)  # klasor yoksa olustur
# "utf-8-sig": Excel'in Arapca harfleri dogru acmasi icin.
with open(CIKTI, "w", encoding="utf-8-sig", newline="") as f:
    yazici = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
    yazici.writeheader()      # ilk satir: sutun adlari
    yazici.writerows(satirlar)

# Kisa ozet
uclu = sum(1 for s in satirlar if s["letter_count"] == 3)
dortlu = sum(1 for s in satirlar if s["letter_count"] == 4)
print("Yazildi:", CIKTI)
print("Toplam kok :", len(satirlar))
print("Uc harfli  :", uclu)
print("Dort harfli:", dortlu)
print("Diger      :", len(satirlar) - uclu - dortlu)
