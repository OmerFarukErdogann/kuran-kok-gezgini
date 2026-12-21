-- 04_indexes.sql
-- Amac: Sik aranan sutunlara indeks (dizin) eklemek, sorgulari hizlandirmak.
-- ONCE 01_schema.sql ve 02_load.sql calistirilmis olmali.
-- Calistirma: pgAdmin > kuran_kok > Query Tool > yapistir > F5
--
-- Indeks, kitabin sonundaki dizin gibidir: "kalem -> s. 44, 127".
-- Veritabani butun satirlari tek tek okumak yerine dogrudan ilgili satirlara gider.
--
-- PRIMARY KEY ve UNIQUE sutunlarin indeksi zaten otomatik var
-- (ornek: roots.root_bw). Burada sadece YABANCI ANAHTARLARA ve
-- ayet aramasina indeks ekliyoruz; PostgreSQL bunlari kendiliginden eklemez.

-- "Bu kokun lemmalari hangileri?"  (lemmas.root_id ile arama)
CREATE INDEX lemmas_root_id_idx ON lemmas (root_id);

-- "Bu lemmanin gectigi kelimeler hangileri?"  (words.lemma_id ile arama)
CREATE INDEX words_lemma_id_idx ON words (lemma_id);

-- "Bu ayetteki butun kelimeler hangileri?"  (sure + ayet birlikte aranir)
CREATE INDEX words_surah_ayah_idx ON words (surah, ayah);

-- Veritabanina tablolarin guncel istatistiklerini topla:
-- hangi yolun daha hizli oldugunu bunlara bakarak secer.
ANALYZE;
