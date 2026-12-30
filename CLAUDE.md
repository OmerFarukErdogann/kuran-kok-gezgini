# CLAUDE.md

Bu dosya, bu projede çalışan Claude oturumları için bağlam notudur.

## Proje

Yazılım mühendisliği son sınıf **bitirme projesi**: *Kuran Kelime Kökleri ve Türevleri Görsel Gezgini*.
Kökleri, türevlerini (lemma) ve geçtikleri ayetleri etkileşimli bir graf olarak gösteren web platformu.
Danışman: Rabia Tintin. GitHub: `OmerFarukErdogann/kuran-kok-gezgini`.

## Öğrenci hakkında — ÖNEMLİ

- Yazılım bilgisi **sıfırdan** başladı (Python, SQL, React, terminal, Git: hepsi yeni).
- Proje metinlerini yapay zekâyla yazdı; jüri karşısında projeyi **kendisi savunacak**.
- Bu yüzden çalışma şekli:
  - Tek seferde **tek küçük adım**. Sonucu görmeden sonrakine geçme.
  - Önce *ne* ve *neden*, sonra *nasıl*. Yeni kavramları 2–3 cümleyle, benzetmeyle anlat.
  - Kodu yazabilirsin ama her satırı Türkçe yorumla, sonra öğrenciye **kendisi çalıştırsın**, kısa bir kavrama sorusu sor.
  - Aynı anda birden fazla yeni kavram sorma (bir kez "neyi sorduğunu anlamadım" dedi).
  - Konuşma dili Türkçe. Kod içi yorumlar Türkçe (ASCII harflerle).
- **21 Ara 2026: Öğrenci "şu ana kadar ne yaptığımızı, lemma/kök/form ne demek hiç bilmiyorum" dedi.** Komutları çalıştırıp doğru sonucu yapıştırması anladığı anlamına gelmiyor. Tempo fazla hızlıydı. Yeni konuya geçmeden önce büyük resmi tek örnek üzerinden sade dille tekrar et; öğrencinin kendi cümleleriyle anlatmasını iste; teknik terimi ancak örnekten sonra ver. Rapor yazımından önce `docs/proje-ozeti.md` gibi sade bir özet birlikte oluşturulmalı.
- Her oturum sonunda: `git add .` → `git commit -m "..."` → `git push` (öğrenci kendisi çalıştırır).

## Kapsam kararları

- **Ana omurga = bölüm formu:** PostgreSQL + Python/FastAPI + Next.js/React + Cytoscape.js + Türkçe meal paneli (Diyanet, Tanzil üzerinden; lisansı kontrol edilecek).
- **TÜBİTAK başvurusu daha geniş** (Neo4j, PageRank/Betweenness, Louvain/Leiden, araştırma soruları AS1–AS3). Bunlar sonraya; analitik NetworkX ile yapılacak.
- ETL veritabanından bağımsız yazılacak: önce temiz CSV/Parquet, sonra PostgreSQL'e yükleme (gerekirse Neo4j'ye de).
- Yöntem notları: hub kökler (اله، قول، كون) ağı yutar → birlikte geçme kenarlarında PMI gibi normalizasyon; AS1'de rastgele ağ için configuration model; AS3 için merkeziyet–frekans Spearman korelasyonu.

## Veri

- `data/raw/quranic-corpus-morphology-0.4.txt` (Quranic Arabic Corpus v0.4, Buckwalter). Lisans gereği **git'e eklenmez** (`.gitignore`).
- Biçim: `LOCATION  FORM  TAG  FEATURES` (tab ile ayrılmış). `(sure:ayet:kelime:parça)`. Satır = kelime **parçası** (önek/gövde/sonek); `ROOT:` ve `LEM:` gövde (STEM) parçasında.
- Doğrulanmış sayılar: 128.219 parça, 77.429 kelime, 6.236 ayet, **1.642 kök**, 49.968 köklü kelime (~%35 köksüz).
- Sure isimleri corpus'ta yok → Tanzil'den eklenecek.

## Takvim

- Finaller 7 Ocak 2027'de başlıyor; ara rapor o civarda. Final teslim: Mayıs sonu 2027 (Haziran yedek).
- Ara rapor hedefi: veri okunmuş, sayılar doğrulanmış, temiz tablolar çıkarılmış, PostgreSQL'e yüklenmiş; mimari/ER şeması.

