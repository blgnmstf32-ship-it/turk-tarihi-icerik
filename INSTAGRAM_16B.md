# 16B · Mevcut Instagram hesapları

29 Kasım 2026. Marka eşlemesi sahibi tarafından onaylandı. Bu aşama profillerdeki mevcut gönderilere ve takipçilere dokunmaz.

| Marka | Onaylı işaret | Hedef kullanıcı adı |
| --- | --- | --- |
| Tarihin Bilinmeyen Gerçekleri | Arşiv Kapısı | @tarihinbilinmeyengercekleri |
| Bir Damla Merak | Bakım Akışı | @birdamlamerak |

Profil fotoğrafları, profil adı ve biyografi 16B profil paketindedir. Instagram’da mevcut hesabı aç, **Profili düzenle** ekranında kullanıcı adını kopyala ve hedef adı aynı alanda kontrol et. Güzellik hesabı için bildirilen yazım Türkçe bir karakter içeriyor. Hesap eşlemesinde Instagram’ın gösterdiği değeri kullan. Uygulamanın verdiği müsaitlik sonucuna göre yalnız onaylı hedef adı kaydet. Profil adı, biyografi ve profil fotoğrafını aynı hesapta düzenle. [Meta · IGUser alanları](https://developers.facebook.com/docs/graph-api/reference/shadow-ig-user/)

## Meta ve GitHub bağlantısı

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

Açık arama hesapların yazımını ve hedef adların müsaitliğini doğrulamadı. Canlı Meta yetkilendirmesi, korumalı hesap ortamları ve iki bağlantı denetimi hesap sahibinin erişimini bekliyor. Gerçek yayın onay bekliyor.

## Facebook Sayfası olmadan bağlantı

Mevcut profesyonel Instagram hesapları için, yeni Meta uygulamasında **Instagram API with Unified Login** kullan. İki hesabın da sahibi telefonda erişimi olduğunu doğruladı. Bu yol Facebook Sayfası gerektirmez. Uygulama bir Meta işletme portföyüne ait olmalı ve mevcut Instagram hesapları Meta'nın izin ekranında ayrı ayrı seçilmelidir. Bu, yeni Instagram hesabı oluşturmaz. [Meta · Unified Login](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-unified-login)

- Meta Geliştirici Paneli → **Use cases → Instagram API → API setup with Unified login**. Uygulama sahipliğini doğru portföye bağla. Meta geliştirme modunda kendi profesyonel hesabını **Instagram Tester** olarak davet etme ve kabul sonrası test tokenı üretme yolunu belgeler. Açık yayın yetkisi gereken tam entegrasyonda HTTPS OAuth dönüş adresi, Meta yapılandırması ve gereken erişim incelemeleri tamamlanır. [Meta · kurulum ve test tokenı](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-unified-login/get-started)
- GitHub marka ortamında **IG_AUTH_MODE=unified** değişkenini ayarla. Meta işletme kimliği **IG_BUSINESS_ID**, mevcut profesyonel Instagram hesap kimliği **IG_USER_ID**, Meta'nın verdiği Business Integration System User erişim tokenı **IG_ACCESS_TOKEN** gizli değerleridir. **IG_EXPECTED_USERNAME** uygulamada doğrulanan mevcut kullanıcı adıdır. Unified Login, IG_PAGE_ID kullanmaz.
- **verify** kipinde sistem GET /me ile tokenın işletme portföyünü, GET /me/assigned_instagram_accounts ile bu uygulamaya atanmış Instagram hesap kimliği ve kullanıcı adını, son olarak hesabın yayın kota uç noktasını denetler. Facebook Sayfası yolu varsayılan olarak ayrı tutulur. Canlı yetkilendirme, işletme portföyü bağlantısı ve iki hesap için GET doğrulaması henüz yapılmadı. [Meta · hesap kimlikleri](https://developers.facebook.com/documentation/instagram-platform/instagram-api-with-unified-login/get-started#instagram-account-ids)
