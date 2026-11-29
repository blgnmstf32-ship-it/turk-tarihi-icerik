# 15N.2 · Sinematik kurgu ve izleyiciyi tutma

29 Kasım 2026. Reşit Taşı ve Güneş Koruyucu Etiketi iki ayrı 60–75 saniyelik Reels olarak hazırlandı. İki tam kopya inceleme içindir ve insan onayı bekler. İlk çalışma revizyonu `db60821`, editoryal altyapı revizyonu `360ea66`. [Makine okunur kanıt](CINEMATIC_15N2_EVIDENCE.json)

## Açılış ve karşılık

| Konu | Seçilen açılış | Görsel ve anlatı karşılığı |
| --- | --- | --- |
| Reşit Taşı | Bu taşta kaç dil var? | İlk kareden nesnenin yazıtı görünüyor. Mısır dili ve Yunanca ayrımı 29,23 sn civarında açılıyor. Kapanış gerçek taş üzerinde üç yazı bandını yeniden bulmaya çağırıyor. |
| Güneş Koruyucu Etiketi | SPF’yi gördün. Yanındaki ibare? | Gerçek ürün ve uygulama ile açılıyor. Geniş spektrum 16,27 sn civarında temsili ambalajda görünür oluyor. Kapanış SPF, kapsam ve kullanım talimatı için üç adımlı bir kontrol veriyor. |

Genel Yayın Yönetmeni seçimi konu başına üç adayla yerel olarak yürütüldü. Soru, karşıtlık veya gizem, ilk görsel, okunma süresi ve karşılığın geldiği anlatım satırı kaydedildi. Hızlı okunurluk ve sonraki bir kanıt satırı seçim koşullarıdır. Aday sıralama indeksi estetik veya izleyici puanı olarak kullanılmaz. Kayda müdahale gerekmediğinden açılışlar görsel katmanda verildi. [Altı açılış adayı](data/daily_15n2_hooks.json)

## Görüntü ve teknik inceleme

