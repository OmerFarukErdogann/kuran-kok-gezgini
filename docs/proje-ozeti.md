# Proje Özeti

Bu belge, projenin ne olduğunu ve şu ana kadar ne yapıldığını sade bir dille anlatır.
Ara raporun iskeletidir.

## Kısaca (1 dakikalık anlatım)

> Kur'an'daki kökleri, lemmaları ve ayetleri gösteren bir site yapıyoruz. Kullanıcı bir
> köke tıklayınca o kökten türeyen kelimeler ağ şeklinde açılıyor. Veriyi Leeds
> Üniversitesi'nin hazırladığı kaynaktan aldık. Bu veriyi düzenleyip veritabanına koyduk.
> Veritabanında 77.429 kelime ve 1.642 kök var.

## 1. Proje ne yapıyor?

Kur'an-ı Kerim'deki kelimelerin köklerini, lemmalarını ve geçtikleri ayetleri gösteren
bir web sitesi geliştiriyoruz. Kullanıcı bir kök seçtiğinde, o kökten türeyen kelimeler
bir ağ şeklinde açılıyor; bir kelimeye tıklayınca da geçtiği ayetler listeleniyor.
Veriyi Leeds Üniversitesi'nin hazırladığı Quranic Arabic Corpus'tan alıp kendi
veritabanımızda düzenledik.

### Temel kavramlar

| Kavram | Anlamı | Türkçe örnek | Kur'an'dan örnek |
| --- | --- | --- | --- |
| Kök | Kelime ailesinin özü | kulak | ق-ل-م (k-l-m) |
| Lemma | Aileden bir kelimenin sözlükteki hali | kulaklık, kulakçık | قَلَم (kalem) |
| Form | Kelimenin metinde geçtiği, ek almış hali | kulaklığımı | بِٱلْقَلَمِ (bil-kalemi, "kalem ile") |

## 2. Veri nereden geldi?

Kur'an'daki her kelimenin kökünü ve lemmasını Leeds Üniversitesi'ndeki araştırmacılar
hazırlamış: **Quranic Arabic Corpus**, sürüm 0.4. Bu veriyi corpus.quran.com sitesinden
indirdik. Yani kökleri ve lemmaları biz bulmadık; hazır ve akademik olarak kabul görmüş
bir kaynağı kullandık.

Dosyada **128.219 satır** var. Her satır bir kelimenin bir **parçası**. Örneğin Besmele'nin
ilk kelimesi "bismi" iki parçadan oluşuyor: **bi** ("ile") + **ismi** ("isim").

```text
(1:1:1:1)   bi     P   PREFIX|bi+
(1:1:1:2)   somi   N   STEM|POS:N|LEM:{som|ROOT:smw|M|GEN
```

Her satırda 4 bilgi var:

| Bilgi | Örnek | Anlamı |
| --- | --- | --- |
| Adres | `(1:1:1:2)` | 1. sure, 1. ayet, 1. kelime, 2. parça |
| Yazılış | `somi` | Kelimenin Latin harfleriyle yazılışı (Arapçası: اسْمِ) |
| Tür | `N` | İsim (V fiil, P edat ...) |
| Ayrıntılar | `LEM:{som`, `ROOT:smw` | Lemması "ism", kökü s-m-v |

Sure adları dosyada yok; onları ayrıca **Tanzil** projesinden aldık.

## 3. Veriyi nasıl düzenledik?

İndirdiğimiz dosyayı Python betikleriyle (`etl/` klasörü) dört düzenli tabloya ayırdık.
Tablolar `data/processed/` klasöründe CSV dosyası olarak duruyor.

| Tablo | Dosya | Satır sayısı | Her satırda |
| --- | --- | --- | --- |
| Kökler | `roots.csv` | 1.642 | Bir kök (1.602'si üç harfli, 40'ı dört harfli) |
| Lemmalar | `lemmas.csv` | 4.832 | Bir sözlük kelimesi ve bağlı olduğu kök |
| Kelimeler (formlar) | `words.csv` | 77.429 | Kur'an'da bir yerde geçen bir kelime ve lemması |
| Sureler | `surahs.csv` | 114 | Bir sure: adı, ayet sayısı, Mekki/Medeni |

