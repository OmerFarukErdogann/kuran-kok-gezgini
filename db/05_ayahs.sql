-- 05_ayahs.sql
-- Amac: Her ayetin tam metnini BIR KEZ kurup "ayahs" tablosunda saklamak.
-- ONCE 01, 02 ve 04 calistirilmis olmali.
-- Calistirma: pgAdmin > kuran_kok > Query Tool > yapistir > F5
--
-- Neden? Kokun gectigi ayetleri getiren sorgu (03_queries.sql, 5. sorgu)
-- her seferinde ayetleri kelimelerden yeniden kuruyordu. Allah lafzi (Alh)
-- icin bu 63.045 kelimeyi siralayip birlestirmek demekti (~190 ms).
-- Metni onceden kurup saklayinca ayni sorgu ~13 ms'ye iniyor.
--
-- Bilerek yapilan bu tekrara DENORMALIZASYON denir: metin hem words'te
-- hem burada var. Kuran metni degismedigi icin tutarsizlik riski yok.

CREATE TABLE ayahs (
    surah   INTEGER NOT NULL REFERENCES surahs (surah_id),
    ayah    INTEGER NOT NULL,
    text_ar TEXT    NOT NULL,
    PRIMARY KEY (surah, ayah)   -- bir ayetin kimligi: sure + ayet numarasi birlikte
);

-- words tablosundan doldur: her ayetin kelimelerini sirasiyla birlestir.
INSERT INTO ayahs (surah, ayah, text_ar)
SELECT surah, ayah, string_agg(form_ar, ' ' ORDER BY word_no)
FROM words
GROUP BY surah, ayah;

ANALYZE ayahs;

-- Kontrol: 6236 olmali.
SELECT COUNT(*) AS ayet_sayisi FROM ayahs;
