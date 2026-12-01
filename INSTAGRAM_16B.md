# 16B · Mevcut Instagram hesapları

30 Kasım 2026. Marka eşlemesi hesap sahibi tarafından onaylandı. Tarih için yeni Facebook Sayfası ve Instagram hesabı kullanılıyor. Facebook'un Bağlı Hesaplar ekranı, Instagram hesabı yeniden adlandırılmadan önce bağlantıyı gösterdi. Hesap sahibi tarih profilini düzenlediğini ve aşağıdaki kullanıcı adını uyguladığını bildirdi.

| Marka | Onaylı işaret | Hedef kullanıcı adı |
| --- | --- | --- |
| Tarihin Bilinmeyen Gerçekleri | Arşiv Kapısı | @tarihinbilinmeyen_gercekleri |
| Bir Damla Merak | Bakım Akışı | @birdamlamerak.tr |

Facebook Sayfasının **Bağlı Hesaplar** ekranı Bir Damla Merak için `@birdamlamerak.tr` hesabını doğruladı. Profil adı, biyografi ve Bakım Akışı profil fotoğrafı 16B profil paketindedir. Instagram profilindeki uygulamaları aynı kullanıcı adıyla doğrula. [Meta · IGUser alanları](https://developers.facebook.com/docs/graph-api/reference/shadow-ig-user/)

## Meta ve GitHub bağlantısı

Tarih için Facebook Sayfası yolu canlı doğrulandı. `instagram-tarih` ortamı `stage-15i-cinematic` dalına sınırlı. `IG_AUTH_MODE=facebook_page`, `IG_EXPECTED_USERNAME=tarihinbilinmeyen_gercekleri` ve korumalı kimliklerle `verify` hesabın eşleştiğini ve 100 kullanılabilir yayın hakkı olduğunu gösterdi. Meta, Sayfa anahtarı için bitiş tarihi göstermedi. Veri erişim bitişi 28 Şubat 2027, 07.24 (Türkiye). [GitHub Actions doğrulaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46353331315)

1. Her mevcut Instagram hesabını Meta tarafında kendi Facebook Sayfasıyla eşleştir. Hikâyeler için profesyonel **İşletme** hesabı gerekir. Reels için uygun profesyonel hesap yeterlidir. Entegrasyon mevcut Meta Graph rotasını, Instagram API with Facebook Login ile kullanır. [Meta · Facebook Login](https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api)
2. Meta uygulamasında uygun erişim seviyesini doğrula. Yayın için instagram_basic, instagram_content_publish ve pages_read_engagement kapsamlarını ver. Kullanıcının Sayfalarını listelemek için pages_show_list gerekir. Gerekli olduğunda Meta uygulamanın erişim ve Sayfa yayınlama yetkilendirmesi adımlarını gösterir. [Meta · yayın izinleri](https://developers.facebook.com/documentation/instagram-platform/content-publishing) · [Meta · Sayfa tokenı ve hesap kimliği](https://www.postman.com/meta/instagram/http-request/23987686-78137ba3-2f22-4f9d-a67d-b594e7c1df01)
3. GitHub Settings → Environments altında **instagram-tarih** ve **instagram-bakim** ortamlarını oluştur. İzin verilen dağıtım dalını stage-15i-cinematic ile sınırla. Her ortama kendi Sayfa erişim tokenını **IG_ACCESS_TOKEN**, Sayfa ID’sini **IG_PAGE_ID**, bağlı Instagram ID’sini **IG_USER_ID** olarak Secret ekle. Token, şifre, uygulama sırrı ve doğrulama kodu yalnız sağlayıcının veya GitHub’ın korumalı ekranında kullanılır.
4. Ortam değişkenlerinde **IG_EXPECTED_USERNAME** için uygulamadan kopyaladığın mevcut kullanıcı adını yaz. İşletme türünü Meta’da doğruladıktan sonra **IG_ACCOUNT_TYPE=BUSINESS** tanımla. **IG_MEDIA_HOST** için sahibin kontrol ettiği herkese açık HTTPS medya alan adını seç. Dosyalar SHA-256 ile adlandırılır ve aynı adresteki baytlar değiştirilemez olmalıdır. Reels MP4, hikâye JPEG veya MP4 olarak işlenir. [Meta · medya biçimi](https://developers.facebook.com/documentation/instagram-platform/content-publishing)
5. **Instagram owner-approved Reels and Stories** iş akışını stage-15i-cinematic üzerinden **verify** ile her hesap için çalıştır. Bu işlem Facebook Sayfası bağlantısını, Instagram hesap kimliğini, mevcut veya hedef kullanıcı adını ve Meta’nın yayın kota bilgisini GET istekleriyle denetler. İşletme türü için ayrı Meta ekranı doğrulaması geçerlidir. Salt okunur bağlantı doğrulaması canlı yayın denemesinden önce yapılır.

## Onaylı medya işlemi

1. Kullanıcı belirli dosya ve açıklamaları onaylar. Girdi JSON dosyasında brand, ig_user_id, approved_by_owner: true, content_reviewed: true, geleceğe ait expires_at (UTC) ve items alanları bulunur. Her öğe kind, url, sha256 ve caption alanlarını taşır. Türler reel, story_image ve story_video. Hikâyenin caption alanı boş dizedir. Bir paket en çok bir Reels ve on hikâye alır. Dosyayı SHA-256 özetiyle approval/instagram/<brand>/<özet>.json yolunda tut. Bu aşamada canlı onay dosyası eklenmedi.
2. Kullanıcı hesabıyla **prepare** seçilir ve onay dosyasının SHA-256 özeti girilir. Aynı commit üzerinde iş akışı medya sunucusunu, dosya türünü ve SHA-256 özetini doğrular. Meta’da yayınlanmamış kapsayıcıları oluşturur ve koşu makbuzunu saklar.
3. Gerçek yayına izin verildiğinde **publish**, aynı SHA-256 özeti, başarılı prepare koşu ID’si ve **I_APPROVE_THIS_POST** ile başlatılır. Kaynak koşu, marka, hesap kimliği ve içerik özeti yeniden doğrulanır. PUBLISHED durumundaki kapsayıcı tekrar gönderilmez. Hata veya belirsizlikte aynı kapsayıcının durumunu sorgula. [Meta · kapsayıcı durumları](https://developers.facebook.com/documentation/instagram-platform/content-publishing)

İçerik takvimi bu iş akışını tetiklemez. Onaylı paketin işlenmesi otomatiktir. Mevcut medya yeniden render edilmez ve Instagram Insights ayrı kalır. [İş akışı](.github/workflows/instagram_publish_manual.yml) · [Python istemcisi](scripts/instagram_publish.py)

Bir Damla Merak için Graph API Explorer ve GitHub Actions `verify`, Facebook Sayfasının `birdamlamerak.tr` hesabına bağlı olduğunu doğruladı. `pages_show_list`, `pages_read_engagement` ve `instagram_basic` izinleri yalnız bu marka varlıklarıyla sınırlı. `instagram-bakim` ortamında Sayfa anahtarı `IG_ACCESS_TOKEN` olarak saklanıyor. Meta, `GET /{ig-user-id}/content_publishing_limit` isteği için `instagram_content_publish` izni istedi. Salt okunur `verify` hesap eşleşmesini raporladı ve kota için `available_api_posts: null`, `publishing_quota_status: permission_required` döndürdü. `prepare` ve `publish` için geçerli kota doğrulaması zorunlu. [GitHub Actions doğrulaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46461006258)

Graph API Explorer testinde `instagram_content_publish` ve sonradan onaylanan `ads_read` için `GET /me/permissions` durumu `granted` görüldü. Sayfa ve Instagram seçimi Bir Damla Merak ve `@birdamlamerak.tr` ile sınırlıydı. `GET /{ig-user-id}/content_publishing_limit?fields=quota_usage,config` yeni kullanıcı anahtarıyla yine `OAuthException` kod 10 döndürdü. `GET /me/accounts?fields=id,tasks` boş liste verdi. Meta, yayın kapsayıcısı oluşturmak için bağlı Sayfada `CREATE_CONTENT` veya `MANAGE` görevi ister. Önceki İstatistikler atamasıyla bu görev doğrulanamadı. Bu testlerde reklam raporu veya web olayı işlenmedi, yeni anahtar GitHub'a kaydedilmedi ve yayın yapılmadı. [Meta kota gereksinimleri](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit) · [Meta içerik görevleri](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/media)

## Bir Damla Merak · Canlı yayın kotası

1 Aralık 2026’da Meta Business Suite’te Sayfa sahibi oturumu doğrulandı. İşletme araçlarındaki kısmi erişimde yalnız Bir Damla Merak Facebook Sayfası için **İçerik** seçeneği açıldı. İstatistikler erişimi açık kaldı. Meta, bağlı `@birdamlamerak.tr` Instagram varlığında İçerik seçeneğini otomatik olarak açık ve düzenlenemez gösterdi. Instagram varlığına ayrı atama yapılmadı.

Graph API Explorer v27.0’da Bir Damla Merak uygulaması ve görevi alan Facebook kullanıcısının anahtarı kullanıldı. `GET /me/permissions` çıktısında `pages_show_list`, `pages_read_engagement`, `instagram_basic`, `instagram_content_publish` ve `ads_read` izinleri `granted` döndü. Sayfanın `instagram_business_account{id,username}` alanı hedef kullanıcı adını doğruladı. `GET /me/accounts?fields=id,tasks` boş liste döndürdü. Bu nedenle `CREATE_CONTENT` görev kodu API listesinden doğrulanamadı.

Bağlı Instagram Graph API hesap kimliğine `GET /{ig-user-id}/content_publishing_limit?fields=quota_usage,config` isteği başarıyla yanıtlandı.

| Alan | Meta yanıtı |
| --- | ---: |
| Kullanım (`quota_usage`) | 0 |
| Toplam kota (`quota_total`) | 100 |
| Kota penceresi (`quota_duration`) | 86.400 saniye (24 saat) |
| Kullanılabilir hak | 100 |

Aynı gün `stage-15i-cinematic` dalındaki `57c186d` commit’iyle tetiklenen `verify` / `bakim` koşusu mevcut korumalı `IG_ACCESS_TOKEN` ile `RuntimeError` verdi. Günlük Meta hata kodunu veya hatanın oluştuğu uç noktayı göstermedi. Explorer’daki kullanıcı anahtarı GitHub ortamına aktarılmadı. Meta, Facebook Login ile kota sorgusu için Facebook kullanıcı erişim anahtarı belgeler. Bu oturumda yalnız `GET` sorguları çalıştı. Gerçek yayın ve otomatik yayın kapalı. [GitHub Actions koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46515282122) · [Meta kota gereksinimleri](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit)

## Facebook Sayfası olmadan bağlantı

Mevcut profesyonel Instagram hesapları için, yeni Meta uygulamasında **Instagram API with Unified Login** kullan. İki hesabın da sahibi telefonda erişimi olduğunu doğruladı. Bu yol Facebook Sayfası gerektirmez. Uygulama bir Meta işletme portföyüne ait olmalı ve mevcut Instagram hesapları Meta'nın izin ekranında ayrı ayrı seçilmelidir. Bu, yeni Instagram hesabı oluşturmaz. [Meta · Unified Login](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-unified-login)

- Meta Geliştirici Paneli → **Use cases → Instagram API → API setup with Unified login**. Uygulama sahipliğini doğru portföye bağla. Meta geliştirme modunda kendi profesyonel hesabını **Instagram Tester** olarak davet etme ve kabul sonrası test tokenı üretme yolunu belgeler. Açık yayın yetkisi gereken tam entegrasyonda HTTPS OAuth dönüş adresi, Meta yapılandırması ve gereken erişim incelemeleri tamamlanır. [Meta · kurulum ve test tokenı](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-unified-login/get-started)
- GitHub marka ortamında **IG_AUTH_MODE=unified** değişkenini ayarla. Meta işletme kimliği **IG_BUSINESS_ID**, mevcut profesyonel Instagram hesap kimliği **IG_USER_ID**, Meta'nın verdiği Business Integration System User erişim tokenı **IG_ACCESS_TOKEN** gizli değerleridir. **IG_EXPECTED_USERNAME** uygulamada doğrulanan mevcut kullanıcı adıdır. Unified Login, IG_PAGE_ID kullanmaz.
- **verify** kipinde sistem GET /me ile tokenın işletme portföyünü, GET /me/assigned_instagram_accounts ile bu uygulamaya atanmış Instagram hesap kimliği ve kullanıcı adını, son olarak hesabın yayın kota uç noktasını denetler. Facebook Sayfası yolu varsayılan olarak ayrı tutulur. Unified Login yoluyla canlı yetkilendirme ve GET doğrulaması bekliyor. [Meta · hesap kimlikleri](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-unified-login/get-started#instagram-account-ids)

## 16B.1 · İlk yayın paketinin incelemesi

1 Aralık 2026. Girilen iki marka ve ilk yayın öğeleri aşağıda. Saatler Türkiye saatiyle ilk uygun onaylı gün önerisidir. Zamanlayıcı kurulmadı.

| Marka | İlk Reels | Ses | Önerilen Reels saati | Hikâyeler |
| --- | --- | --- | --- | --- |
| `@tarihinbilinmeyen_gercekleri` | Reşit Taşı | Charon | 20.30 | 10 kart, 11.30, 17.30 ve 20.32 başlangıçları |
| `@birdamlamerak.tr` | Güneş Koruyucu Etiketi | Sulafat | 19.30 | 10 kart, 10.30, 16.30 ve 19.32 başlangıçları |

İki telefon MP4'ü 15N.2 kanıtındaki SHA-256 ile eşleşti ve FFmpeg ile eksiksiz açıldı. Tarih 64,63 sn ve 33 altyazı örneği, güzellik 69,53 sn ve 32 örnek. Önceki onaylı hizalama kanıtı en çok sırasıyla 20 ve 80 ms sapma veriyor. Hikâyelerin 20 özgün PNG'si kaynak manifestiyle eşleşti. Instagram için aynı görüntülerden JPEG çıkarıldı. Kapaklar videoların ilk saniyesinden alındı. Yerel sertifika doğrulamalı HTTPS testinde iki MP4 ve 20 JPEG'in MIME ve SHA-256 kontrolleri geçti. Hatalı özet reddedildi.

Tarih metni British Museum'un EA24 nesne kaydına, güzellik metni FDA'nın ABD etiketi kılavuzuna dayanır. Güzellik açıklaması örnek etiketin ABD kapsamını açık tutar. Paket tam görsel atıf listesini içerir. Tarihteki CC BY-SA uyarlamaları için ilk yayından önce kaynak, lisans ve değişiklik bilgilerini izleyicinin erişebildiği bir yerde göster. [EA24 kaydı](https://sharinghistory.museumwnf.org/database_item.php?id=object%3BAWE%3Buk%3B107%3Ben&sh=1) · [FDA](https://www.fda.gov/drugs/understanding-over-counter-medicines/sunscreen-how-help-protect-your-skin-sun) · [CC BY-SA](https://creativecommons.org/licenses/by-sa/4.0/) · [Pexels lisansı](https://www.pexels.com/license/)

GitHub'da `verify` / `tarih` hedef hesabı ve kotayı doğruladı. `verify` / `bakim` ilk Sayfa sorgusunda HTTP 401, 190/467 vererek mevcut ortam anahtarının artık geçersiz olduğunu gösterdi. Kullanıcı, Bir Damla Merak uygulamasının başarılı Facebook User anahtarını ayrı `IG_FACEBOOK_USER_TOKEN` ortam Secret'ına eklediğinde uygulama bu anahtarı Graph v27.0 ile kullanır. Önce Meta Access Token Debugger'da türü, uygulaması, izinleri, geçerlilik ve veri erişim bitişi görülmelidir. Gerçek anahtar değerini kayıtlarda kullanma. [Tarih koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46520765841) · [Bakım koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46520741209) · [Meta kullanıcı anahtarı belgesi](https://developers.facebook.com/documentation/instagram-platform/instagram-graph-api/reference/ig-user/content_publishing_limit)

İki ortamda `IG_MEDIA_HOST` ve `IG_ACCOUNT_TYPE` tanımlı değildi. Gerçek aktarım adresleri sağlandığında her dosyayı özgün özetiyle ve yönlendirme olmadan HTTPS üzerinden doğrula. İşletme tipi ve kullanıcı yayın onayı tamamlanana kadar onay JSON'u oluşturma ve `prepare` veya `publish` çalıştırma. Reels kapak JPEG'leri inceleme paketinde bulunur. Mevcut API istemcisi ayrı kapak URL'sini iletmediği için seçilen kapak, gerçek gönderim öncesinde uygulamada seçilmeli veya ayrıca onaylı API girdisine bağlanmalıdır.

## 16B Final güncellemesi

[16B Final günlük takvimi ve Facebook yayın yolu](MEDIA_STUDIO_16B_FINAL.md), bu belgedeki önceki saat önerilerinin yerini alır. Mevcut manuel akış kullanılabilir. Ayrı otomatik yol canlı hesap ve içerik kontrolü, doğrulanmış pilot medya kimliği ve marka/platform anahtarları gerektirir. 16B.1 canlı kanıtları tarihsel kayıt olarak korunur.

Bir Damla Merak `verify/bakim` artık geçerli uzun süreli User anahtarıyla geçiyor ve kullanım 0/100. Tarih anahtarı değişmedi. Üretim ve pilot için doğrulama kapıları ile güncel HTTPS medya ve token takip kaydı [16B Final belgesindedir](MEDIA_STUDIO_16B_FINAL.md#token-takibi-ve-https-pilotu).

### 1 Aralık · İlk Instagram hikâye pilotu

İki İşletme hesabı üzerinden özgün paketteki ilk hikâyenin JPEG ve SHA-256 özeti yeniden kullanılıyor. Bir Damla Merak 19.30, Tarihin Bilinmeyen Gerçekleri 22.00 TSİ. Instagram hikâyelerinin gerçek medya kimliği ancak ilgili hesabın canlı hikâye listesinde bulununca kesinleşir. [Pilot iş akışı](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46687852426) · [Güncel pilot tablosu](MEDIA_STUDIO_16B_FINAL.md#16b-final--1-aralık-canlı-pilotu)

### 16B Final · Tarih hikâyesi erişim kesintisi

1 Aralık 2026 21.57 TSİ. Tarih Instagram hikâyesi Facebook Sayfa bağlantı sorgusunda Meta HTTP 400 / kod 200 aldı. Kapsayıcı ve gönderi oluşturulmadı. İki markanın 23.13 tanısında Meta belirteç incelemesi v25/v27 için 200/5258005 döndürdü. Korunan anahtar değerleri değişmedi. [Canlı teşhis ve kurtarma](MEDIA_STUDIO_16B_FINAL.md#16b-final--1-aralık-otonom-devreye-alma)
