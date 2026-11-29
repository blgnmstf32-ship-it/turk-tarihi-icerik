# 16A · Instagram marka kimlikleri

15N.2'nin teknik kabulüyle açılan çalışma. Her marka için bir Reels ve on sessiz hikâye günlük hedefi korunur. İlk 30 gün marka başına 30 Reels ve 300 hikâye brifidir. Takvim, profil ve görseller kullanıcı incelemesindedir.

| | Tarihin Bilinmeyen Gerçekleri | Güzellik · geçici çalışma etiketi |
| --- | --- | --- |
| Öncelikli kitle | Türkçe konuşan 18–44 yaş meraklılar, müze ve arkeoloji takipçileri, kısa belgesel izleyicileri | Türkçe konuşan 18–44 yaş kozmetik kullanıcıları, bakım rutinini sadeleştirenler ve etiket karşılaştıranlar |
| İzleme ihtiyacı | Belgede veya eserde saklı ayrıntıyı fark etmek ve güvenilir kaynağı görmek | Ürünün dokusunu, etiketini veya kullanım adımını gerçek yakın planda görmek |
| Kategoriler | Anadolu, Türk tarihi belgeleri, dünya tarihi, nesne ve arkeoloji, harita ve arşiv | Etiket okuma, rutin, doku karşılaştırması, ürün ve aksesuar uygulaması |
| Görsel yön | Arşiv laciverdi, patinalı altın, kâğıt kırığı. DejaVu Serif başlık ve DejaVu Sans bilgi | Kırık pudra, koyu erik ve açık mercan. DejaVu Sans Bold başlık ve DejaVu Sans bilgi |
| Açılış | İlk karede ayrıntıyı göster. Soru, belirli bir kanıta bağlansın. Cevabı ikinci kanıtla aç. | İlk karede ürün veya cilt detayı. Gündelik soru aç. Gerçek uygulama ve etiketle yanıtla. |
| Bitiş | Birincil kaynak, bağlam ve iddianın sınırı. Bir sonrakine bağlanan doğal soru. | Uygulanabilir bir kontrol, etiket veya kaynak. Tek bir doğal kaydetme ya da paylaşma sebebi. |
| Anlatıcı | Charon | Sulafat |

Profil adı, biyografi ve doğal arama terimleri [marka sözleşmesinde](config/instagram_brands.json). Tarih profil adı korunur. Güzellikte **Cilt Bakımı ve Kozmetik** arama dostu profil adı taslağıdır. **Bakım Rehberi** görsellerde kullanılan geçici açıklama etiketidir. On marka adı, her biri için üç kullanıcı adı ve beş tarih kullanıcı adı [aday listesindedir](data/instagram_16a/profil_adaylari.json). Hesap, kullanıcı adı müsaitliği ve marka tescili işlemleri onay aşamasını bekler.

## Gönderi ve profil yüzeyleri

- Tarih profil tasarımları **Arşiv Kapısı** ve **Arşiv Monogramı**. Güzellik profil tasarımları **Doku Merceği** ve **Bakım Akışı**. Güzellik işaretleri aday isimlerden bağımsızdır. Bir işaret 1080×1080 karede üretilir ve merkezden dairesel kırpılır.
- Kapakta tek odak, kısa başlık ve açık kaynak/temsil bilgisi. 1080×1920 portre. Başlık ve seri etiketi, bu tasarımın merkez kırpımı için ayrılmış alanındadır. Her profil ızgarası ve oynatıcı yüzeyi insan incelemesinde tekrar kontrol edilir.
- Hikâyeler 1080×1920, sessiz. Görsel kanıt, tek kısa düşünce veya tek etkileşim görevi. Tarih koleksiyonları Başla, Eserler, Haritalar, Kaynaklar. Güzellik koleksiyonları Başla, Rutin, Etiket, Kaynaklar.
- Tarihte fotoğraf, canlandırma ve şema kaynağı yazılır. Renklendirilmiş ya da temsili sahne etiketlenir. Güzellikte doğal doku, yumuşak ışık, filtresiz çekim, tarafsız etiket okuma ve uygulama gösterimi kullanılır. Sağlık iddiası, yönlendirici tedavi önerisi ve yanıltıcı önce/sonra kurgusu editoryal kapıda elenir.

## İlk 30 gün

[Tarih takvimi](data/instagram_16a/tarih.tsv) ve [güzellik takvimi](data/instagram_16a/bakim.tsv) tür, başlık, açılış, kanıt odağı, ilk kare, doğal etkileşim ve araştırma adayını taşır. Kaynak adayları üretilmeden önce açılır ve her yeni iddia tam kaynak pasajına bağlanır. Arşiv görselinin hakları, çekimdeki kişinin ve ürünün izin durumu ayrıca onaylanır. Önerilen konular üretim kataloğuna kendiliğinden eklenmez.

