# buckwalter.py
# Amac: Corpus'taki Latin harfli (Buckwalter) yaziyi Arapca harflere cevirmek.
# Ornek: "rHm" -> "رحم"
#
# Bu dosya bir "modul": tek basina is yapmaz, baska betikler onu kullanir.
#   from buckwalter import arapcaya
#   arapcaya("rHm")  ->  "رحم"

# Cevirme tablosu. Solda Buckwalter karakteri, sagda Arapca karsiligi.
# Python'da buna "sozluk" (dict) denir: anahtar -> deger.
TABLO = {
    # --- Harfler ---
    "'": "ء",  # hemze
    ">": "أ",  # elif ustu hemze
    "<": "إ",  # elif alti hemze
    "&": "ؤ",  # vav ustu hemze
    "}": "ئ",  # ya ustu hemze
    "|": "آ",  # medli elif
    "A": "ا",  # elif
    "{": "ٱ",  # vasla elifi
    "b": "ب",
    "p": "ة",  # te-merbuta
    "t": "ت",
    "v": "ث",
    "j": "ج",
    "H": "ح",
    "x": "خ",
    "d": "د",
    "*": "ذ",
    "r": "ر",
    "z": "ز",
    "s": "س",
    "$": "ش",
    "S": "ص",
    "D": "ض",
    "T": "ط",
    "Z": "ظ",
    "E": "ع",
    "g": "غ",
    "f": "ف",
    "q": "ق",
    "k": "ك",
    "l": "ل",
    "m": "م",
    "n": "ن",
    "h": "ه",
    "w": "و",
    "Y": "ى",  # elif-i maksure
    "y": "ي",
    "_": "ـ",  # uzatma cizgisi (tatvil)
    # --- Harekeler ---
    "a": "َ",  # ustun (fetha)
    "u": "ُ",  # otre (damme)
    "i": "ِ",  # esre (kesra)
    "F": "ً",  # iki ustun (tenvin)
    "N": "ٌ",  # iki otre
    "K": "ٍ",  # iki esre
    "~": "ّ",  # sedde
    "o": "ْ",  # sukun (cezm)
    "`": "ٰ",  # kucuk elif (hanceri elif)
    "^": "ٓ",  # medd isareti
    "#": "ٔ",  # ust hemze isareti
    # --- Kuran'a ozgu kucuk isaretler (vakif, kiraat) ---
    ":": "ۜ",
    "@": "۟",
    '"': "۠",
    "[": "ۢ",
    ";": "ۣ",
    ",": "ۥ",
    ".": "ۦ",
    "!": "ۨ",
    "-": "۪",
    "+": "۫",
    "%": "۬",
    "]": "ۭ",
}


def arapcaya(metin):
    """Buckwalter metni Arapca harflere cevirir."""
    sonuc = ""
    for harf in metin:
        # Tabloda varsa karsiligini, yoksa harfin kendisini ekle.
        sonuc += TABLO.get(harf, harf)
    return sonuc


# Bu blok sadece dosya dogrudan calistirilinca calisir
# (python etl/buckwalter.py). Baska betik import edince calismaz.
# Modulu denemek icin kullaniyoruz.
if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")  # Windows terminali Arapca yazabilsin
    ornekler = ["rHm", "smw", "Alh", "qwl", "ktb", "{som", "r~aHoma`ni"]
    for ornek in ornekler:
        print(ornek, "->", arapcaya(ornek))
