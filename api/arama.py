# arama.py
# Amac: Kullanicinin yazdigi kelimeden kokleri bulmak.
#   "kalem"  -> قلم ve كلم      "rahmet" -> رحم      "كتاب" -> كتب
#
# FIKIR: Turkcede sesli harfler degisir ama sessizler kalir.
#   kalem  -> sesliler atilir -> klm
#   Arapca قَلَم -> harfler Turkceye cevrilir, sesliler atilir -> klm
# Ikisi ayni "iskelet" ise eslesti demektir.
# Kaf (ق) ve kef (ك) Turkcede ayni "k" oldugu icin ikisi de sonucta cikar.

import re
import unicodedata
from difflib import SequenceMatcher  # iki yazinin benzerligini olcer (0 ile 1 arasi)

# Buckwalter harfi -> Turkce karsiligi. Birden fazlaysa hepsi denenir (ض: farz / kadi).
# Listede olmayanlar (sesliler, elif, hemze, ayn, isaretler) iskelete girmez.
HARFLER = {
    "b": "b", "t": "t", "v": "s", "j": "c", "H": "h", "x": "h", "d": "d", "*": "z",
    "r": "r", "z": "z", "s": "s", "$": "ş", "S": "s", "D": "dz", "T": "t", "Z": "z",
    "g": "g", "f": "f", "q": "k", "k": "k", "l": "l", "m": "m", "n": "n", "h": "h",
    "w": "v", "y": "y",
}
SESLILER = {"a": "a", "i": "i", "u": "u", "A": "a", "`": "a", "Y": "a", "|": "a"}
# Turkce yazimdaki farkli harfleri tek harfte topla (kitap -> kitab)
TURKCE = str.maketrans({"ğ": "g", "p": "b", "ç": "c", "j": "c", "q": "k", "w": "v", "x": "h"})
ARAPCA = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ؤ": "و", "ئ": "ي", "ـ": ""})


def tekrarlari_sil(yazi):
    """kelleme -> kll -> kl gibi: yan yana ayni harfi teke indirir."""
    return re.sub(r"(.)\1+", r"\1", yazi)


def okunuslar(bw):
    """Buckwalter yazidan olasi Turkce okunuslari uretir. qalam -> {kalam}"""
    bw = bw.replace("w`", "`")              # salaw`p -> salat (yazilan ama okunmayan vav)
    bw = re.sub(r"uw(?![aiu~])", "u", bw)   # uzun u: nuwr -> nur
    bw = re.sub(r"iy(?![aiu~])", "i", bw)   # uzun i: diyn -> din
    sonuclar = {""}
    for harf in bw:
        if harf == "p":                     # te-merbuta: rahmet (t var), kelime (t yok)
            secenekler = ["t", ""]
        else:
            secenekler = list((HARFLER | SESLILER).get(harf, "")) or [""]
        sonuclar = {s + h for s in sonuclar for h in secenekler}
    return {tekrarlari_sil(s) for s in sonuclar} - {""}


def seslileri_sil(yazi):
    """kalam -> klm"""
    return tekrarlari_sil(re.sub(r"[^bcdfghklmnrsştvyz]", "", yazi))


def arapca_iskeletler(bw):
    """qalam -> {klm}"""
    return {seslileri_sil(o) for o in okunuslar(bw)} - {""}


def turkce_okunus(yazi):
    """Arapcada 3 sesli var: a, i, u. Turkce seslileri bunlara indirir. kalem -> kalam"""
    yazi = kucult(yazi).translate(str.maketrans("eâıîoöüû", "aaiiuuuu"))
    return tekrarlari_sil(re.sub(r"[^abcdfghiklmnrsştuvyz]", "", yazi))


def kucult(yazi):
    """Turkce kurala gore kucuk harf (I -> i degil, ı) ve harf birlestirme."""
    return yazi.replace("I", "ı").replace("İ", "i").lower().translate(TURKCE)


def turkce_iskeletler(yazi):
    """Kullanicinin yazisindan iskelet uretir. kalem -> {klm}"""
    iskelet = seslileri_sil(kucult(yazi))
    sonuclar = {iskelet}
    if iskelet.endswith("t"):               # Turkcede sondaki d, t olur: ahmed -> ahmet
        sonuclar.add(iskelet[:-1] + "d")
    return sonuclar - {""}


def arapca_sade(yazi):
    """Harekeleri atar, elif cesitlerini birlestirir. Kucuk elif iki sekilde denenir."""
    sonuclar = set()
    for y in (yazi.replace("\u0670", "ا"), yazi):
        y = "".join(h for h in y if unicodedata.category(h) != "Mn")
        sonuclar.add(re.sub(r"[\s-]", "", y).translate(ARAPCA))
    return sonuclar


def dizin_kur(satirlar):
    """Butun lemmalari bir kez hazirlar: her biri icin iskelet ve sade Arapca."""
    dizin = []
    for root_bw, root_ar, kok_sayisi, lemma_bw, lemma_ar, lemma_sayisi in satirlar:
        dizin.append({
            "kod": root_bw, "kok": root_ar, "gecme_sayisi": kok_sayisi,
            "lemma": lemma_ar, "lemma_sayisi": lemma_sayisi,
            "kok_iskelet": arapca_iskeletler(root_bw), "iskelet": arapca_iskeletler(lemma_bw),
            "okunus": okunuslar(lemma_bw),
            "kok_sade": arapca_sade(root_ar), "sade": arapca_sade(lemma_ar),
        })
    return dizin


def ara(dizin, yazi, en_fazla=10):
    """Eslesen kokleri dondurur. Once tam yazilan kok, sonra okunusu en cok benzeyen."""
    yazi = yazi.strip()
    arapca_mi = any("\u0600" <= h <= "\u06FF" for h in yazi)
    if arapca_mi:
        aranan = arapca_sade(yazi)
        aranan |= {a[2:] for a in aranan if a.startswith("ال") and len(a) > 4}  # basindaki "el"
        kok_alani, lemma_alani = "kok_sade", "sade"
    else:
        aranan = turkce_iskeletler(re.sub(r"[\s-]", "", yazi))
        kok_alani, lemma_alani = "kok_iskelet", "iskelet"

    okunus = turkce_okunus(yazi)
    bulunan = {}
    for d in dizin:                          # dizin lemma sikligina gore sirali
        lemma_uydu = bool(aranan & d[lemma_alani])
        if not (lemma_uydu or aranan & d[kok_alani] or yazi == d["kod"]):
            continue
        # Sesliler de tutuyorsa benzerlik yuksek olur: "iman" yazinca إِيمَٰن one gecer
        benzerlik = 0.0
        if lemma_uydu:
            benzerlik = 1.0 if arapca_mi else max(
                SequenceMatcher(None, okunus, o).ratio() for o in d["okunus"])
        onceki = bulunan.get(d["kod"])
        if onceki is None or benzerlik > onceki["benzerlik"]:
            bulunan[d["kod"]] = {
                "kod": d["kod"], "kok": d["kok"], "gecme_sayisi": d["gecme_sayisi"],
                "ornek_kelime": d["lemma"], "benzerlik": benzerlik,
            }

    sirali = sorted(bulunan.values(),
                    key=lambda k: (k["kod"] != yazi, -k["benzerlik"], -k["gecme_sayisi"]))
    # benzerlik sadece siralama icindi, cevapta gondermiyoruz
    return [{a: v for a, v in k.items() if a != "benzerlik"} for k in sirali[:en_fazla]]
