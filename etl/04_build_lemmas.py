# 04_build_lemmas.py
# Amac: Corpus'tan "lemmalar" tablosunu cikarip CSV dosyasina yazmak.
# ONCE 03_build_roots.py calistirilmis olmali (roots.csv'yi kullaniyoruz).
# Calistirma (proje klasorunde):  python etl/04_build_lemmas.py
#
# Cikti: data/processed/lemmas.csv
# Sutunlar:
#   lemma_id  -> her lemmaya verdigimiz sira numarasi
#   lemma_bw  -> lemmanin Buckwalter yazimi  (ornek: r~aHoma`n)
#   lemma_ar  -> lemmanin Arapca yazimi      (ornek: رَّحْمَٰن)
#   root_id   -> bagli oldugu kokun numarasi (roots.csv'deki root_id)
#                Koku olmayan lemmalarda bos kalir.
#   pos       -> sozcuk turu (N isim, V fiil, ADJ sifat ...). En sik gorulen.
#   frequency -> Kuran'da kac kez gectigi

import csv
from pathlib import Path
from collections import Counter

from buckwalter import arapcaya

PROJE = Path(__file__).resolve().parent.parent
GIRDI = PROJE / "data" / "raw" / "quranic-corpus-morphology-0.4.txt"
KOKLER = PROJE / "data" / "processed" / "roots.csv"
CIKTI = PROJE / "data" / "processed" / "lemmas.csv"

# 0) roots.csv'yi oku: "kok yazimi -> root_id" sozlugu kur.
#    ornek: {"Alh": 1, "qwl": 2, ...}
kok_numarasi = {}
with open(KOKLER, encoding="utf-8-sig") as f:
    for satir in csv.DictReader(f):
        kok_numarasi[satir["root_bw"]] = int(satir["root_id"])


def ozellik_bul(ozellikler, on_ek):
    """'STEM|POS:N|LEM:...|ROOT:...' icinden on_ek ile baslayani dondurur.
    ornek: ozellik_bul(..., "ROOT:") -> "rHm". Yoksa None."""
    for ozellik in ozellikler.split("|"):
        if ozellik.startswith(on_ek):
            return ozellik[len(on_ek):]
    return None


# 1) EXTRACT: her lemmanin kokunu, kac kez gectigini ve sozcuk turlerini topla.
lemma_sayaci = Counter()   # lemma -> kac kez
lemma_koku = {}            # lemma -> kok (ya da None)
lemma_turleri = {}         # lemma -> Counter({"N": 5, "ADJ": 2})

with open(GIRDI, encoding="utf-8") as f:
    for satir in f:
        if not satir.startswith("("):
            continue
        konum, form, etiket, ozellikler = satir.rstrip("\n").split("\t")

        lemma = ozellik_bul(ozellikler, "LEM:")
        if lemma is None:      # lemmasi olmayan parca (on ek, son ek) -> atla
            continue

        lemma_sayaci[lemma] += 1
        lemma_koku[lemma] = ozellik_bul(ozellikler, "ROOT:")
        lemma_turleri.setdefault(lemma, Counter())[ozellik_bul(ozellikler, "POS:")] += 1

# 2) TRANSFORM: her lemma icin bir tablo satiri hazirla.
satirlar = []
for sira, (lemma, sayi) in enumerate(lemma_sayaci.most_common(), start=1):
    kok = lemma_koku[lemma]
    satirlar.append({
        "lemma_id": sira,
        "lemma_bw": lemma,
        "lemma_ar": arapcaya(lemma),
        # Kok varsa numarasini yaz, yoksa bos birak.
        "root_id": kok_numarasi[kok] if kok else "",
        # En sik gorulen sozcuk turu
        "pos": lemma_turleri[lemma].most_common(1)[0][0],
        "frequency": sayi,
    })

# 3) LOAD: CSV olarak yaz.
with open(CIKTI, "w", encoding="utf-8-sig", newline="") as f:
    yazici = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
    yazici.writeheader()
    yazici.writerows(satirlar)

koklu = sum(1 for s in satirlar if s["root_id"] != "")
print("Yazildi:", CIKTI)
print("Toplam lemma :", len(satirlar))
print("Koku olan    :", koklu)
print("Koku olmayan :", len(satirlar) - koklu)
