# 16B Final · Instagram ve Facebook yayın stüdyosu

1 Aralık 2026. Kullanıcı günlük üretim ve paylaşım için ayrı otomatik moda yetki verdi. Bu takvim 16A ve 16B.1'deki önceki yayın önerilerinin yerini alır. Mevcut tek paketli manuel Instagram yolu kullanılabilir durumda.

## Marka ve teslim hedefleri

| Marka | Instagram | Facebook | Logo | Anlatıcı | Günlük özgün varlık |
| --- | --- | --- | --- | --- | --- |
| Tarihin Bilinmeyen Gerçekleri | @tarihinbilinmeyen_gercekleri | Mevcut bağlı tarih Sayfası | Arşiv Kapısı | Charon | 2 Reels, 10 hikâye |
| Bir Damla Merak | @birdamlamerak.tr | Bir Damla Merak | Bakım Akışı | Sulafat | 2 Reels, 10 hikâye |

Her marka iki farklı Reels konusu işler. Ortak 4 Reels ve 20 hikâye Instagram ve Facebook için 48 yayın konumu doldurur. Aynı SHA-256 ve HTTPS nesnesi iki hedefe bağlanır. Instagram açıklaması 3–5, Facebook açıklaması 1–3 farklı konu etiketi taşır. Hikâyedeki metin ve gerekiyorsa AI açıklaması görselin kendisinde kalır.

## Türkiye saatiyle ilk 14 gün

| Reels | Instagram | Facebook |
| --- | --- | --- |
| Tarih | 12.30, 20.30 | 12.45, 20.45 |
| Güzellik | 11.30, 19.00 | 11.45, 19.15 |

| Sıra | Tarih Instagram | Güzellik Instagram |
| --- | --- | --- |
| 1 | 08.00 Günün tarihi bilgisi | 08.00 Sabah bakım önerisi |
| 2 | 09.30 Bilinmeyen gerçek | 09.30 Bakım hatası |
| 3 | 11.00 Tarihi eser veya belge | 11.00 İlk Reels tanıtımı |
| 4 | 12.00 İlk Reels tanıtımı | 12.00 İlk Reels sonrası bilgi |
| 5 | 13.00 İlk Reels sonrası ek bilgi | 14.00 Kozmetik içerik bilgisi |
| 6 | 15.30 Tarihi olay | 15.30 Doğru bilinen yanlış |
| 7 | 17.00 Arkeolojik keşif | 17.00 Ürün etiketi incelemesi |
| 8 | 19.30 Tarihi gizem | 18.30 İkinci Reels tanıtımı |
| 9 | 20.00 İkinci Reels tanıtımı | 19.30 İkinci Reels sonrası bilgi |
| 10 | 22.00 İkinci Reels sonrası bilgi | 22.00 Akşam bakım bilgisi |

Facebook hikâyeleri tablodaki her saatten 15 dakika sonrasına gelir. 00.30 araştırma, 01.00 editoryal çalışma, 02.00 medya üretimi, 06.00 kalite, 07.00 paketleme ve 23.30 performans raporu hedefleridir. İşçiler tarih ve saatleri `Europe/Istanbul` ile hesaplar ve UTC karşılıklarını makbuzda saklar. Yayın işleri hazırlığa en çok 10 dakika erken başlayabilir. 12 dakikadan fazla geciken yayın konumu kapanır. Geçmiş konumlar toplu gönderime dönüşmez.

## Uygulama ve canlı önkoşullar

| Hedef | Son canlı kanıt | Yayın durumu |
| --- | --- | --- |
| Tarih Instagram | Sahip İşletme geçişini bildirdi. Hedef profesyonel hesap, kota ve `FINISHED` durumundaki yayımlanmamış hikâye kapsayıcısı doğrulandı. | Canlı pilot yayını bekliyor. |
| Güzellik Instagram | GitHub hedef hesabı ve kotayı doğruladı. Hesap sahibi İşletme geçişini bildirdi. Meta, sabit hikâye dosyasının yayımlanmamış kapsayıcısını `FINISHED` olarak işledi. | Canlı pilot yayını bekliyor. |
| Tarih Facebook | Hedef Sayfa ve bağlı Instagram hesabı, PAGE anahtarının üç yayın kapsamı ve Stories okuma erişimi GitHub Actions ile doğrulandı. | Canlı Reels ve Stories pilotu bekliyor. |
| Güzellik Facebook | Hedef Sayfa ve bağlı Instagram hesabı, PAGE anahtarının üç yayın kapsamı ve Stories okuma erişimi GitHub Actions ile doğrulandı. | Canlı Reels ve Stories pilotu bekliyor. |