- Tarihte 15N.1'in başarılı Ptolemaios dönemi canlandırması, Edfu mimarisi ve yazıt yakın planları korundu. Reşit'teki kalenin güncel lisanslı fotoğrafı Depth Anything V2 Small ile yerel CPU'da işlendi. Three.js yazılım WebGL ile 41 özgün kare çıkardı. Kanopos Kararnamesi benzer çok yazılı esere örnek olarak kullanıldı. Champollion portresi çözüm sürecinin yıllara yayıldığını destekledi. Son plan ikinci bir lisanslı müze fotoğrafıyla farklılaştırıldı. [British Museum kaynak rehberi](https://www.britishmuseum.org/sites/default/files/2022-10/Hieroglyphs_unlocking_ancient_Egypt_large_print_guide_The_British_Museum.pdf) · [Kahire Mısır Müzesi](https://egyptianmuseumcairo.eg/artefact-category/ptolemaic/) · [Görsel atıfları](data/daily_15n2_assets.json)
- Güzellikte 15N.1 ürün dokusu, cilt ve yüz uygulaması korunarak su, yenileme ve gölge için lisanslı gerçek çekimler eklendi. 40 ve 80 dakika iki ayrı örnek ambalajda gösterildi. Saklama uyarısı üçüncü, açıkça temsili bir ambalaj üzerinde verildi. Blender Cycles CPU üç fiziksel ambalaj klibinin kaynak karelerini üretti. 80 dakika planı yakın açıya alındı. [FDA etiket ve kullanım rehberi](https://www.fda.gov/drugs/understanding-over-counter-medicines/sunscreen-how-help-protect-your-skin-sun) · [Stok atıfları](data/daily_15n2_assets.json)
- Önceki REA-Video çözümlemelerindeki nesneyle açılış, cümledeki anlam değişiminde kesme, yakın/genel plan dengesi, doğal doku ve yatay ışık ilkeleri uygulandı. Nihai iki MP4 aynı sabit REA-Video revizyonuyla ağsız CPU taramasından geçirildi. 15N.1'den korunan HyperFrames ve GSAP görüntüleri yeni araç çalıştırması olarak sayılmadı. [Referans incelemesi](PRO_REFERENCE_15J2.md)
- Yeni planlarda geniş karartma, altyazı harfleri çevresinde dar ve yumuşatılmış gölgeye indirildi. Kaynak altyazı glifleri zamanlarıyla birlikte kopyalandı. Korunan planların görüntü alanlarına dokunulmadı. Ana birleştirmede kaynak pikselleri doğrudan YUV karelerinden alındı. İnceleme kopyaları telefon için H.264 kodlanarak tekrar denetlendi.

## Kalıcı editoryal öğrenme

- `viewer_retention` kaynaklı açılış adaylarını değerlendirir, karşılık satırını ayırır ve 10 editoryal boyutu mevcut kalite laboratuvarına taşır. Ölçülmemiş boyutlara sayısal puan atamaz. Gerçek Instagram istatistikleri ayrı mevcut performans yolunda kalır. Eksik veya düşük puan estetik onay oluşturmaz.
- Skill Router mevcut rol ve becerilerle ilgili tarih veya güzellik dersini işler. Scene Director açılış, görsel kanıt, karşılık ve kapanışa ayrı kontrol ekler. AI Genel Yayın Yönetmeni ve mevcut uzman bağlamları ortak yönlendirmeyi alır. Otomatik tarih, onaylanmış sesle güzellik ve çift markalı günlük video girişleri açılış seçimini ve medya inceleme durumunu taşır. Sabit ses kayıtları ve onaylı yeniden oynatma akışlarının açılışları yerinde korunur.
- 15N.1 kullanıcı geri bildirimi ve 15J.2 görsel çıkarımları marka, kaynak commit'i ve özgün medya SHA-256 bilgisiyle kayıtlıdır. Sonraki üretim bunları yerelde okur. 40 uzman ve 175 Registry girdisi aynı kalır. [Kalıcı öğrenme kayıtları](data/viewer_editorial_lessons.json)

## Karşılaştırma

| Ölçüm | Reşit Taşı | Güneş Koruyucu Etiketi |
| --- | ---: | ---: |
| Tam video | 64,63 sn · 1.939 kare | 69,53 sn · 2.086 kare |
| Teslim biçimi | 1080×1920 · 30 FPS | 1080×1920 · 30 FPS |
| Kayıpsız ana dosyada doğrulanan korunan görüntü kareleri | 938 | 520 |
| 15N özgün AAC paketleri | 3.030 · birebir | 3.260 · birebir |
| 15N.1 önizleme estetik değerlendirmesi | 7,0 | 7,5 |
| 15N.2 tam Reels estetik değerlendirmesi | 8,0 | 8,2 |
| 15N.2 merak değerlendirmesi | 8,5 | 8,0 |
| 15N.2 tutma potansiyeli | 8,1 | 8,1 |
| 15N.2 hikâye akıcılığı ve karşılık | 8,4 | 8,2 |

Estetik görüş bir önceki 20 saniyelik önizlemeyle tam kurguyu karşılaştırır. Eşit uzunlukta bir A/B testi yapılmadı. Merak için 9/10 hedefi editoryal incelemede iki kopyada da açık kaldı. Tarih sorusu anlamlı bir karşılık veriyor, ancak dil ayrımını bekleme süresi uzun. Güzellik açılışı pratik bir etiket sorusu, ancak özgün sesin ilk uyarısı merak boşluğunun bir bölümünü erken kapatıyor. Bu puanlar editoryal değerlendirme, izlenme veya paylaşım oranı ölçümü değildir.

Hiçbir ücretli API, GPU veya Piper kullanılmadı. Yeni ses sentezi yapılmadı. 20 hikâye korundu. Main'e birleştirme veya Instagram yayını yapılmadı. 16A beklemede.

## Yeniden üretim

Kaynak varlıkların SHA-256 özetleri manifestte. 15N ve 15N.1 MP4'lerini `inputs/`, kaynak görüntüleri `assets/` altında kullan. Yerel Blender ile `blender_labels.py` komutuna `40`, `80` ve `storage` değerlerini vererek ilgili `checks/label40`, `checks/label80` ve `checks/storage` klasörlerini üret. Aynı Three.js ve Chrome yazılım bileşenleriyle `fort_depth` çıktısından `preview_15n1/archive_mesh.mjs` kullanarak `checks/fort-mesh` altında 41 kare yaz. Pimli Small ONNX ağırlığı yerel CPU'da çalışır. Kaynak medya ve ara sonuçların özetlerini teslim kanıtıyla karşılaştır.

```bash
python -m scripts.reels_15n2.fort_depth assets/fort.jpg assets/depth-small.onnx checks/fort-mesh
python -m scripts.reels_15n2.build tarih --assets assets --inputs inputs --generated checks --out deliverables
python -m scripts.reels_15n2.build bakim --assets assets --inputs inputs --generated checks --out deliverables
```

## Son ölçümler

| Teknik ölçüm | Reşit Taşı | Güneş Koruyucu Etiketi |
| --- | ---: | ---: |
| Zorunlu kontroller | 9/9 | 9/9 |
| Görsel mesafe, en düşük | 13 | 8 |
| Telefon boyutunda görülen altyazı örneği | 33/33 | 32/32 |
| Ses yüksekliği | -16.90 LUFS | -16.58 LUFS |
| Kapsamı tam doğrulanan hedeflenmiş son düzenleme | 1 plan | 4 plan |

REA-Video ekran hareketi ve kesme adayları ölçer. Teknik kesme doğrulamasında planlanan aralıklar ve gerçek kayıpsız kare dizileri karşılaştırıldı. Dikte ve başlangıç zamanlaması, önceki ölçümü doğrulanmış AAC paketlerinin birebir kopyasına ve mevcut altyazı bölgelerine dayanır. 15N.2 için konuşma yeniden üretilmedi.
