# Kuran Kelime Kökleri Gezgini

Kur'an-ı Kerim'deki kelimelerin köklerini, türevlerini ve geçtikleri ayetleri
etkileşimli bir ağ (graf) olarak gösteren web platformu. Bitirme projesi.

## Veri

Proje, [Quranic Arabic Corpus](https://corpus.quran.com) v0.4 morfoloji verisini kullanır.

1. https://corpus.quran.com/download/ adresinden `quranic-corpus-morphology-0.4.txt` dosyasını indirin.
2. Dosyayı `data/raw/` klasörüne koyun.
3. Sure bilgileri [Tanzil Project](https://tanzil.net)'ten alınır (CC-BY). https://tanzil.net/res/text/metadata/quran-data.xml dosyasını `data/raw/tanzil/` klasörüne koyun.

Veri seti, kaynağın kullanım şartlarına uygun olarak depoya dahil edilmemiştir.

## Çalıştırma

Python 3.11 veya üstü gerekir.

```
python etl/01_explore.py      # temel sayımlar
python etl/02_top_roots.py    # en sık geçen kökler
python etl/buckwalter.py      # Buckwalter -> Arapça çeviri testi

# Tablolar (bu sırayla) -> data/processed/
python etl/03_build_roots.py
python etl/04_build_lemmas.py
python etl/05_build_words.py
python etl/06_build_surahs.py
```

## Veritabanı

PostgreSQL 18 ile denendi. `kuran_kok` adında UTF8 bir veritabanı oluşturun, sonra (Git Bash):

```bash
psql -U postgres -d kuran_kok -f db/01_schema.sql   # boş tablolar
psql -U postgres -d kuran_kok -f db/02_load.sql     # CSV'leri yükle
psql -U postgres -d kuran_kok -f db/04_indexes.sql  # indeksler
psql -U postgres -d kuran_kok -f db/05_ayahs.sql    # ayet metinleri tablosu
```

## API

`.env.example` dosyasını `.env` adıyla kopyalayıp PostgreSQL şifrenizi yazın, sonra (Git Bash):

```bash
python -m venv ~/kuran-venv
source ~/kuran-venv/Scripts/activate
pip install -r requirements.txt
uvicorn api.main:app --reload
```

Örnek: http://127.0.0.1:8000/kok/klm

## İlk bulgular (v0.4)

| | Sayı |
|---|---|
| Morfolojik parça | 128.219 |
| Kelime | 77.429 |
| Ayet | 6.236 |
| Farklı kök | 1.642 |
| Kökü olan kelime | 49.968 |
