# 06_build_surahs.py
# Amac: "sureler" tablosunu cikarip CSV dosyasina yazmak.
# ONCE 05_build_words.py calistirilmis olmali (ayet sayilarini karsilastiriyoruz).
# Calistirma (proje klasorunde):  python etl/06_build_surahs.py
#
# Kaynak: Tanzil Project (https://tanzil.net), quran-data.xml, lisans: CC-BY
# Turkce sure adlari Tanzil'de yok, asagidaki listede elle yazildi.
#
# Cikti: data/processed/surahs.csv
# Sutunlar:
#   surah_id         -> sure numarasi (1-114)
#   name_ar          -> Arapca adi
#   name_tr          -> Turkce adi
#   ayah_count       -> ayet sayisi
#   revelation_type  -> Mekki / Medeni
#   revelation_order -> inis sirasi (Tanzil'e gore)

import csv
import sys
import xml.etree.ElementTree as ET  # XML dosyasi okumak icin
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

PROJE = Path(__file__).resolve().parent.parent
GIRDI = PROJE / "data" / "raw" / "tanzil" / "quran-data.xml"
KELIMELER = PROJE / "data" / "processed" / "words.csv"
CIKTI = PROJE / "data" / "processed" / "surahs.csv"

# Mushaf sirasiyla 114 sure adi. split(",") yaziyi virgullerden bolup liste yapar.
TURKCE_ADLAR = [ad.strip() for ad in """
Fâtiha, Bakara, Âl-i İmrân, Nisâ, Mâide, En'âm, A'râf, Enfâl, Tevbe, Yûnus,
Hûd, Yûsuf, Ra'd, İbrâhîm, Hicr, Nahl, İsrâ, Kehf, Meryem, Tâhâ,
Enbiyâ, Hac, Mü'minûn, Nûr, Furkân, Şuarâ, Neml, Kasas, Ankebût, Rûm,
Lokmân, Secde, Ahzâb, Sebe', Fâtır, Yâsîn, Sâffât, Sâd, Zümer, Mü'min,
Fussilet, Şûrâ, Zuhruf, Duhân, Câsiye, Ahkâf, Muhammed, Fetih, Hucurât, Kâf,
Zâriyât, Tûr, Necm, Kamer, Rahmân, Vâkıa, Hadîd, Mücâdele, Haşr, Mümtehine,
Saf, Cuma, Münâfikûn, Teğâbün, Talâk, Tahrîm, Mülk, Kalem, Hâkka, Meâric,
Nûh, Cin, Müzzemmil, Müddessir, Kıyâmet, İnsân, Mürselât, Nebe', Nâziât, Abese,
Tekvîr, İnfitâr, Mutaffifîn, İnşikâk, Burûc, Târık, A'lâ, Gâşiye, Fecr, Beled,
Şems, Leyl, Duhâ, İnşirâh, Tîn, Alak, Kadir, Beyyine, Zilzâl, Âdiyât,
Kâria, Tekâsür, Asr, Hümeze, Fîl, Kureyş, Mâûn, Kevser, Kâfirûn, Nasr,
Tebbet, İhlâs, Felak, Nâs
""".split(",")]

INIS_YERI = {"Meccan": "Mekki", "Medinan": "Medeni"}

# 1) EXTRACT: XML'deki butun <sura .../> satirlarini al.
sureler = ET.parse(GIRDI).getroot().findall("./suras/sura")

# Liste eksik ya da fazlaysa adlar kayar; o yuzden hemen dur.
if not (len(sureler) == len(TURKCE_ADLAR) == 114):
    sys.exit(f"HATA: 114 sure bekleniyordu. XML: {len(sureler)}, adlar: {len(TURKCE_ADLAR)}")

# 2) TRANSFORM: her sure icin bir tablo satiri hazirla.
satirlar = []
for sure, turkce_ad in zip(sureler, TURKCE_ADLAR):  # zip: iki listeyi yan yana gezer
    satirlar.append({
        "surah_id": int(sure.get("index")),
        "name_ar": sure.get("name"),
        "name_tr": turkce_ad,
        "ayah_count": int(sure.get("ayas")),
        "revelation_type": INIS_YERI[sure.get("type")],
        "revelation_order": int(sure.get("order")),
    })

# 3) LOAD: CSV olarak yaz.
with open(CIKTI, "w", encoding="utf-8-sig", newline="") as f:
    yazici = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
    yazici.writeheader()
    yazici.writerows(satirlar)

# 4) DOGRULAMA: Tanzil'in ayet sayilari words.csv ile ayni mi?
ayetler = {}  # sure numarasi -> o suredeki farkli ayet numaralari
with open(KELIMELER, encoding="utf-8-sig") as f:
    for satir in csv.DictReader(f):
        ayetler.setdefault(int(satir["surah"]), set()).add(int(satir["ayah"]))

farklilar = [s["name_tr"] for s in satirlar
             if len(ayetler.get(s["surah_id"], set())) != s["ayah_count"]]

print("Yazildi:", CIKTI)
print("Toplam sure :", len(satirlar))
print("Toplam ayet :", sum(s["ayah_count"] for s in satirlar))
print("Mekki       :", sum(1 for s in satirlar if s["revelation_type"] == "Mekki"))
print("Medeni      :", sum(1 for s in satirlar if s["revelation_type"] == "Medeni"))
print("Ayet sayisi tutmayan sure:", farklilar if farklilar else "yok")