Dosyadaki parçaları (örneğin bi + ismi) birleştirerek her kelimeyi tek satır yaptık.
Arapça yazıyı da Latin harflerinden (Buckwalter yazımı) Arapça harflere çevirdik.

### Tablolar birbirine nasıl bağlı?

Bir kelimenin kökünü bulmak için **kelimeler → lemmalar → kökler** yönünde gidilir.
Her satırda bir sonraki tablodaki satırın numarası yazar. Bu numaraya
**yabancı anahtar** denir.

```text
kelimeler                lemmalar                 kökler
رَبِّ (Rabbi)            رَبّ (Rab)               ربب (r-b-b)
lemma numarası: 11  ──►  11 numara
                         kök numarası: 4  ──►     4 numara
```

Kökü olmayan kelimeler de var: edatlar ("-den", "ile"), zamirler ve sure başlarındaki
harfler (Elif Lâm Mîm). Bunlar kelimelerin yaklaşık **%35**'i; kök ağında yer almazlar.

## 4. Veritabanı ve sorgular

Tabloları **PostgreSQL** veritabanına yükledik (`kuran_kok` adında). Veritabanını
**pgAdmin** programıyla görüp kullanıyoruz.

### Neden CSV'de bırakmadık?

CSV bir defter gibidir; PostgreSQL ise soru sorulabilen akıllı bir arşivdir.

1. **Soru sorulabilir.** "Kalem kökü hangi ayetlerde geçiyor?" gibi sorular sorulur.
   Bu sorulara **sorgu**, sorguların yazıldığı dile **SQL** denir.
2. **Hızlıdır.** Elle üç dosyada aranan bilgi, milisaniyeler içinde gelir.
   Sitede çok sayıda kullanıcı aynı anda arama yapacağı için bu gereklidir.
3. **Hatalı veriyi kabul etmez.** Örneğin olmayan bir kökün numarası lemmalar tablosuna
   yazılamaz (yabancı anahtar kuralı).

### Sorduğumuz sorular

Sorgular `db/03_queries.sql` dosyasında. Sitenin arka planında bunlar çalışacak.

| Soru | Örnek cevap |
| --- | --- |
| Bu kelimenin kökü ne? | er-Rahmân (1:1:3) → rahmân → ر-ح-م |
| Bu kökten hangi kelimeler türemiş? | ر-ح-م → rahîm, rahmet, rahmân ... (9 lemma) |
| Bu kök hangi surelerde kaç kez geçiyor? | ر-ح-م → 62 sure; en çok Bakara (20) ve Meryem (20) |
| Bu kök hangi ayetlerde geçiyor? | ق-ل-م → Âl-i İmrân 44, Lokmân 27, Kalem 1, Alak 4 |

Son soru için ayetlerin tam metnine ihtiyaç vardı. Metni kelimeleri sırayla yan yana
dizerek kurduk ve hız için ayrı bir tabloda (**ayetler**, 6.236 satır) sakladık.

## 5. Hız ölçümleri

Sitenin hızlı çalışması için en önemli sorguyu ("bu kök hangi ayetlerde geçiyor?")
ölçtük. En zor durum olarak Kur'an'da en sık geçen kökü seçtik: **ا-ل-ه** (Allah lafzı
dahil, 2.851 kelime). Ölçümler pgAdmin'de `EXPLAIN ANALYZE` komutuyla, her durum için
dört kez yapıldı. Ayrıntılar: `docs/olcumler.md`.

| Durum | Ortalama süre |
| --- | --- |
| 1. Başlangıç | ~286 ms |
| 2. İndeks eklendi | ~192 ms |
| 3. Ayet metinleri önceden hazırlandı | **~13 ms** (yaklaşık 22 kat hızlı) |

