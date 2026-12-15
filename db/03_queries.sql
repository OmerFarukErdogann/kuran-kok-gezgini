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