| Dönem | Tarih (tahmini) | İş |
| --- | --- | --- |
| 1. Veri | 14 Ara – 3 Oca | ETL, sureler tablosu, PostgreSQL kurulum + yükleme |
| Ara rapor | 4 – 7 Oca | Veri seti, sayılar, şema |
| Finaller | ~7 – 24 Oca | Ara (projeye dokunulmaz) |
| 2. Sorgular + API | ~25 Oca – 14 Şub (tatil, hafif) | SQL sorguları, FastAPI servisleri |
| 3. Arayüz temel | 15 Şub – 14 Mar | React öğrenme, kök arama, Cytoscape.js ilk graf |
| 4. Arayüz zengin | 15 Mar – 4 Nis | Genişleyen graf, RTL, meal paneli |
| 5. Analitik | 5 – 25 Nis | Co-occurrence, PMI, PageRank, Louvain (AS1, AS3) — gecikmede ilk kısılacak yer (bölüm formunda yok) |
| 6. Test + yayın | 26 Nis – 9 May | Performans, uzman değerlendirmesi (AS2), deploy |
| 7. Tez + sunum | 10 – 31 May | Rapor, sunum, prova |

- AS2 için 2–3 ilahiyat/Arapça değerlendirici Mart'ta aranmaya başlanmalı.

## Durum

