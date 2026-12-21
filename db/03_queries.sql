-- 03_queries.sql
-- Amac: Projenin temel sorgulari. Ileride API (FastAPI) bunlari kullanacak.
-- Calistirma: pgAdmin > kuran_kok > Query Tool. Istedigin sorguyu tek basina
-- secip F5'e basarsan sadece o calisir.

-- 1) KELIMEDEN KOKE: verilen adresteki kelimenin lemmasi ve koku
--    Ornek: 1:1:3 -> er-Rahman -> rahman -> rHm
SELECT words.location, words.form_ar, lemmas.lemma_ar, roots.root_ar
FROM words
JOIN lemmas ON words.lemma_id = lemmas.lemma_id
JOIN roots  ON lemmas.root_id = roots.root_id
WHERE words.location = '1:1:3';

-- 2) KOKTEN LEMMALARA: bir kokten tureyen butun sozluk kelimeleri
--    rHm -> 9 satir (toplam 339), ktb -> 7 satir (toplam 319)
SELECT lemmas.lemma_ar, lemmas.pos, lemmas.frequency
FROM roots
JOIN lemmas ON lemmas.root_id = roots.root_id
WHERE roots.root_bw = 'rHm'
ORDER BY lemmas.frequency DESC;

-- 3) KOKUN SURELERE DAGILIMI: bir kok hangi surede kac kez geciyor
--    rHm -> 62 sure, en cok Bakara (20) ve Meryem (20)
SELECT surahs.name_tr, COUNT(*) AS adet
FROM roots
JOIN lemmas ON lemmas.root_id = roots.root_id
JOIN words  ON words.lemma_id = lemmas.lemma_id
JOIN surahs ON surahs.surah_id = words.surah
WHERE roots.root_bw = 'rHm'
GROUP BY surahs.surah_id, surahs.name_tr
ORDER BY adet DESC, surahs.surah_id;

-- 4) AYET METNINI KURMAK: bir ayetin kelimelerini sirasiyla yan yana dizmek
--    96:4 -> ٱلَّذِى عَلَّمَ بِٱلْقَلَمِ
SELECT string_agg(form_ar, ' ' ORDER BY word_no) AS ayet
FROM words
WHERE surah = 96 AND ayah = 4;

-- 5) KOKUN GECTIGI AYETLER, METINLERIYLE: sitedeki ayet panelinin sorgusu
--    Ayet metni 05_ayahs.sql ile onceden kurulan ayahs tablosundan gelir.
--    qlm -> 4 satir (Al-i Imran 44, Lokman 27, Kalem 1, Alak 4)
--    Alh -> 2851 satir, ~13 ms (olcumler: docs/olcumler.md)
SELECT surahs.name_tr, kelime.ayah, kelime.form_ar, ayahs.text_ar
FROM roots
JOIN lemmas ON lemmas.root_id = roots.root_id
JOIN words AS kelime ON kelime.lemma_id = lemmas.lemma_id
JOIN ayahs  ON ayahs.surah = kelime.surah AND ayahs.ayah = kelime.ayah
JOIN surahs ON surahs.surah_id = kelime.surah
WHERE roots.root_bw = 'qlm'
ORDER BY kelime.word_id;

-- 5b) AYNI SORGUNUN ESKI HALI (ayahs tablosu olmadan, karsilastirma icin)
--    words tablosu iki kez kullaniliyor:
--      kelime   -> koku aranan kelime
--      ayetteki -> o kelimenin ayetindeki butun kelimeler
SELECT surahs.name_tr, kelime.ayah, kelime.form_ar,
       string_agg(ayetteki.form_ar, ' ' ORDER BY ayetteki.word_no) AS ayet
FROM roots
JOIN lemmas ON lemmas.root_id = roots.root_id
JOIN words AS kelime   ON kelime.lemma_id = lemmas.lemma_id
JOIN words AS ayetteki ON ayetteki.surah = kelime.surah AND ayetteki.ayah = kelime.ayah
JOIN surahs ON surahs.surah_id = kelime.surah
WHERE roots.root_bw = 'qlm'
GROUP BY surahs.name_tr, kelime.word_id, kelime.ayah, kelime.form_ar
ORDER BY kelime.word_id;
