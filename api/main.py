# main.py
# Amac: Projenin API'si, yani "garson".
# Site (musteri) bir adres ister, bu program veritabanindan cevabi getirir.
#
# Calistirma (proje klasorunde, once: source ~/kuran-venv/Scripts/activate):
#   uvicorn api.main:app --reload
# Sonra tarayicida ac:  http://127.0.0.1:8000/kok/klm
# Durdurmak icin terminalde: Ctrl+C

from functools import lru_cache
from pathlib import Path

import psycopg                        # PostgreSQL ile konusan paket
from dotenv import dotenv_values      # .env dosyasini okuyan paket
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles

from api.arama import ara, dizin_kur  # kendi yazdigimiz arama modulu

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
            SELECT lemmas.lemma_id, lemmas.lemma_ar, lemmas.pos, lemmas.frequency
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
    for lemma_no, lemma, tur, sayi in satirlar:
        lemmalar.append({"lemma_no": lemma_no, "lemma": lemma, "tur": TURLER.get(tur, tur), "gecme_sayisi": sayi})

    return {"lemma_sayisi": len(lemmalar), "lemmalar": lemmalar}


SAYFA_BOYU = 20  # bir seferde en fazla 20 ayet gonder (Allah lafzinin koku cok ayette geciyor)


# Bir kokun gectigi ayetler. Ornek: /kok/klm/ayetler  ya da  /kok/klm/ayetler?sayfa=2
# lemma_no verilirse sadece o kelimenin ayetleri gelir (sitede bir noktaya tiklayinca)
@app.get("/kok/{kok}/ayetler")
def ayetleri_getir(kok: str, sayfa: int = Query(1, ge=1, le=1000),
                   lemma_no: int | None = Query(None, ge=1, le=100000)):
    with veritabanina_baglan() as baglanti:
        # Kok kac AYRI ayette geciyor?
        toplam = baglanti.execute(
            """
            SELECT COUNT(DISTINCT (words.surah, words.ayah))
            FROM roots
            JOIN lemmas ON lemmas.root_id = roots.root_id
            JOIN words  ON words.lemma_id = lemmas.lemma_id
            WHERE roots.root_bw = %s
              AND (%s::int IS NULL OR lemmas.lemma_id = %s)
            """,
            (kok, lemma_no, lemma_no),
        ).fetchone()[0]

        if toplam == 0:
            raise HTTPException(status_code=404, detail="Bu kök bulunamadı")

        # db/03_queries.sql dosyasindaki 5. sorgunun benzeri.
        # Fark: kok ayni ayette iki kez gecerse ayet yine BIR kez gelir (GROUP BY),
        # gecen kelimeler array_agg ile bir listede toplanir.
        satirlar = baglanti.execute(
            """
            SELECT surahs.name_tr, ayahs.surah, ayahs.ayah,
                   array_agg(words.form_ar ORDER BY words.word_no) AS kelimeler,
                   array_agg(words.word_no ORDER BY words.word_no) AS sira_nolari,
                   ayahs.text_ar
            FROM roots
            JOIN lemmas ON lemmas.root_id = roots.root_id
            JOIN words  ON words.lemma_id = lemmas.lemma_id
            JOIN ayahs  ON ayahs.surah = words.surah AND ayahs.ayah = words.ayah
            JOIN surahs ON surahs.surah_id = words.surah
            WHERE roots.root_bw = %s
              AND (%s::int IS NULL OR lemmas.lemma_id = %s)
            GROUP BY surahs.name_tr, ayahs.surah, ayahs.ayah, ayahs.text_ar
            ORDER BY ayahs.surah, ayahs.ayah
            LIMIT %s OFFSET %s
            """,
            (kok, lemma_no, lemma_no, SAYFA_BOYU, (sayfa - 1) * SAYFA_BOYU),
        ).fetchall()

    ayetler = []
    for sure_adi, sure_no, ayet_no, kelimeler, sira_nolari, metin in satirlar:
        ayetler.append({
            "sure": sure_adi,
            "sure_no": sure_no,
            "ayet_no": ayet_no,
            "gecen_kelimeler": kelimeler,
            "kacinci_kelimeler": sira_nolari,   # sitede bu kelimeler renklendirilir
            "metin": metin,
        })

    return {"ayet_sayisi": toplam, "sayfa": sayfa, "ayetler": ayetler}


@lru_cache(maxsize=1)            # ilk aramada bir kez calisir, sonucu aklinda tutar
def arama_dizini():
    with veritabanina_baglan() as baglanti:
        return dizin_kur(baglanti.execute(
            """
            SELECT roots.root_bw, roots.root_ar, roots.frequency,
                   lemmas.lemma_bw, lemmas.lemma_ar, lemmas.frequency
            FROM roots
            JOIN lemmas ON lemmas.root_id = roots.root_id
            ORDER BY lemmas.frequency DESC, lemmas.lemma_id
            """
        ).fetchall())


# Arama kutusu. Ornek: /ara?q=kalem
@app.get("/ara")
def kok_ara(q: str = Query(min_length=1, max_length=50)):
    sonuclar = ara(arama_dizini(), q)
    return {"aranan": q, "sonuc_sayisi": len(sonuclar), "sonuclar": sonuclar}


# "site" klasorundeki sayfayi da bu program sunar: http://127.0.0.1:8000/site/
app.mount("/site", StaticFiles(directory=Path(__file__).resolve().parent.parent / "site", html=True), name="site")