| Günler | Tarih | Güzellik | Ölçülecek hipotez |
| --- | --- | --- | --- |
| 1–7 | Nesne açılışı ve gündelik belge | Etiket ve doku temelleri | Görsel ayrıntı açılışı ve kısa sorunun ilk saniyelere etkisi |
| 8–14 | Harita, yazıt ve kaynak okuma | Rutin ve uygulama kararları | İlk kare aynı türdeyken sorunun bitiş vaadine etkisi |
| 15–21 | Arşiv ile dönemsel karşılaştırma | Ambalaj, malzeme ve ürün işlevi | Kanıt sırası ve kısa kontrol kartının izleme ve kaydetmeyle ilişkisi |
| 22–30 | Fotoğraf okuma, mimari iz ve yan yana kanıt | Gerçek ışık, ürün dokusu ve küçük uygulama adımları | Aynı kategoride tek değişkenli kapak ve bitiş testi |

On hikâye brifi, aynı günün teması etrafında soru, ayrıntı, anket, bağlam, karşılaştırma, mini test, kaynak, Reels geçişi, kontrol kartı ve yarının konusuyla açılır. `python -m scripts.instagram_content_calendar --out çıktı` bunları 30'ar satırlık Türkçe CSV'lere açar. Tarih ve güzellik takvimleri bağımsızdır. Saatler İstanbul saatiyle planlama slotudur. İlk Reels zaman denemesi tarih 19.00 ve güzellik 20.00. Gelecek planlamada markaya özgü mevcut takvim ve gerçek karşılaştırma verisi kullanılır.

Takip kazanımı için her profilde onay sonrasında “Buradan başla”, iyi bir seri örneği ve kaynak ilkelerini anlatan sabitlenmiş gönderi planlanır. Reels tek bir doğal yorum veya kaydetme sebebiyle biter. Hikâye anketinden gelen sorular haftalık konu toplantısına girer. Takipçi soruları kaynaklı ve insan onaylı yanıtla sonraki içeriğe geri döner. Müze veya kozmetik okuryazarlığı üreticileriyle organik ortak içerik, konu uyumu ve haklar onaylandıktan sonra değerlendirilir.

İlk haftadan sonra Reels verisini marka ve kategori bazında benzer erişim pencerelerinde 24 saat ve 7 gün karşılaştır. Hesapta bulunan ölçülerden ortalama izleme süresi, ilk saniye tutma, kaydetme/erişim, paylaşma/erişim ve takip kazanımını kaydet. Takip atfı hesap düzeyindeyse gönderiye dağıtma. Küçük örneklemi not et, paydayı yaz ve erişilemeyen ölçüyü boş bırak. Aynı karşılaştırmada tek kurgu değişkeni kullan. İnsan onayı, editoryal plan puanı ve gerçek Insights verisi ayrı kayıtlar olarak ele alınır. [Meta · Instagram Best Practices](https://about.fb.com/news/2024/10/best-practices-education-hub-creators-instagram/)

## Üretim bağlantısı

- `tarih` ve `bakim` iç anahtarları korunur. Görsel taslak sözleşmesi marka, dil ve platform katmanlarını ayrı tutar. Instagram Türkçe taslak adaptörü etkindir. Facebook, TikTok, YouTube ve ek diller kendi biçim ve yerelleştirme kararını bekler.
- Güzellik adı `null`, her iki tasarım `preview` ve otomatik paylaşım `false`. Bir aday seçilirse isim, yerel profil metni ve görsel yön birlikte kullanıcı kararıyla yazılır. Arşivdeki Charon ve Sulafat sesleri, videolar ve 20 hikâye bu aşamada yeniden işlenmez.
- Genel Yayın Yönetmeni ve uzman yönlendirmesi ortak marka sözleşmesini alır. Kapak, açıklama, SEO, görsel, hikâye, takvim ve performans rolleri için 18 ayrı görev `role_tasks` alanındadır. 40 rol, 175 Registry girişi ve üretim izinleri korunur.
- Tarih otomatik üretimi ve güzellik yerel üretimi dikey kapak JPG'sini yeni taslak için üretir. Tarih ve güzellik hikâye girişleri tema ve başlık fontunu sözleşmeden alır. 15N hikâye ve mevcut MP4 kapsam onarımları eski görsel yolunu korur. 30 günlük taslak takvim konu onayı ve kaynak bağlamadan medya tetiklemez.