- ✅ `etl/01_explore.py` — temel sayımlar
- ✅ `etl/buckwalter.py` — Buckwalter → Arapça (harekeler dahil) modülü
- ✅ `etl/02_top_roots.py` — en sık geçen kökler
- ✅ Git + GitHub kurulumu, ilk commit
- ✅ ETL tabloları (`data/processed/`, git'e eklenmez, betiklerle yeniden üretilir):
  - `03_build_roots.py` → roots.csv (1.642 kök: 1.602 üçlü, 40 dörtlü)
  - `04_build_lemmas.py` → lemmas.csv (4.832 lemma, 4.657'si köklü; her lemmanın en fazla 1 kökü var)
  - `05_build_words.py` → words.csv (77.429 kelime; 3.307'si lemmasız: mukattaa harfleri, bağımsız zamirler)
  - Kural: kelimede birden fazla lemma varsa köklü olan seçilir. Tek istisna 20:94:2 (yebne'umme, ibn+umm); bu yüzden kelime→lemma→kök zinciriyle 49.967 köklü kelime çıkar (ham sayım 49.968). Raporda dipnot.
- Öğrenci öğrendi: değişken, sözlük (dict), CSV, kök/lemma/kelime hiyerarşisi, yabancı anahtar ve JOIN mantığı (elle).
- ✅ `06_build_surahs.py` → surahs.csv (114 sure, 86 Mekki / 28 Medeni; kaynak Tanzil quran-data.xml, CC-BY; Türkçe adlar betikte elle). Ayet sayıları 114 surenin hepsinde corpus ile aynı.
- ✅ PostgreSQL 18.7 kuruldu (yerel, port 5432, kullanıcı `postgres`; şifre öğrencide, sohbete yazılmaz). Veritabanı: `kuran_kok` (UTF8).
- ✅ `db/01_schema.sql` (4 tablo, birincil/yabancı anahtarlar; pgAdmin'de çalıştırıldı) ve `db/02_load.sql` (psql `\copy`, tek transaction). Yüklenen: 114 / 1.642 / 4.832 / 77.429.
- ✅ Öğrenci ilk JOIN sorgusunu çalıştırdı (kelime → lemma → kök, 1:1:3 → رحم).
- ✅ `db/03_queries.sql`: kelime→kök, kök→lemmalar, kökün surelere dağılımı (GROUP BY). Öğrenci üçünü de pgAdmin'de çalıştırdı.
- ✅ `db/04_indexes.sql` (lemmas.root_id, words.lemma_id, words(surah,ayah)) ve `db/05_ayahs.sql` (ayet metinleri önceden kurulu, 6.236 satır; denormalizasyon). Öğrenci pgAdmin'de çalıştırdı. Ölçümler `docs/olcumler.md`: Alh sorgusu ~286 → ~192 → ~12,8 ms (~22×).
- Öğrenci öğrendi: string_agg, aynı tabloyu takma adla iki kez kullanma, EXPLAIN ANALYZE, indeks, denormalizasyon.
- ✅ `docs/proje-ozeti.md` öğrenciyle soru-cevapla yazıldı (23 Ara). Öğrencinin zorlandığı yerler: dosya satır yapısı, neden PostgreSQL ("bilmem"), indeks adını hatırlayamadı. Kök/lemma/form ve tablo zincirini (kelime→lemma→kök) doğru anlattı.
- ✅ 23 Ara: Öğrenci 1 dakikalık anlatımı kendi cümleleriyle kurdu (özetin başında "Kısaca"). Özete terimler sözlüğü eklendi.
- ✅ Ara rapor formu dolduruldu: Masaüstü/"Ara Rapor - Omer Faruk Erdogan.docx" ve .pdf (aşama 3/10, TÜBİTAK 2209-A). Hocanın orijinali "Bitirme Projesi Ara Rapor Formu.docx" değiştirilmedi. Öğrenci no 2311505274.
- ✅ 24 Ara: Öğrenci ara rapor işini hallettiğini söyledi (form + TÜBİTAK eki, e-posta). Hocaya gösterim gerekirse: pgAdmin demosu + GitHub + özet.
- ✅ 30 Ara: `api/main.py` (FastAPI) veritabanına bağlandı. `/kok/{kok}` → kök, harf sayısı, geçme sayısı. Öğrenci tarayıcıda çalıştırdı (klm → 75). Şifre `.env` dosyasında (`DB_PASSWORD`, git'e gitmez; **içeriğini okuma/yazdırma**).
- Python ortamı OneDrive dışında: `source ~/kuran-venv/Scripts/activate`, sonra `uvicorn api.main:app --reload`.
- Öğrenci ق (q) ile ك (k) köklerini karıştırdı (qlm=kalem 4, klm=söz 75). Kökleri Türkçe "k-l-m" diye yazma; Arapçası ve Buckwalter hali ile yaz. Öğrenci sonuçları Google'dan kontrol ediyor, teşvik et.
- Veride köklerin Türkçe anlamı yok; kaynak ileride bulunacak.
- ✅ 30 Ara: API'nin üç temel adresi hazır: `/kok/{kok}`, `/kok/{kok}/lemmalar`, `/kok/{kok}/ayetler?sayfa=N` (20'şer ayet; ayet tekrarsız, geçen kelimeler liste). Doğrulama: klm → 75 kelime, 71 ayet, 7 lemma (öğrencinin Google'dan bulduğu sayılarla aynı). Öğrenci grafta ortada kök, etrafında lemmalar olacağını kendisi söyledi.
- İyileştirme notu: her istekte yeni veritabanı bağlantısı açılıyor (~115 ms); bağlantı havuzu (psycopg_pool) ile düşürülebilir.
- ✅ 30 Ara: `/ara?q=...` (`api/arama.py`): Türkçe ya da Arapça yazıdan kök bulur. Yöntem: sesli harfler atılıp sessiz "iskelet" karşılaştırılır (kalem → klm), sıralama okunuş benzerliğiyle. 33 örnekte beklenen kök ilk sırada; "kalem"de klm ve qlm eşit (ikisi de çıkar). Anlamdan arama YOK ("namaz" sonuç vermez, "salat" verir).
- ✅ 30 Ara: İlk site PROTOTİPİ `site/index.html` (düz HTML/JS + yerel `cytoscape.min.js`), FastAPI `/site/` adresinde sunuyor. Arama → kök listesi → graf (ortada kök, çevrede lemmalar; renk = tür, boy = sıklık). `?q=kalem` ile doğrudan açılır. Asıl arayüz Next.js/React ile yapılacak; bu mantık oraya taşınır.
- Arama fikri (30 Ara, öğrencinin "yasin" denemesinden): mukattaa harfleri (يسٓ) köksüz olduğu için bulunmuyor, onun yerine sesi benzeyen ilgisiz ثني kökü çıkıyor. İleride sure adıyla arama eklenebilir, zayıf eşleşmeler "benzer sonuç" diye ayrılabilir.
- ✅ 30 Ara: Noktaya tıklayınca sağda ayetler paneli açılıyor (aranan kelime renkli, 20'şer ayet, "Daha fazla" düğmesi). API: `/kok/{kok}/ayetler?lemma_no=N`. rHm ve klm için panel sayıları lemma sıklıklarıyla birebir doğrulandı (339 ve 75).
- ⏭️ Sıradaki: React/Next.js'e geçiş (finallerden sonra), Türkçe meal (lisans), sure adıyla arama, bağlantı havuzu. Finaller ~7–24 Ocak; arada ara verilecek.

## Ortam

Windows, Python 3.15, Git, Node.js kurulu. PostgreSQL 18 ve pgAdmin 4 kurulu, Docker yok. **Öğrencinin VS Code terminali Git Bash** (PowerShell komutu verme). Betikler proje kökünden: `python etl/<dosya>.py`. VS Code terminali başka projenin (hmac-license-demo) bozuk .venv'ini açarsa önce `deactivate`.
