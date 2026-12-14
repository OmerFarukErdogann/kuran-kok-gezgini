# 01_explore.py
# Amac: Corpus dosyasini okuyup temel sayilari cikarmak.
# Calistirma (proje klasorunde):  python etl/01_explore.py

from pathlib import Path

# Dosyanin yolu. __file__ bu betigin kendisi; .parent.parent ile
# etl klasorunden proje klasorune cikiyoruz. Boylece betik hangi
# klasorden calistirilirsa calistirilsin dosyayi bulur.
PROJE = Path(__file__).resolve().parent.parent
DOSYA = PROJE / "data" / "raw" / "quranic-corpus-morphology-0.4.txt"

# Saydiklarimizi tutacagimiz "kume"ler (set).
# Kume, ayni seyi iki kez eklesen de bir kez tutar.
# Boylece "kac farkli kelime/kok/ayet var" sorusunu kolayca cevaplariz.
kelimeler = set()   # ornek: (1, 1, 4)  -> sure, ayet, kelime
ayetler = set()     # ornek: (1, 1)     -> sure, ayet
kokler = set()      # ornek: "rHm"
parca_sayisi = 0    # dosyadaki veri satiri (parca) sayisi

# Dosyayi ac. encoding="utf-8": karakterleri dogru okumak icin.
with open(DOSYA, encoding="utf-8") as f:
    for satir in f:
        # Veri satirlari "(" ile baslar. Bastaki aciklama satirlarini
        # ve "LOCATION ..." baslik satirini atliyoruz.
        if not satir.startswith("("):
            continue

        # Satiri tab karakterinden 4 sutuna bol.
        konum, form, etiket, ozellikler = satir.rstrip("\n").split("\t")
        parca_sayisi += 1

        # "(1:1:4:2)" -> parantezleri at -> "1:1:4:2" -> [1, 1, 4, 2]
        sure, ayet, kelime, parca = map(int, konum.strip("()").split(":"))
        kelimeler.add((sure, ayet, kelime))
        ayetler.add((sure, ayet))

        # Ozellikler "|" ile ayrilmis: STEM|POS:ADJ|LEM:...|ROOT:rHm|...
        # Icinde "ROOT:" ile baslayan varsa kok odur.
        for ozellik in ozellikler.split("|"):
            if ozellik.startswith("ROOT:"):
                kokler.add(ozellik[len("ROOT:"):])

# Sonuclari yazdir.
print("Parca (satir) sayisi :", parca_sayisi)
print("Kelime sayisi        :", len(kelimeler))
print("Ayet sayisi          :", len(ayetler))
print("Farkli kok sayisi    :", len(kokler))
