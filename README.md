# Kuran Kelime Kökleri Gezgini

Kur'an-ı Kerim'deki kelimelerin köklerini, türevlerini ve geçtikleri ayetleri
etkileşimli bir ağ (graf) olarak gösteren web platformu. Bitirme projesi.

## Veri

Proje, [Quranic Arabic Corpus](https://corpus.quran.com) v0.4 morfoloji verisini kullanır.

1. https://corpus.quran.com/download/ adresinden `quranic-corpus-morphology-0.4.txt` dosyasını indirin.
2. Dosyayı `data/raw/` klasörüne koyun.

Veri seti, kaynağın kullanım şartlarına uygun olarak depoya dahil edilmemiştir.

## Çalıştırma

Python 3.11 veya üstü gerekir.

```
python etl/01_explore.py      # temel sayımlar
python etl/02_top_roots.py    # en sık geçen kökler
python etl/buckwalter.py      # Buckwalter -> Arapça çeviri testi
```

## İlk bulgular (v0.4)

| | Sayı |
|---|---|
| Morfolojik parça | 128.219 |
| Kelime | 77.429 |
| Ayet | 6.236 |
| Farklı kök | 1.642 |
| Kökü olan kelime | 49.968 |