**1. iyileştirme — İndeks (dizin):** Kitabın sonundaki dizin gibidir. "Kalem → s. 44, 127"
yazar; bütün kitabı okumak yerine doğrudan o sayfaya gidilir. İndeksten önce veritabanı
77.429 kelimenin hepsine tek tek bakıyordu.

**2. iyileştirme — Ayetleri önceden hazırlamak:** İndeks süreyi biraz düşürdü ama asıl yük
başka yerdeydi: sorgu her seferinde ayetleri kelimelerden yeniden kuruyordu (her seferinde
yapbozu baştan yapmak gibi). 6.236 ayeti bir kez kurup ayrı bir tabloda sakladık
(yapbozu bir kez yapıp çerçeveletmek gibi). Aynı bilgiyi hız için iki yerde tutmaya
**denormalizasyon** denir; Kur'an metni değişmediği için bunun bir sakıncası yoktur.

## 6. Sırada ne var?

Şu ana kadar yapılanlar sitenin **arka planı**: veri hazır, düzenli ve hızlı sorgulanabiliyor.
Sırada bu veriyi kullanıcıya gösterecek kısımlar var.

| Dönem | Tarih (tahmini) | İş |
| --- | --- | --- |
| Ara rapor | ~7 Ocak | Bu özet ve ölçümlerle ara raporun yazılması |
| Finaller | ~7 – 24 Ocak | Ara |
| API | ~25 Ocak – 14 Şubat | Sitenin veritabanına soru sorabilmesi için bir "aracı" (Python / FastAPI) |
| Arayüz | 15 Şubat – 4 Nisan | Web sitesinin kendisi: kök arama, dallanan ağ (Cytoscape.js), ayetler ve Türkçe meal paneli |
| Analiz | 5 – 25 Nisan | Hangi kökler birlikte geçiyor, hangi kökler "köprü" görevi görüyor (TÜBİTAK kısmı) |
| Test ve yayın | 26 Nisan – 9 Mayıs | Hız testleri, alan uzmanlarının değerlendirmesi, sitenin internete açılması |
| Tez ve sunum | 10 – 31 Mayıs | Bitirme raporu ve jüri sunumu |

## Terimler sözlüğü

| Terim | Basitçe | Projede |
| --- | --- | --- |
| Kök | Kelime ailesinin özü | ق-ل-م (k-l-m) |
| Lemma | Kelimenin sözlükteki hali | قَلَم (kalem) |
| Form | Kelimenin metinde geçtiği hali | بِٱلْقَلَمِ (kalem ile) |
| CSV | Virgülle ayrılmış, en basit tablo dosyası | `data/processed/*.csv` |
| ETL | Veriyi al, düzenle, yerine koy (pazardan sebze alıp yıkayıp dolaba koymak gibi) | Corpus → Python → PostgreSQL |
| İlişkisel veritabanı | Tabloları numaralarla birbirine bağlayan veritabanı | PostgreSQL: kelime → lemma → kök |
| Yabancı anahtar | Başka tablodaki bir satırın numarası | Kelimedeki "lemma numarası: 11" |
| SQL / sorgu | Veritabanına soru sorma dili / sorulan soru | `db/03_queries.sql` |
| İndeks | Kitabın sonundaki dizin | Sorguları hızlandırdı |
| Denormalizasyon | Hız için aynı bilgiyi iki yerde tutmak | Ayetler tablosu |
| Graf | Noktaların (düğümlerin) çizgilerle bağlandığı yapı | Kök ve etrafında dallanan kelimeler |
| API | Restorandaki garson: site sipariş verir, API veritabanından getirir | (yapılacak) |
| FastAPI | API'yi yazmak için Python aracı | (yapılacak) |
| React | Web sitesinin görünen yüzünü yapma aracı | (yapılacak) |
| Cytoscape.js | Ekrana ağ (noktalar ve çizgiler) çizen araç | (yapılacak) |
| PageRank | Ağdaki en önemli noktaları bulma yöntemi (Google'ın fikri) | En merkezi kökler (yapılacak) |
| Louvain | Ağda birbirine sıkı bağlı grupları bulma yöntemi | Birlikte geçen kök grupları (yapılacak) |
