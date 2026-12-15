-- 02_load.sql
-- Amac: data/processed icindeki dort CSV dosyasini tablolara yuklemek.
-- ONCE 01_schema.sql calistirilmis olmali.
-- Bu dosya pgAdmin'de DEGIL, terminalde calisir (\copy komutu psql'e ozeldir).
-- Calistirma (proje klasorunde, Git Bash):
--   "/c/Program Files/PostgreSQL/18/bin/psql.exe" -U postgres -d kuran_kok -f db/02_load.sql
-- (PowerShell'de satirin basina & ve bosluk konur, yol C:\... diye yazilir.)

\set ON_ERROR_STOP on
\encoding UTF8

-- BEGIN ... COMMIT: "ya hepsi ya hicbiri".
-- Ortada bir hata olursa hicbir sey yuklenmez, yarim veri kalmaz.
BEGIN;

-- Sira onemli: once numarasi gosterilen tablo, sonra onu gosteren tablo.
\copy surahs FROM 'data/processed/surahs.csv' WITH (FORMAT csv, HEADER true)
\copy roots FROM 'data/processed/roots.csv' WITH (FORMAT csv, HEADER true)
\copy lemmas FROM 'data/processed/lemmas.csv' WITH (FORMAT csv, HEADER true)
\copy words FROM 'data/processed/words.csv' WITH (FORMAT csv, HEADER true)

COMMIT;

-- Kontrol: her tabloda kac satir var?
SELECT 'surahs' AS tablo, COUNT(*) AS satir FROM surahs
UNION ALL SELECT 'roots',  COUNT(*) FROM roots
UNION ALL SELECT 'lemmas', COUNT(*) FROM lemmas
UNION ALL SELECT 'words',  COUNT(*) FROM words;
