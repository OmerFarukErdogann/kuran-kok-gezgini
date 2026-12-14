# 05_build_words.py
# Amac: Corpus'tan "kelimeler" tablosunu cikarip CSV dosyasina yazmak.
# ONCE 03_build_roots.py ve 04_build_lemmas.py calistirilmis olmali.
# Calistirma (proje klasorunde):  python etl/05_build_words.py
#
# Corpus'ta her satir bir kelime PARCASI. Burada ayni kelimeye ait
# parcalari birlestirip her kelime icin TEK satir uretiyoruz.
#
# Cikti: data/processed/words.csv
# Sutunlar:
#   word_id   -> her kelimeye verdigimiz sira numarasi (Kuran sirasiyla)
#   surah     -> sure numarasi
#   ayah      -> ayet numarasi
#   word_no   -> ayetteki kacinci kelime
#   location  -> "sure:ayet:kelime" (ornek: 1:1:3)
#   form_bw   -> kelimenin tamami, Buckwalter (parcalar birlesik)
#   form_ar   -> kelimenin tamami, Arapca
#   lemma_id  -> kelimenin lemmasi (lemmas.csv'deki lemma_id). Yoksa bos.
#   pos       -> kelimenin ana parcasinin sozcuk turu
#
# Kural: Bir kelimede birden fazla lemma varsa (ornek: mimma = min + ma),
# KOKU OLAN parcanin lemmasi secilir; hicbiri koklu degilse ilk lemma.
# Tek istisna 20:94:2 (yebne'umme): iki koklu parca var, ilki (ibn) secilir.

import csv
from pathlib import Path

from buckwalter import arapcaya

PROJE = Path(__file__).resolve().parent.parent
GIRDI = PROJE / "data" / "raw" / "quranic-corpus-morphology-0.4.txt"
LEMMALAR = PROJE / "data" / "processed" / "lemmas.csv"
CIKTI = PROJE / "data" / "processed" / "words.csv"

# 0) lemmas.csv'yi oku: "lemma yazimi -> lemma_id" sozlugu.
lemma_numarasi = {}
with open(LEMMALAR, encoding="utf-8-sig") as f:
    for satir in csv.DictReader(f):
        lemma_numarasi[satir["lemma_bw"]] = int(satir["lemma_id"])


def ozellik_bul(ozellikler, on_ek):
    """'STEM|POS:N|LEM:...|ROOT:...' icinden on_ek ile baslayani dondurur."""
    for ozellik in ozellikler.split("|"):
        if ozellik.startswith(on_ek):
            return ozellik[len(on_ek):]
    return None


# 1) EXTRACT: parcalari kelimelere gore grupla.
#    kelimeler sozlugu: (sure, ayet, kelime) -> o kelimenin parcalari listesi
#    Python sozlukleri ekleme sirasini korur, yani Kuran sirasi bozulmaz.
kelimeler = {}
with open(GIRDI, encoding="utf-8") as f:
    for satir in f:
        if not satir.startswith("("):
            continue
        konum, form, etiket, ozellikler = satir.rstrip("\n").split("\t")
        sure, ayet, kelime, parca = map(int, konum.strip("()").split(":"))
        kelimeler.setdefault((sure, ayet, kelime), []).append(
            {"form": form, "etiket": etiket, "ozellikler": ozellikler}
        )

# 2) TRANSFORM: her kelime icin tek bir tablo satiri hazirla.
satirlar = []
for sira, ((sure, ayet, kelime), parcalar) in enumerate(kelimeler.items(), start=1):
    # Kelimenin tam yazimi: parcalarin yan yana eklenmesi.  bi + somi -> bisomi
    tam_form = "".join(p["form"] for p in parcalar)

    # Lemmasi olan parcalar (gövdeler)
    lemmali = [p for p in parcalar if ozellik_bul(p["ozellikler"], "LEM:")]
    # Once koku olan parcayi ara; yoksa ilk lemmali parca; o da yoksa None.
    koklu = [p for p in lemmali if ozellik_bul(p["ozellikler"], "ROOT:")]
    ana = (koklu or lemmali or [None])[0]

    if ana:
        lemma_id = lemma_numarasi[ozellik_bul(ana["ozellikler"], "LEM:")]
        pos = ozellik_bul(ana["ozellikler"], "POS:")
    else:
        # Lemmasi olmayan kelime (huruf-u mukattaa, bagimsiz zamir)
        lemma_id = ""
        govde = next((p for p in parcalar if p["ozellikler"].startswith("STEM")), parcalar[0])
        pos = ozellik_bul(govde["ozellikler"], "POS:")

    satirlar.append({
        "word_id": sira,
        "surah": sure,
        "ayah": ayet,
        "word_no": kelime,
        "location": f"{sure}:{ayet}:{kelime}",
        "form_bw": tam_form,
        "form_ar": arapcaya(tam_form),
        "lemma_id": lemma_id,
        "pos": pos,
    })

# 3) LOAD: CSV olarak yaz.
with open(CIKTI, "w", encoding="utf-8-sig", newline="") as f:
    yazici = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
    yazici.writeheader()
    yazici.writerows(satirlar)

lemmali_sayi = sum(1 for s in satirlar if s["lemma_id"] != "")
print("Yazildi:", CIKTI)
print("Toplam kelime  :", len(satirlar))
print("Lemmasi olan   :", lemmali_sayi)
print("Lemmasi olmayan:", len(satirlar) - lemmali_sayi)