Tarih bağlantısını ve eski başarılı anahtarları koru. Güzellikte canlı Explorer kotası veren kullanıcı anahtarı için `instagram-bakim` ortamındaki `IG_FACEBOOK_USER_TOKEN` ayrı sırdır. Facebook yayın izni için her marka ortamında ayrı bir `FB_PAGE_ACCESS_TOKEN` gerekir. İki hedef için aynı hesap eşlemesi korumalı `IG_USER_ID`, `IG_PAGE_ID` ve `IG_EXPECTED_USERNAME` ile doğrulanır. Token denetimi, ilgili Meta uygulamasının korumalı `META_APP_ACCESS_TOKEN` değeri ve `META_APP_ID` değişkenini kullanır. Program sadece token türünü, onaylı kapsamları, geçerlilik tarihini ve veri erişimi bitişini raporlar. [Tarih GitHub doğrulaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46520765841) · [Güzellik teşhisi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46520741209) · [Meta hata kodları](https://developers.facebook.com/docs/graph-api/guides/error-handling)

16B Final koduyla 1 Aralık 08.56 TSİ’de çalışan taze `verify/bakim`, ilk Sayfa GET isteğinde HTTP 401 ve Meta 190/467 hatasını yeniden doğruladı. Token inceleme adımı `not_configured` döndürdü. Bu koşu Facebook yayın iznini veya yeniden yetkilendirilmiş Instagram anahtarını doğrulamadı. [Güzellik 16B Final koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46586634448)

1 Aralık 2026’da Meta Graph API Explorer v27 üzerinden yetkili Facebook User oturumuyla Bir Damla Merak Sayfası ve `@birdamlamerak.tr` eşleşmesi yeniden doğrulandı. Kota 86.400 saniyede 0/100. Meta Access Token Debugger bu kısa süreli anahtarın geçerli olduğunu ve Türkiye saatiyle 1 Aralık 2026 11.00’de sona ereceğini gösterdi. Veri erişimi 28 Şubat 2027 23.54 TSİ’ye kadar. `instagram_content_publish`, `instagram_basic`, `pages_show_list`, `pages_read_engagement`, `ads_read` ve `public_profile` onaylı. Bu anahtar `pages_manage_posts` taşımıyor.

1 Aralık 2026 09.37 TSİ. Yetkili uzun süreli Meta User anahtarı aynı kapsamlarla yalnızca `instagram-bakim` ortamındaki `IG_FACEBOOK_USER_TOKEN` sırrına kaydedildi. Meta Debugger geçerlilik bitişini 29 Ocak 2027 18.55 TSİ, veri erişimi bitişini 28 Şubat 2027 23.54 TSİ olarak doğruladı. GitHub `verify/bakim` ikinci denemede `facebook_user_secret` kimlik bilgisiyle geçti. Sayfa bağlantısı, etkin kullanıcı adı ve 86.400 saniyede 0 kullanım ve 100 hak doğrulandı. Ortamda Meta uygulaması denetleme bilgisi bulunmadığından GitHub’daki ek adım `not_configured` döndürdü. Facebook Sayfa yayın izni, Instagram İşletme hesabı bildirimi ve canlı pilot bekliyor. [Başarılı ikinci deneme](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46586634448/attempts/2)

Facebook Sayfa anahtarı `pages_manage_posts`, `pages_read_engagement` ve `pages_show_list` gerektirir. İçerik görevine sahip kullanıcı tarafından alınır. Reels ve Stories ayrı API kullanır. Stories listesinin okunabilmesi, tek başına yayın izni veya başarılı pilot sayılmaz. Desteklenmeyen çıkartma ve interaktif özellikler makbuza eklenmez. [Facebook Reels](https://developers.facebook.com/documentation/video-api/guides/reels-publishing) · [Facebook Stories](https://developers.facebook.com/documentation/video-api/page-stories-api) · [Instagram yayın](https://developers.facebook.com/documentation/instagram-platform/content-publishing)

Pilot medya ve görsel atıfları [doğrulanmış HTTPS Pages adresinde](https://blgnmstf32-ship-it.github.io/turk-tarihi-icerik/) erişilebilir. Dosya adları SHA-256 ile sabit. Oturumsuz ve yönlendirmesiz GET, içerik türü ve dosya özeti 24 nesne için doğrulandı. `IG_MEDIA_HOST=blgnmstf32-ship-it.github.io` iki Instagram ortamında kayıtlı. Facebook video yükleme isteği yalnız Meta'nın doğrulanmış yükleme sunucusuna gider.

## Çalışma akışı

| Adım | Girdi ve sonuç |
| --- | --- |
| Takvim | `python -m scripts.media_studio plan --date YYYY-MM-DD` gönderi ve çalışma saatlerini verir. |
| 15N.2 pilot hazırlığı | `python -m scripts.studio_pilot --archive PAKET.zip --date YYYY-MM-DD --out DIZIN` iki Reels, yirmi hikâye ve iki kapağı mevcut dosyalardan ortak SHA-256 adlarıyla hazırlar. Tarih kaynağı ve görsel atıf listesinin izleyici tarafından erişilebilir olması yayın önkoşuludur. |
| Salt okunur doğrulama | Mevcut GitHub Actions `verify` kipinde Instagram ve Facebook hesap kimliği ile kimlik bilgisi denetimleri ayrı çalışır. `python -m scripts.media_studio verify --brand MARKA --platform PLATFORM` aynı korumalı değerleri kullanır. |
| Kuyruğa alma | `enqueue --db KALICI_DB --edition PAKET.json --evidence-dir KARAR_DIZINI`. İki platforma aynı dosyayı yazar. İki farklı konu, geçerli SHA-256, iki açıklama ve kalite kararının baytları doğrulanır. |
| Pilot | Kayda `--pilot` eklenir. Her markada yalnız özgün 15N.2 Reels SHA-256'sı ve ilk mevcut hikâye kartı bu moda kabul edilir. İlk pilot günlük yuvasını kullanır. |
| Yayın | `dispatch --db KALICI_DB --brand MARKA --platform PLATFORM`. Her marka/platform ayrı süreçtir. Kalıcı SQLite, aynı hedef ve SHA-256 için ikinci kaydı engeller. Dağıtımda tek kalıcı disk ve hedef başına süreç kilidi gerekir. |
| Makbuz | `receipts --db KALICI_DB` marka, hedef, yayın durumu, gerçek medya kimliği ve UTC işlem zamanını döndürür. Eksik kimlik uydurulmaz. |
| Ölçüm | `insights --db KALICI_DB --brand MARKA --platform PLATFORM`. Beklenen Insights kapsamı yoksa işlem açık hata verir. |

Kuyruk öğeleri `slot`, `kind`, `sha256`, `url`, `topic_id`, `title`, `ai_generated` ve `quality` alanlarını taşır. Reels ayrıca `voice`, `resolution`, `fps`, `duration_seconds`, `captions.instagram`, `captions.facebook` ve varsa `cover` alır. Kalite kararı ayrı `SHA256.json` dosyasında `brand`, `topic_id`, `media_sha256` ve `quality` alanlarıyla bağlanır. Karar, gerçek kaynak, telif, görsel etiket, açılış, merak, anlatı, görüntü, ses ve altyazı kontrollerinden gelir. Yeni Reels için merak eşiği 9/10'dur. Keşif ve tahmin puanları gerçek izleyici verisi olarak kaydedilmez. 15N.2 pilotu kullanıcının seçtiği özgün dosyalarla sınırlı. Önceki merak değerlendirmeleri 8,5 ve 8,0 idi.

Facebook ve Instagram otomatik çapraz paylaşımı kapalı olduğu doğrulandığında `STUDIO_DIRECT_ONLY=1` kullanılabilir. Hedef ve format için pilot anahtarı `STUDIO_PILOT_<PLATFORM>_<REELS|STORIES>`, sonraki günlük yayın anahtarı `STUDIO_AUTO_<PLATFORM>_<REELS|STORIES>` olur. Anahtarlar varsayılan kapalıdır. Günlük mod bir pilot yayında gerçek Meta kimliği doğrulanana kadar ilgili hattı açmaz. Acil durdurma `STUDIO_STOP`, `STUDIO_STOP_<PLATFORM>` veya `STUDIO_STOP_<PLATFORM>_<REELS|STORIES>` ile uygulanır. Her marka kendi ortamını kullanır. Ağ sonucu belirsiz kaldığında önce platformun durum sorgusu yapılır. İstek yayınlanmış olabilirken ikinci kez gönderilmez. Açık kota reddinde aynı kapsayıcı için sınırlı yeniden deneme yapılır.

## Gözlem, kapasite ve devir

Instagram ve Facebook Insights ayrı makbuzlara yazılır. Reels başlangıç ölçüm aralıkları 24, 72 ve 168 saat, hikâye aralıkları 1 ve 19 saattir. Facebook Stories video/erişim ölçümleri doğrulanmış bir uç nokta yoksa erişilemez olarak kaydedilir. 14 ayrı gözlem günü ve saat başına en az 14 ölçüm oluşmadan zaman karşılaştırması hazır sayılmaz. Sonuçlar gözlemseldir. [Instagram Media Insights](https://developers.facebook.com/documentation/instagram-platform/reference/instagram-media/insights) · [Facebook Video Insights](https://developers.facebook.com/docs/graph-api/reference/video/video_insights/)

Günlük kaynak araştırması ve üretiminin bu kuyruğa bağlanması, mevcut Güzellik Sulafat medya girdileri, gerçek 4+20 kapasite koşusu, kalıcı çalışma ortamı ve kullanıcıya arıza bildirimi bekliyor. Mevcut 40 uzman ve 175 Registry kaydı korunuyor. 16B.1 onaylı 2+20 dosyanın ortak pilot deposu 22 medya nesnesi ve 2 kapak içerir. Bu hazırlık yeni günlük kapasite testi değildir. Bu aşamada yeni ses, görsel ve model çağrısı yapılmadı. GitHub Actions `schedule` varsayılan dalda çalışır. `main` değişikliği olmadan otomasyon için korumalı kalıcı bir zamanlayıcı ve veri deposu gerekiyor. [GitHub Actions zamanlama belgeleri](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

## Token takibi ve HTTPS pilotu

Tarayıcı araç tanısında uzun süreli güzellik anahtarının bir kesiti göründü. Tam değer açığa çıkmadı. GitHub Actions doğrulaması gizli ortam değeriyle başarılı. Meta'nın belgelediği kapsam ve uygulama izinlerini iptal etme işlemleri bu bağlantıyı da etkileyebilir. Bu gözlemde çalışan anahtar yerinde bırakıldı. Tam anahtarın açığa çıktığına dair yeni kanıtta etkin bağlantıyı yeniden doğrula, yeni kimlik bilgisini yalnız ilgili korumalı ortama al ve eski erişimi Meta'nın resmi yoluyla iptal et.

[Token süre kaydı](config/studio_token_expiry.json) yalnız doğrulanmış tür ve bitiş bilgilerini taşır. `python -m scripts.studio_token_alerts` Türkiye takvimine göre 30, 15, 7 ve 1 gün kala hem token hem veri erişimi bitişi için ayrı uyarı üretir. `--at 2026-12-30T09:00:00+03:00` ile ilk uyarıyı çevrimdışı sınamak mümkün. Yenileme doğrulandığında bu kaydı güncelle. Facebook yayın anahtarlarının süreleri bilinmiyor.

Pilotun iki MP4, yirmi JPEG hikâye, iki JPEG kapak ve görsel atıfları [GitHub medya ön sürümünde](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/releases/tag/studio-media-16b-pilot-v1) durur. Yalnız SHA-256 değeri sabit bu arşivi alan [Pages iş akışı](.github/workflows/studio_pilot_pages.yml) herkese açık HTTPS nesneleri için MIME ve dosya özeti kontrolü çalıştırır. Bu akış Meta yayın takvimi çalıştırmaz. Pilot kaydı ancak canlı HTTPS kontrolü ve ayrı Meta yayın makbuzundan sonra hazır sayılır.

Bir Damla Merak, Meta Business Suite Sayfalar ekranında yetkili Facebook kullanıcısına İçerik ve İstatistikler görevlerini gösterdi. Mevcut Instagram User anahtarı `pages_manage_posts` içermediğinden bu gözlem Facebook API yayın izni yerine geçmez. İki Instagram hesabının Business alt türü ve iki Facebook Sayfasının yayın anahtarları doğrulanmayı bekliyor.

Kota arasından önce aynı yetkili Meta Business Suite oturumunda Tarihin Bilinmeyen Gerçekleri Facebook Sayfası ve `@tarihinbilinmeyen_gercekleri` eşleşmesi görüldü. Sayfada bir tam erişimli kişi listelendi. Güzellik Instagram varlığı `@birdamlamerak.tr` olarak ayrı ekranda doğrulandı. Bu arayüzdeki görevler API kapsamı veya Instagram Business alt türü olarak kaydedilmez. Kota arasından sonra açılan bulut tarayıcıda Meta oturumu yeniden giriş istedi.

1 Aralık 2026. Yeniden açılan Meta Explorer oturumunda `GET /me/permissions` her iki mevcut uygulama için `pages_show_list`, `pages_read_engagement`, `instagram_basic` ve `instagram_content_publish` kapsamlarını `granted` olarak gösterdi. Bir Damla Merak için `ads_read` da onaylı. `pages_manage_posts` iki yanıtta da yok. Tarih `GET /me/accounts?fields=id,name,tasks` boş liste döndürdü. İki panelde **Manage everything on your Page** kullanım durumu eklenebilir olarak görüldü. Uygulama erişimi değiştirilmeden önce bu kapsam ve ilgili Sayfalar için işlem anında kullanıcı onayı bekleniyor. Bir Damla Merak Instagram düğümü Graph v27.0 `account_type` alanını hata 100 ile reddetti. Instagram Business alt türü uygulamanın kendi hesap ayarlarından doğrulanacak.

Açık GitHub sürümünden arşiv HTTPS üzerinden tekrar indirildi ve özgün SHA-256 ile eşleşti. [İlk Pages koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46593983638) `github-pages` ortamının önceki dal kuralında durdu. Kullanıcı onayıyla `stage-15i-cinematic` için tek dal kuralı eklendi. [İkinci Pages koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46593983638/attempts/2) 1 Aralık 2026 10.09 TSİ'de tamamlandı. 2 Reels, 20 hikâye ve 2 kapağın doğrudan HTTPS erişimi, içerik türü ve SHA-256 özeti doğrulandı. Meta pilotları iki Instagram hesabının Business türü ve ayrı Facebook Sayfa yayın izinleri doğrulandıktan sonra ilerler. Token bitişi için her gün 09.00 TSİ’de yalnız bu depodaki süre kaydını okuyan bildirim görevi etkin. İlk kontrol 2 Aralık 2026, mevcut tarihlere göre ilk uyarı 30 Aralık 2026.


## Facebook Page yayın erişimi

1 Aralık 2026 13.52 TSİ. Her iki mevcut uygulamaya kullanıcı onayıyla **Manage everything on your Page** kullanım durumu ve `pages_manage_posts` kapsamı eklendi. OAuth varlık seçiminde her uygulama kendi mevcut Sayfası ve bağlı Instagram profiliyle sınırlandı. Meta Access Token Debugger iki `PAGE` anahtarının da doğru uygulamaya ve doğru Sayfaya bağlı olduğunu gösterdi. Anahtarlar yalnız ilgili marka ortamındaki `FB_PAGE_ACCESS_TOKEN` sırrında. Tarih denetimi için aynı uygulamanın geliştirici kullanıcı anahtarı kullanılıyor. Bir Damla Merak denetimi önceden doğrulanmış Instagram kullanıcı anahtarını yeniden kullanıyor. Meta uygulama sırrı aktarılmadı. [İki markanın doğrulama koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46630832374)

Her iki Page anahtarında `pages_manage_posts`, `pages_read_engagement` ve `pages_show_list` doğrulandı. Meta Page anahtarlarına bitiş tarihi göstermedi. [Token süre kaydı](config/studio_token_expiry.json) veri erişimi için Tarih'te 1 Mart 2027 13.46 TSİ, Güzellik'te 1 Mart 2027 13.42 TSİ kaydeder. Her iki gönderi hedefi için Stories okuma başarılı. İlk sosyal yayın ve gerçek Meta medya kimliği henüz yok. Instagram Business alt türü her profilin yerel ayarından doğrulanmayı bekliyor.


## Bir Damla Merak Instagram hikâye ön kontrolü

1 Aralık 2026. Profil sahibi `@birdamlamerak.tr` hesabını Instagram uygulamasında İşletme türüne geçirdiğini bildirdi. `IG_ACCOUNT_TYPE=BUSINESS` yalnız `instagram-bakim` ortamına kaydedildi. Canlı ön kontrol doğru Meta varlığını, yayın kotasını, geçmişte onaylanan hikâye JPEG'inin HTTPS erişimini ve SHA-256 özetini doğruladı. Meta kapsayıcısı `17939420856147259` `FINISHED` durumunda. Kapsayıcı yayımlanmamıştır ve yayın kimliği değildir. `media_publish` çağrılmadı. [GitHub Actions ön kontrolü](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46636100517)

İlk ön kontrol, geçerli Meta User anahtarının `expires_at=0` yanıtını reddetti. Yeni doğrulayıcı bu durumu yalnız aynı uygulama ve kapsamı doğrulanmış, ileride sonlanan veri erişim süresine sahip geçerli User anahtarında kabul ediyor. Son canlı yanıtta ayrı token bitişi bulunmadı. Meta veri erişimi 1 Mart 2027 13.42 TSİ'ye kadar. Tarih Instagram hesabının İşletme beyanı hâlâ bekliyor.

1 Aralık 2026 14.38 TSİ. Profil sahibi `@tarihinbilinmeyen_gercekleri` hesabının İşletme geçişini bildirdi. `instagram-tarih` ortamına `IG_ACCOUNT_TYPE=BUSINESS` kaydedildi. Meta, onaylı ilk hikâye dosyasından `17903027562395423` yayımlanmamış kapsayıcısını oluşturdu ve `FINISHED` döndürdü. Aynı anda bağlı hesap, kota, yayın kapsamları ve 1 Mart 2027 13.46 TSİ veri erişimi bitişi doğrulandı. Bu koşu gerçek paylaşım yapmadı. [Tarih hikâye ön kontrolü](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46638316098)


## Dört hedefte yayımlanmamış pilot medya doğrulaması

1 Aralık 2026 14.41 TSİ. İki özgün 15N.2 MP4 dosyası, iki Instagram hesabında Facebook Login ile ilgili Sayfanın `PAGE` anahtarını kullanarak `FINISHED` Reels kapsayıcısına dönüştü. Tarih Instagram kapsayıcısı `17903027988395423`, Güzellik Instagram kapsayıcısı `17939423769147259`. Facebook, aynı iki MP4 yüklemesini tamamladı ve ilk hikâye JPEG'lerini yayımlanmamış fotoğraf olarak kabul etti. Tarih Facebook video yüklemesi `1193890696654818`, fotoğraf `122104045323561762`. Güzellik Facebook video yüklemesi `2138104280133013`, fotoğraf `122096462895572627`. [Dört hedefin GitHub Actions koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46638685616)

Bu kimlikler hazırlama kimliğidir. İlk canlı Meta medya makbuzları yok. Çift gönderiyi önlemek için her markada Reel ve Hikâye otomatik çapraz paylaşım durumunu doğrula ve yayın kuyruğu için doğrulanmış ayrı zaman penceresini kullan. Pilot, iki hesap türü ve iki Sayfa yayın yetkisi doğrulandığı için yayımlanmamış medya işleme aşamasını tamamladı. `STUDIO_DIRECT_ONLY` ve otomatik yayın anahtarları devreye alınmadı.

## 16B Final · 1 Aralık canlı pilotu

Kullanıcı ilk gerçek yayınları başlatma talimatı verdi. 15N.2 kaynak dosyaları ve doğrulanmış HTTPS nesneleri kullanıldı. Facebook Reels için önceki iki kesin video yükleme kimliği ve ilgili Sayfa tokenı kullanıldı. Meta'ya gönderilen Facebook açıklamalarında kaynak ve tam görsel atıf adresi var. 19.15 ve 20.45 Facebook Reels saatleri günlük şablondaki ikinci yuvalar. Instagram'da günün sonraki uygun bilgi yuvalarında birer onaylı mevcut hikâye seçildi. Hiçbir video, hikâye, ses veya kapak yeniden üretilmedi.

| Hedef | İçerik ve yerel saat | Meta kanıtı | Durum |
| --- | --- | --- | --- |
| Bir Damla Merak Facebook | Güneş koruyucu etiketi, 19.15 | `2138104280133013`, [canlı yayın doğrulaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46687221873/attempts/2) | Yayımlandı. 19.15.33 TSİ’de `published` görüldü |
| Tarihin Bilinmeyen Gerçekleri Facebook | Reşit Taşı, 20.45 | Hazırlanan video `1193890696654818` | Meta 19.07'de `scheduled` ve hedef saati döndürdü |
| Bir Damla Merak Instagram | SPF bilgisi, 19.30 | [Instagram pilot iş akışı](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46687852426) | GitHub Actions canlı saatini bekliyor |
| Tarihin Bilinmeyen Gerçekleri Instagram | Reşit Taşı'nın kırık üst kenarı, 22.00 | [Instagram pilot iş akışı](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46687852426) | GitHub Actions canlı saatini bekliyor |

[Facebook pilotu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46686862624) içindeki tarih işi ilk okumada zamanlama makbuzunu yanlış yorumladı. Meta, belgede Unix zaman damgası olarak tanımlanan alanı ISO 8601 biçimli metin döndürdü. [Salt okunur koşu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46687221873) 20.45 TSİ planını doğruladı. ISO 8601 ve Unix zaman damgası birlikte destekleniyor. İlk gönderme isteği tekrarlanmadı. Bir Damla Merak kaydında Meta `publish_time` alanında 14.40.38 yükleme zamanını verdi. Kesin yayın saniyesi yerine Graph API'nin canlı yayını ilk doğruladığı 19.15.33 ve ikinci doğrulama 19.16.55 TSİ kaydedildi. İkinci kontrolde bağlı Instagram profilinin son Reels kayıtlarında aynı içeriğin kopyası görünmedi.

Bu pilotta doğrudan API Facebook için yalnız Reels, Instagram için yalnız hikâye gönderir. Aynı dosyanın ikinci hedefteki doğrudan gönderimi, Meta çapraz paylaşım durumu teyit edilene kadar kapalıdır. Her hedef kendi kimlik ve izin kontrolüne tabi. Yayın yanıtı kaybolursa önce kapsayıcı veya video durumu okunur. 23.30 TSİ tek seferlik makbuz takibi, zamanlanmış içeriği ancak gerçek yayın durumu görüldüğünde sayar.

Günlük otonom dağıtım ve üretim hâlâ kapalı. Instagram Reels ve Facebook Stories doğrudan pilotları, kalıcı iş kuyruğu ve zamanlayıcı, dört yeni Reels ve 20 yeni hikâyenin gerçek kapasite deneyi, Insights ve günlük öğrenme işletimi bekliyor. 40 uzman, 175 Registry kaydı, Charon, Sulafat ve manuel yol korundu. Bu pilotta ücretli hizmet, yeni model çağrısı veya GPU/TPU kullanımı olmadı.

### 1 Aralık · Bir Damla Merak iki platform hikâye makbuzu

Onaylı SPF kartı iki platformda aynı JPEG ile yayımlandı. SHA-256 `8b291f7458bb46c9b592418a83169c0c16d8728b4670ca1385fd53ae77aa6fb2`. Instagram, `@birdamlamerak.tr` hikâyesini 19.30.02 TSİ'de canlı listede doğruladı. Instagram medya kimliği `18130268326672204`. [Instagram koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46687852426/job/142786703393)

Daha sonra Facebook Sayfasının aktif hikâyeleri boş görüldü ve önceki hazırlama fotoğrafı `122096462895572627` doğrudan hikâyeye dönüştürüldü. Gönderi kimliği `1131346053129617`. 20.03.50 TSİ'deki salt okunur çağrı, aynı Sayfada `published` durumunu ve doğru fotoğraf kimliğini döndürdü. İlk koşu yanıtı büyük harfle beklediği için gerçek gönderiyi başarısız raporladı. Belirsizlikte yeniden gönderme yapılmadı. Facebook istemcisi artık durum değerinde büyük ve küçük harfi kabul ediyor. [Gerçek Facebook makbuzu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46698625279/job/142825564650)

Tarih markası için Facebook hikâyesi 22.15 TSİ sonrasında bir kez denenebilir. Önce özgün 22.00 Instagram koşusunun `published` makbuzu, doğru hesap, aynı JPEG özeti ve Meta'nın canlı hikâye listesi eşleşmeli. Facebook Sayfasında aynı kartın zaten bulunabileceği bir aktif hikâye varsa doğrudan gönderim durur. Bu iki tek seferlik pilot, düzenli oto-yayın ve tam günlük kapasite doğrulaması yerine geçmez.

## 16B Final · 1 Aralık otonom devreye alma

Saat 21.57 TSİ'de [Tarih Instagram hikâye işi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46687852426/job/142786704661) Sayfa bağlantısı GET isteğinde HTTP 400 ve Meta kod 200 aldı. Hikâye kapsayıcısı oluşturmadı ve yayın çağrısı yapmadı. [Facebook Tarih hikâye işi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46699151359/job/142827450537), Instagram'dan gerçek yayın makbuzu olmadığı için gönderim yapmadı. Başarılı Bir Damla Merak Reels ve iki platform hikâye kimlikleri önceki bölümde kayıtlıdır.

23.13 TSİ'de [salt okunur Meta teşhisi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46735149660) iki markada da Sayfa kimliğini ve canlı listeleri okuyamadı. Mevcut erişim bilgileriyle v25/v27 belirteç incelemesi aynı HTTP 400 / Meta 200 / 5258005 sonucunu verdi. Bu nedenle sorun belirli bir hikâye dosyasına veya seçili Graph sürümüne indirgenemez. Meta erişimi yeniden doğrulanana kadar üretim ölçümü ve kuyruk kontrolleri bağımsız ilerler. Çalışan anahtarların GitHub değerleri değiştirilmedi ve denetim değeri kayda yazılmadı. Reşit Taşı Facebook Reels'inin 20.45 için planı önceki API sonucunda doğrulandı. Yeni Meta okuması canlı yayını şu anda doğrulayamadı.

2 Aralık 2026'da Meta yönetici oturumu açıldıktan sonra GitHub Actions mevcut erişim bilgileriyle iki Sayfa kimliğini ve bağlı Instagram listelerini yeniden okudu. Tarih kontrolü 00.02.47 TSİ'de `@tarihinbilinmeyen_gercekleri` hesabının ve Facebook Sayfasının aktif hikâye listelerini boş buldu. Reşit Taşı Reels'i `1193890696654818` hâlâ `scheduled` döndü. [Tarih salt okunur kontrolü](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46735149660/job/142990024986)

Bir Damla Merak kontrolü 00.03.31 TSİ'de `@birdamlamerak.tr` bağlantısını ve mevcut Facebook pilot makbuzlarını doğruladı. Reels `2138104280133013`, hikâye `1131346053129617` ve ikisi de `published`. Bu kontrolde yeni yayın makbuzu oluşmadı. [Bir Damla Merak salt okunur kontrolü](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46735149660/job/142990615599)

Tarih hikâyesi kurtarma yolu sonraki tarihin ilk yayın yuvasını kullanabilir. Korumalı Tarih ortamında Meta hesabı ve kota doğrulanınca `python -m scripts.studio_first_instagram_story --brand tarih --date YYYY-MM-DD --recovery` 08.00 TSİ yuvasında çalışır. Tarih, özgün ilk pilot gününden sonra olmalıdır. Kapsayıcı açılmadan önce aktif hikâye listesi eksiksiz ve boş olmalıdır. Bu tek seferlik yol yalnız başarısız ilk pilot için kullanılır. Sağlam bir canlı makbuz doğrulandıktan sonra tekrar kullanılmaz. Aralık 1 geçmiş yuvaları toplu gönderilmez.

### Kalıcı kuyruk ve zamanlayıcı

`scripts.studio_tick` bugünün ve yarının iki marka paketi için ayrı kalite kontrolleri ve 12 yuva tamlığı uygular. Onaylanan aynı SHA-256 iki platform işine bağlanır. Kalıcı SQLite dosyası `/var/lib/media-studio/delivery.sqlite3` ve marka/platform dosya kilitleri süreç kapanıp açılsa da kuyruğu korur. Eksik veya hatalı bir marka paketi öteki markanın işini durdurmaz. İşleyici yalnız canlı hedef ve kota kontrolünden sonra, tanımlı yayın penceresinde dağıtır. Üretim paketi dizini `editions/YYYY-MM-DD/MARKA/edition.json`, kalite kayıtları aynı dizindeki `quality/` dizinindedir. Yayın için mevcut acil durdurma, gerçek pilot kanıtı ve çapraz paylaşım kontrolleri geçerlidir.

`service/media-studio.service` ve `service/media-studio.timer` mevcut Linux systemd zamanlayıcısında her dakika çalışacak bir kurulum sağlar. Örnek yollar `/opt/media-studio` kaynak kopyası ve `/etc/media-studio` özel kimlik bilgisi dizinidir. `bakim.json` ve `tarih.json` ayrı ve izinleri 0600 olan dosyalardır. Doğrulanmış bir kalıcı çalıştırıcıda hizmet sahibi bu dosyalara okuyabilecek şekilde yerleştirilir. Zamanlayıcı GitHub Pages veya geçici Work makinesinde etkinleştirilmedi. Varsayılan `main` dalı değişmedi. GitHub Actions `schedule` çalışma dalının kendi başına etkinleşmesini sağlamaz.

[Gerçek kapasite koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46734817112), dört özgün konu için mevcut doğrulanmış Charon/Sulafat WAV dosyalarını kullanarak CPU'da dört ayrı video oluşturur ve video kimliğini teknik makbuzla bağlar. İlk hikâye işi mevcut `psutil` bağımlılığını kurmadığı için durdu. Hikâye işi bağımlılıkla tek başına yeniden çalıştırılır. Bu koşu yeni günlük kaynak araştırması, yeni seslendirme, otomatik nihai editoryal karar veya yayın kapasitesi ölçümü içermez. Teknik makbuzda hazır görünen bir dosya, tam yayın kalite kanıtı ve gerçek gönderi olmadan canlı sayılmaz.

İlk 20 hikâye dosyası ayrı CPU koşusunda yeniden ölçüldü. 10 Tarih ve 10 Güzellik kartı, 20 farklı SHA-256, 1080×1920. Kartların ölçülen render adımları toplamı 2,541 saniye duvar saati ve 2,544 CPU-saniye. Mevcut 15N kaynak kataloğundan üretildi. Yalnız bu ölçüm tam günlük yayın hedefini doğrulamaz. Yerel kuyruk deneyi 24 ayrı medya özetiyle 48 konumu SQLite'a kaydetti, ikinci süreçte sıfır yeni satır oluşturdu ve kapalı hedefler için Meta çağrısı yapmadı.

Yayın API yanıtındaki medya kimliği önce SQLite'a yazılır. Instagram'da doğru hesabın ilgili canlı medya listesi, Facebook hikâyesinde de doğru Sayfanın aktif hikâye kaydı kimliği doğrulamadan durum `published` olmaz. Bir sonraki süreç doğrulamayı aynı kimlikle sürdürür. Facebook Reels durum kontrolü korunur. Açık kullanıcı yetkisi vardır. İlk günlük otomatik üretim veya yayın saati, Meta erişimi, kalite kapıları ve kalıcı dağıtım doğrulanana kadar kesinleşmedi.

### Kapasite koşusunun sonucu

[Hikâyelerin ayrı GitHub koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46735829710/job/142963283953) mevcut ölçüm bağımlılığıyla 10 + 10 kartı başarıyla üretti. [Reels koşusunda](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46734817112) Charon ile Kültepe (63,77 sn) ve Ife (60,30 sn), Sulafat ile Fırça Kurutma (62,20 sn) ve Göz Makyajı Aplikatörü (61,47 sn) çıktı. Dört video da görsel tekrar ve planlı geçiş kapısında kaldı. Ayrıca Kültepe, Ife ve Göz Aplikatörü altyazı eşleme denetiminde kaldı. Bu koşuda **20/20 hikâye üretildi, 0/4 Reels tam teknik eşiği geçti**. Dört inceleme MP4'ü ve sahne kanıtları onarım için saklandı. Geçerli görsel ve sesleri yeniden üretmeden yalnız işaretlenen sahnelerle devam et. Model çağrısı, ücretli işlem ve yeni sosyal yayın yok.

SQLite testinde 48 teslimat tek kez kaydedildi. 290 çevrimdışı test geçti. `35e4358` için Graphify 0.9.121 code-only grafiği 173 dosya, 1.917 düğüm ve 6.268 kenarda doğrulandı. Beş gezinme sorusunda `o200k_base` ile tam okuma 25.691 token, grafik 2.754 token ve Git Grep 422 token kullandı. Grafik kaynak konumlarının 7/8'ini, Git Grep 8/8'ini buldu. Ölçüm araç yanıtı metni üzerindedir. İlk günlük otomatik üretim veya yayın saati henüz belirlenmedi.

## 2 Aralık · Medya, canlı makbuzlar ve zamanlayıcı

- Dört mevcut Reel ve 20 hikâyenin SHA-256 ile bağlı teknik makbuzları doğrulandı. `studio_capacity --repaired` 4/4 Reel ve 20/20 hikâye ile geçti. Ife Reels’inde yalnız s06, 811–1009. kare aralığı onarıldı. Diğer 1.611 kare ve AAC akışı aynı kaldı. 28/28 altyazı ölçüldü. En büyük fark yerelde 40 ms, GitHub CPU koşusunda 20 ms. [Ife onarımı](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46832912827) · [Kültepe](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46748552838) · [İki bakım Reels’i](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46749323291) · [20 hikâye](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46735829710)
- 3 Aralık taslağının dört WAV dosyası, senaryo ve ses özetleriyle eşleşti. Charon kayıtları 72,64 ve 63,37 sn. Sulafat kayıtları 64,36 ve 63,06 sn. Sulafat için WAV üzerinde sırasıyla 29 ve 30 altyazı zamanlandı. Cilt bariyeri taslağında ayrı dinleme penceresindeki ASR ve WAV sessizlik sınırı, tam geçişin “Kernaklar” olarak çözdüğü “Kaynaklar” sözcüğünü incelemek için kullanıldı. İki yeni Charon metninde sahne başlangıcı eşlemesi inceleme bekliyor. 3 Aralık dosyaları için son MP4 kalite ve canlı yayın makbuzu yok. [Dört WAV ve senaryo](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46751562719)
- Tarih hikâyesi Instagram `17980152515933865` ve Facebook `2228463348065747` kimlikleriyle canlı. Aynı medya yeniden gönderilmez. Reşit Taşı Facebook Reels `1193890696654818`, 10.12 TSİ’de `ready`, `scheduled` ve `published=false` döndü. `scheduled_posts` sorgusu Meta kod 12 verdi. Özgün yükleme kimliği korunur ve ikinci Facebook yayın isteği gönderilmez. [Tarih hikâye makbuzu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46813343368) · [Salt okunur Reels kontrolü](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46745590303/attempts/2)
- Instagram Reels pilot iş akışı varsayılan olarak salt okunur. Onaylı 15N.2 MP4 ve kapakları HTTPS üzerinden özetleriyle doğrular. Canlı çalışma için iki markada Meta çapraz paylaşım tercihinin doğrulanması ve kısa süreli bir defalık tetikleyici gerekir. Yeniden çalıştırma salt okunur. [Pilot iş akışı](.github/workflows/studio_first_instagram_reel.yml)
- systemd geçici Linux koşusunda 00.25 ve 00.26 TSİ’de iki kez çalıştı ve aynı SQLite dosyasını korudu. Kalıcı Linux ana makinesi, tam günlük paket üretimi ve 48 canlı teslimat bekliyor. Günlük otomatik yayın etkin değil. [systemd deneyi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46748553116)

## 3 Aralık · Uçtan uca günlük zincir

Önceki durumda parçalar ayrı ayrı doğrulanmıştı ancak birbirine bağlı değildi. Kuyruk boştu. `prepare` yalnız brif ve ses üretiyordu, render işi 3 Aralık'a sabitti, `edition.json` üreten kod yoktu, yeni medya Pages'e çıkmıyordu ve kuyruğa ekleme adımı çağrılmıyordu. Pilot kapısı, kuyruk dışındaki gerçek pilotları göremediği için otomatik hatları hiç açamıyordu. GitHub zamanlanmış olayları bu hesapta 10 dakika ile 2,5 saat gecikmeli geldi (11.19 saat testi 13.50'de çalıştı) ve eski sinyal 18 dakikadan geç her tik'i düşürüyordu.

Yeni akış (`studio_operation=prepare`, varsayılan olarak ertesi gün için):

1. `brief`: Daha önce yayımlanan baskıların `TOPICS.json` listesi dışlanır, `studio_next_brief` dört kaynaklı senaryo ve Charon/Sulafat kaydı hazırlar.
2. `reels` (konu başına) ve `stories`: `studio_edition_render` artık her tarih için çalışır. 3 Aralık konuları elle ayarlı planlarını korur, yeni konularda sahne başlıkları ve beş hikâye kartı anlatımdan türetilir.
3. `assemble`: `studio_edition_assemble` her Reel ve hikâye için 12 kalite kapısını hangi otomatik kontrole dayandığıyla (`basis`, `review: automated`) yazar. Bir markanın iki Reel'i ve 10 hikâyesinin tamamı geçmezse o marka paketlenmez. Medya `studio-edition-GÜN` GitHub Release'ine konur.
4. `pages`: Pilot arşivi ve son üç baskının medyası birlikte yayımlanır. Yeni her nesne HTTPS üzerinden SHA-256 ile doğrulanır.
5. Kuyruğa ekleme `studio_delivery.yml` içinde yapılır: her teslim koşusu başlarken bugünün ve yarının sürümünü (`editions.tar.gz`) indirip markayı kendi özel kuyruğuna (`queue/delivery-tarih.sqlite3`, `queue/delivery-bakim.sqlite3`) ekler; işlem tekrarlanabilir.

Teslim `studio_delivery.yml` adlı üst düzey iş akışında çalışır, çünkü yeniden kullanılan (reusable) iş akışlarındaki işler ortam gizlilerini (IG/FB kimlikleri ve anahtarları) boş alır. `studio_operation=tick` yalnız etkin teslim koşusu yoksa bu zinciri başlatır. Her marka için tek bir koşu 5,5 saat boyunca 45 saniyede bir kuyruğu okur ve zamanı gelen yuvaları yayımlar. Bitince `relay` bir sonraki koşuyu başlatır. Zamanlayıcının tik'leri yalnız kopan zinciri yeniden başlatır. Kuyruktaki `serve_lease` satırı aynı markada ikinci bir koşunun aynı anda dağıtım yapmasını engeller. `STUDIO_STOP=1` zinciri de durdurur.

Pilot kapısı: [config/studio_live_receipts.json](config/studio_live_receipts.json) içinde Actions'ta doğrulanmış gerçek yayınlar kayıtlıdır. Bir hat (marka, platform, Reels/Hikâye) burada veya kuyrukta yayımlanmış pilot kaydı varsa `STUDIO_AUTO_*` ile açılabilir. Şu an iki markada Instagram Reels ve Tarih Facebook Reels için gerçek yayın kaydı yoktur.

İlk kurulum: `initialize` bir kez çalıştırılır (iki marka kuyruğu oluşur).

### Otonom telafi ve bildirim (5 Aralık 2026)

- **Yedek konu:** Her marka için iki Reel konusuna ek bir yedek konu seçilir ve seslendirilir (önce dört ana kayıt, sonra yedekler; tarih yedeği Gemini kotası biterse yazgı male-04 ile kaydedilir). Bir ana Reel kalite kontrolünden geçemezse montaj aynı gün yedek Reel'i ve onun beş Story kartını o yuvaya koyar. Kullanılmayan yedek konu sonraki günlere kalır.
- **Kaçan paylaşım:** Hiç başlamamış ve penceresi geçmiş yuva kaybolmaz; aynı marka ve platformdaki diğer paylaşımlardan en az 20 dakika uzakta, aynı günün 23:30'una kadar ilk boş zamana taşınır (`rescheduled_after_missed_slot`). 23:30'dan sonra `slot_elapsed_no_time_left_today` ile düşer.
- **Rapor ve uyarı:** Her günlük üretimden sonra `report` işi yarının paketini ve bugünün yayın durumunu açık `studio-durum` konusuna yorum olarak yazar; GitHub bunu sahibine bildirir. Bir yayın koşusu hata verirse `studio_delivery.yml` aynı konuya uyarı yazar ve zinciri yeniden başlatır.
- **Kısmi gün:** Bir Reel geçemez ve yedek de yoksa, marka günü tamamen kaybetmez: geçen Reel ve onun beş Story kartı yayımlanır (`partial: true`), rapor bunu uyarı olarak gösterir. Önceki baskılarda başarısız olan konular sonraki seçimlerde sona alınır.
- **Onarım:** `studio_edition_repair.yml` (girdi: kaynak üretim koşusu, gün, yeniden render edilecek konular) başarısız Reel'leri güncel kodla yeniden üretir, baskıyı aynı kaynaklardan yeniden birleştirir ve sürümü/siteyi yeniler; paketlenmiş marka aynı baytlarla çıkar.
- **Sinematik tarih sahneleri (sahip onayı 7 Aralık 2026):** Tarih Reel'lerinde render öncesi ağlı bir adım (`scripts.studio_scene_media`) konunun Commons sorgularıyla açık lisanslı fotoğrafları bulur; adı sorguyla en az iki kelime eşleşmeyen (eşsesli) fotoğraflar elenir, benzerleri ayıklanır, son sahne çizim kalır. Çevrimdışı render her fotoğrafı makbuzundaki SHA-256 ile doğrular, ekranda "yazar · lisans · Wikimedia Commons" yazar, durağan fotoğraf hiç donuk kalmaz. Açıklama metni fotoğraflı Reel'lerde Commons lisansını belirtir; lisans/atıf eksik fotoğraf `rights` kapısını düşürür. Teslim kodlaması CRF 16 ve 11 Mbit/s üst sınırdır; 95 MB üstü Reel paketlenmez.
- **Sinematik v2 (8 Aralık 2026):** Fotoğraf sahneleri sahne planının "kamerasız" hareketini değil kendi çeşitli kamera hareketlerini kullanır; fotoğraflar 2560 px alınır ve 9:16 kareyi doldurur (bulanık zemin üstündeki küçük fotoğraf kullanılmaz); sorgu ve fotoğrafçı başına en çok iki/pay kadar fotoğraf; ana konuya ek açılar (kazı, ayrıntı, havadan, müze, kabartma, manzara). Fotoğraflarda film renk düzeltmesi, kenar kararması, hafif gren ve daha ince altyazı bandı vardır. Tempo için kancadan ve kapanıştan başka en uzun satırlar cümle/yan cümle sınırından ikiye bölünür (en çok 14 sahne); kayıtlı anlatım metni değişmez.
- **Çizimsiz Reel (sahip kararı 8 Aralık 2026):** İki markada da Reel sahnelerinin hepsi açık lisanslı fotoğraftır. Kaynaklar Wikimedia Commons ve Openverse'tür (yalnız ticari kullanım ve değişikliğe izin veren CC0, PDM, CC BY, CC BY-SA). Bakım konularının arama terimleri `data/beauty_visual_queries.json` içindedir. Fotoğraf yetmezse geniş fotoğrafların sol/sağ/ayrıntı kırpımları kullanılır; yine de her sahneye fotoğraf bulunamazsa o Reel üretilmez (yedek konu veya kısmi gün devreye girer).
- **Pixabay stok video (8 Aralık 2026):** `PIXABAY_API_KEY` ile Pixabay videoları (Pixabay İçerik Lisansı; ticari kullanım ve değişiklik serbest, yine de ekranda yaratıcı ve Pixabay yazılır) sahne görüntüsü olarak kullanılır. Bakımda önce Pixabay videoları, tarihte önce gerçek alanın Commons fotoğrafları gelir. Klipler 1080×1920, 30 fps, sessiz H.264'e çevrilir, 10 sn'ye kırpılır; dikey ≥1920 veya 4K yatay olmayan klip alınmaz (büyütme yok). Logo/marka/çıplaklık etiketli klipler atlanır. Tarihte stok klip "TEMSİLÎ STOK GÖRÜNTÜ" etiketiyle gösterilir.
- **Bakım yalnız Pixabay videosu (sahip kararı 9 Aralık 2026):** Açık fotoğraf arşivleri bakım Reel'lerine alakasız kişiler ve ürün logoları getirdiği için bakım sahneleri yalnız Pixabay stok videolarından gelir. Geniş 4K klipler iki farklı sahne verebilir (sol ve sağ kısım, mümkünse farklı anlar); bunlar asla yan yana gelmez. Yeterli klip yoksa o Reel üretilmez.
- **Uydu konum sahnesi (9 Aralık 2026):** Tarih Reel'lerinin 2. sahnesi, `data/topic_locations.json` içindeki koordinata NASA Blue Marble NG (Temmuz 2004, 500 m/piksel, kamu malı) üzerinde 3 kat yavaş iniştir; ortada konum halkası ve yer/yıl etiketi, altında "UYDU GÖRÜNTÜSÜ · NASA" yazar. Karo kenarına çok yakın yerlerde (ör. Vindolanda) sahne atlanır.
- **Özgün müzik ve ses tasarımı (9 Aralık 2026):** `scripts/cinematic_audio.py` marka başına özgün müzik (filtreli pad, yankı; tarihte derin davul, bakımda yumuşak tınılar) ve kesmelere "vuuş", açılışa darbe, kapanışa yükselen ses üretir; müzik anlatım altında kısılır.
- **Kendi kendini onarma (10 Aralık 2026):** Günlük üretimden sonra `retry` işi, tam paketlenemeyen markaların düşen Reel'lerini aynı gün bir kez `studio_edition_repair.yml` ile yeniden ürettirir (taze görüntü; ikinci denemede altyazı sınırı 350 yerine 400 ms). Onarım başka bir onarım başlatmaz; zaten geçmiş ve kuyruğa girmiş Reel'ler aynen korunur. Bakım Reel'leri 10 kayıtlı satırda kalır (sahne bölme yalnız tarihte).
- **Sinematik bakım (11 Aralık 2026):** Pixabay klipleri artık ham değil: bakım için yumuşak, sıcak ve parlak renk ayarı, hafif kenar karartma, sahne boyunca yavaş kamera yaklaşması (1,03 → 1,09) ve üst kadrajda gezinen pembe ışık sızıntısı. Tarihteki video klipler de fotoğraflarla aynı film ayarını alır. Altyazı bandı ve kesmeler değişmedi; kalite kapıları aynı.
- **Bakım klip yetersizliği (11 Aralık 2026):** Dar konularda (peeling, lazer) on sahne için yalnız 5-8 uygun klip bulunuyordu ve Reel düşüyordu. Artık her bakım konusu kendi aramalarından sonra genel cilt bakımı görüntüleriyle (`BEAUTY_FALLBACK`) tamamlanır ve Pixabay'den sahne sayısı + 6 yedek klip istenir.
- **Klip içi kesme (11 Aralık 2026):** Pixabay klipleri çoğu zaman kurgulanmış montaj; klip içindeki kesme Reel'de planlanmamış kesme sayılıyor ve kalite kontrolü düşürüyordu. İndirilen her klip son kontrolle aynı dedektörle (PySceneDetect, eşik 24) taranır, içinde kesme olan klip kullanılmaz. Klipler sorgulara pay edilir ve fotoğrafçı başına en fazla iki klip alınır.
- **Onarım sonrası yeniden alım + istatistik (12 Aralık 2026):** Aynı gün onarılan bir baskı yeniden kuyruğa alınırken, hikâye kartları farklı dağıldığı için alım tamamen reddediliyordu (onarılan lazer Reel'i hiç gitmedi). Artık bağlı slotlar asla değişmez, yalnız yeni olanlar (kurtarılan Reel) eklenir; aynı medya bir günde iki kez kuyruğa girmez. Teslim işi her çalıştığında `--insights` ile Reel'lerin 24-48 / 72-120 / 168-216 saat görüntülenme, erişim ve izlenme süresi anlık görüntülerini özel kuyruğa kaydeder.
- **Konu havuzu (15 Aralık 2026):** Metni hazır konular bitince sistem yalnız daha önce düşmüş konuları denedi ve 13 ile 15 Aralık için baskı çıkmadı. Kaynakları tek tek okunarak yeni konular eklendi: tarih için Nemrut Dağı, Hattuşa, Efes, Truva ve Kapadokya (UNESCO Dünya Mirası sayfaları); bakım için kuru cilt ve duş, kıvırcık saç, derin sivilce ve nemlendirici dokusu (AAD rehberleri). Hiçbir Reel geçmeyince de aynı gün tekrar artık çalışır (önceden yalnız birleştirme başarılıysa çalışıyordu).
- **Donuk klip (15 Aralık 2026):** Üç örnek kareye bakan canlılık kontrolü, ilk saniyelerinde duran bir klibi kaçırdı ve kıvırcık saç Reel'i iki kez donuk kare yüzünden düştü. Her klip artık son kontrolle aynı `freezedetect=n=-60dB:d=1` süzgecinden geçer; bir saniye bile duran klip kullanılmaz.
- **Konu havuzu 2 (16 Aralık 2026):** 17 Aralık tarih baskısı yine yalnız eski, düşmüş konularla kaldı. Kaynakları okunarak eklendi: Pamukkale-Hierapolis, Bergama ve Divriği Ulu Camii (UNESCO); sivilceyi kötüleştiren alışkanlıklar ve yirmili yaşlarda cilt bakımı (AAD).
- **Dopamin kurgusu (16 Aralık 2026, sahip isteği):** Açılış kancasında 0,5 sn'lik yakınlaşma (1,10 → 1), üstte videonun ne kadarının kaldığını gösteren dolum çubuğu, her altyazının 2 karelik "pop" girişi ve okunan kelimenin %10 büyüyüp marka rengine dönmesi; altyazı 44 → 48 px. Kesmeler ve altyazı bandı aynı yerde, kalite ölçümleri değişmedi.
