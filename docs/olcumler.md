# Sorgu süresi ölçümleri

Ara rapor ve tez için performans ölçümleri.

## Ortam

- PostgreSQL 18.7, yerel bilgisayar (Windows 11)
- Ölçüm aracı: pgAdmin 4 içinde `EXPLAIN ANALYZE`, `Execution Time` satırı
- Her durum 4 kez çalıştırıldı, ortalama alındı

## Ölçülen sorgu

"Bir kökün geçtiği bütün ayetleri, sure adı ve tam metinleriyle getir."
Sitede bir köke tıklandığında açılacak ayet panelinin sorgusu.

En ağır durum olarak Kur'an'da en sık geçen kök seçildi:
**اله (Alh)** — 2.851 kelime. Ayetleri kelimelerden kurmak için 63.045 kelimenin
sıralanıp birleştirilmesi gerekiyor.

## Sonuçlar (kök: اله)

| Durum | Ölçümler (ms) | Ortalama | Başlangıca göre |
| --- | --- | --- | --- |
| 1. İndeks yok, ayet metni her sorguda kelimelerden kuruluyor | 259, 310, 328, 245 | **~286 ms** | 1× |
| 2. Yabancı anahtarlara ve (sure, ayet) çiftine indeks eklendi (`db/04_indexes.sql`) | 182, 205, 202, 179 | **~192 ms** | ~1,5× |
| 3. Ayet metinleri önceden `ayahs` tablosuna kuruldu (`db/05_ayahs.sql`) | 12,2, 13,8, 13,8, 11,4 | **~12,8 ms** | **~22×** |

## Yorum

- İndeksler kelimeleri **bulma** adımını hızlandırdı, ama asıl yük ayet metinlerini
  her seferinde yeniden **kurmaktı**. Bu yüzden indeksin tek başına etkisi sınırlı kaldı (~1,5×).
- Ayet metinlerinin bir kez kurulup saklanması (denormalizasyon) süreyi ~22 kat azalttı.
  Kur'an metni değişmediği için tekrarlanan verinin tutarsızlaşma riski yoktur.
- Daha az geçen köklerde süreler indeksli durumda zaten düşüktür
  (geliştirici ölçümü, geçici veritabanı): قلم ~0,5 ms, رحم ~11 ms, كتب ~18 ms.
