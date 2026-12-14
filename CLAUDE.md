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

- Finaller 7 Ocak 2027'de başlıyor; ara rapor o civarda.
- Ara rapor hedefi: veri okunmuş, sayılar doğrulanmış, temiz tablolar çıkarılmış, PostgreSQL'e yüklenmiş; mimari/ER şeması.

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
- ⏭️ Sıradaki: sureler tablosu (Tanzil metadata: sure adları, ayet sayıları, Mekki/Medeni). Sonra PostgreSQL kurulumu (Docker yok; doğrudan kurulum) ve CSV'lerin yüklenmesi.

## Ortam

Windows, Python 3.13, Git, Node.js kurulu. PostgreSQL ve Docker yok. Betikler proje kökünden: `python etl/<dosya>.py`.
