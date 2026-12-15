-- 01_schema.sql
-- Amac: kuran_kok veritabaninda dort BOS tabloyu olusturmak.
-- Calistirma: pgAdmin > kuran_kok > Query Tool > yapistir > F5
--
-- SQL'de "--" ile baslayan satirlar aciklamadir (Python'daki # gibi).
--
-- Sik gecen kelimeler:
--   INTEGER      -> tam sayi
--   TEXT         -> yazi
--   NOT NULL     -> bos birakilamaz
--   PRIMARY KEY  -> birincil anahtar: satirin kimlik numarasi, tekrar edemez
--   REFERENCES   -> yabanci anahtar: baska tablodaki bir satiri gosterir

-- 1) SURELER: her satir bir sure
CREATE TABLE surahs (
    surah_id         INTEGER PRIMARY KEY,
    name_ar          TEXT    NOT NULL,
    name_tr          TEXT    NOT NULL,
    ayah_count       INTEGER NOT NULL,
    revelation_type  TEXT    NOT NULL,   -- Mekki / Medeni
    revelation_order INTEGER NOT NULL    -- inis sirasi
);

-- 2) KOKLER: her satir bir kok
CREATE TABLE roots (
    root_id      INTEGER PRIMARY KEY,
    root_bw      TEXT    NOT NULL UNIQUE,  -- UNIQUE: ayni kok iki kez yazilamaz
    root_ar      TEXT    NOT NULL,
    letter_count INTEGER NOT NULL,
    frequency    INTEGER NOT NULL
);

-- 3) LEMMALAR: her satir bir sozluk kelimesi
CREATE TABLE lemmas (
    lemma_id  INTEGER PRIMARY KEY,
    lemma_bw  TEXT    NOT NULL UNIQUE,
    lemma_ar  TEXT    NOT NULL,
    root_id   INTEGER REFERENCES roots (root_id),  -- koku yoksa bos kalir
    pos       TEXT    NOT NULL,                    -- sozcuk turu
    frequency INTEGER NOT NULL
);

-- 4) KELIMELER: her satir Kuran'daki bir kelime
CREATE TABLE words (
    word_id  INTEGER PRIMARY KEY,
    surah    INTEGER NOT NULL REFERENCES surahs (surah_id),
    ayah     INTEGER NOT NULL,
    word_no  INTEGER NOT NULL,
    location TEXT    NOT NULL UNIQUE,                -- ornek: 1:1:3
    form_bw  TEXT    NOT NULL,
    form_ar  TEXT    NOT NULL,
    lemma_id INTEGER REFERENCES lemmas (lemma_id),   -- lemmasi yoksa bos kalir
    pos      TEXT    NOT NULL
);
