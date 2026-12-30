# main.py
# Amac: Projenin API'si, yani "garson".
# Site (musteri) bir adres ister, bu program veritabanindan cevabi getirir.
#
# Calistirma (proje klasorunde, once: source ~/kuran-venv/Scripts/activate):
#   uvicorn api.main:app --reload
# Sonra tarayicida ac:  http://127.0.0.1:8000/kok/klm
# Durdurmak icin terminalde: Ctrl+C

from pathlib import Path

import psycopg                        # PostgreSQL ile konusan paket
from dotenv import dotenv_values      # .env dosyasini okuyan paket
from fastapi import FastAPI, HTTPException

app = FastAPI(title="Kuran Kök Gezgini API")

# Sifre kodun icinde DEGIL, .env dosyasinda durur (GitHub'a gitmez).
ENV_DOSYASI = Path(__file__).resolve().parent.parent / ".env"


def veritabanina_baglan():
    """Mutfagin kapisini acar: kuran_kok veritabanina baglanir."""
    ayarlar = dotenv_values(ENV_DOSYASI)
    if not ayarlar.get("DB_PASSWORD"):
        raise HTTPException(status_code=503, detail=".env dosyasında DB_PASSWORD bulunamadı")
    try:
        return psycopg.connect(
            host="127.0.0.1",
            port=ayarlar.get("DB_PORT") or 5432,
            dbname="kuran_kok",
            user="postgres",
            password=ayarlar["DB_PASSWORD"],
            connect_timeout=5,
        )
    except psycopg.OperationalError:
        raise HTTPException(status_code=503, detail="Veritabanına bağlanılamadı (şifre yanlış ya da PostgreSQL kapalı)")


@app.get("/")
def ana_sayfa():
    return {"mesaj": "Merhaba, ben garsonum. Bana bir kök sor."}


# {kok} degisken kisim: /kok/klm istenirse kok = "klm" olur
@app.get("/kok/{kok}")
def kok_getir(kok: str):
    # with: is bitince baglantiyi kendiliginden kapatir
    with veritabanina_baglan() as baglanti:
        # %s yerine kok guvenli sekilde konur (kullanici SQL komutu sokusturamaz)
        satir = baglanti.execute(
            "SELECT root_ar, letter_count, frequency FROM roots WHERE root_bw = %s",
            (kok,),
        ).fetchone()             # fetchone: tek satir getir, yoksa None

    if satir is None:
        raise HTTPException(status_code=404, detail="Bu kök bulunamadı")

    return {"kok": satir[0], "harf_sayisi": satir[1], "gecme_sayisi": satir[2]}


# Veritabanindaki kisa tur kodlarinin Turkcesi. Listede olmayan kod oldugu gibi kalir.
TURLER = {"N": "isim", "V": "fiil", "ADJ": "sıfat", "PN": "özel isim"}


# Bir kokten tureyen kelimeler (lemmalar). Ornek: /kok/klm/lemmalar
# Sitede kokun etrafinda dallanacak kelimeler buradan gelecek.
@app.get("/kok/{kok}/lemmalar")
def lemmalari_getir(kok: str):
    with veritabanina_baglan() as baglanti:
        # db/03_queries.sql dosyasindaki 2. sorgunun aynisi
        satirlar = baglanti.execute(
            """
            SELECT lemmas.lemma_ar, lemmas.pos, lemmas.frequency
            FROM roots
            JOIN lemmas ON lemmas.root_id = roots.root_id
            WHERE roots.root_bw = %s
            ORDER BY lemmas.frequency DESC, lemmas.lemma_id
            """,
            (kok,),
        ).fetchall()             # fetchall: butun satirlari getir

    if not satirlar:
        raise HTTPException(status_code=404, detail="Bu kök bulunamadı")

    # Her satiri "isim: deger" bicimine cevirip listeye koy
    lemmalar = []
    for lemma, tur, sayi in satirlar:
        lemmalar.append({"lemma": lemma, "tur": TURLER.get(tur, tur), "gecme_sayisi": sayi})

    return {"lemma_sayisi": len(lemmalar), "lemmalar": lemmalar}
