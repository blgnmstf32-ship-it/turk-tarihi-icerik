# 15N · Bağımsız üretim, kalite ve maliyet

29 Kasım 2026. İki sesli MP4 ve 20 sessiz hikâye gerçekten üretildi. Teknik Reels geçişi **0/2**. Hikâye format ve bütünlük geçişi **20/20**. Estetik değerlendirme ve paylaşım için insan onayı bekleniyor. Gözlem bir üretim paketini kapsıyor. Dosya sayısı ve kalite onayı ayrı raporlanır.

## Üretim ölçümleri

| Ölçüm | Reşit Taşı | Güneş koruyucu etiketi |
| --- | ---: | ---: |
| Anlatıcı ve MP4 süresi | Charon · 64,63 sn | Sulafat · 69,53 sn |
| 1080×1920, 30 FPS kare sayısı | 1939 | 2086 |
| Gerçek TTS isteği ve yanıt süresi | 1 · 15,44 sn | 1 · 17,78 sn |
| Remotion render süresi | 118,69 sn | 113,60 sn |
| Remotion CPU süresi | 174,06 CPU-sn | 133,08 CPU-sn |
| Remotion süreç ağacı tepe RSS | 3.976,8 MiB | 4.861,3 MiB |
| FFmpeg miks süresi | 2,67 sn | 2,51 sn |
| Azami altyazı farkı (ölçülenlerde) | 80,0 ms · 33/33 | 80,0 ms · 32/32 |
| Telefon ölçüm kapsamı | 33/33 | 32/32 |
| Algılanan planlı kesme | 9/9 | 9/9 |
| Teknik kalite | İnceleme gerekli | İnceleme gerekli |
| Editoryal plan endeksi | 100/100 | 100/100 |
| Kayıpsız ölçüm MP4 boyutu | 332,63 MiB | 139,06 MiB |
| Telefon inceleme kopyası | 13,77 MiB | 9,48 MiB |

- **Reşit Taşı: Bir kararname nasıl okundu?**. Açılış nesneyi hemen gösteriyor. Yazıt yakın planları ve üç yazının karşılaştırması konuyu taşıyor. Kalenin bulunması ve başka yazıtlarla karşılaştırma sahnelerinde şemalar soyut kalıyor.
  Açık teknik bulgular: `visual_repeat`.
  Sahneler: s02, s10. Kapsam dışı 1536 görüntü karesi ve AAC sesi birebir aynı. Onarım durumu `art_repaired_technical_review_required`. Yeni karelerin doğru aralığa yerleşimi birebir doğrulandı.
- **Güneş koruyucuda sayı, kapsam ve talimat**. Makro ürün açılışı ile veri şemalarının dilleri farklı. UVA/UVB ve 40/80 dakika ayrımları görünür. Ürün görüntüsü ağırlıkla açılışta kalıyor. Saat ve ambalaj şemalarının ağırlığı, reklam estetiğinin sınırı.
  Açık teknik bulgular: `visual_repeat, frozen_frames`.
  Sahneler: s02, s03, s04, s05, s06, s07, s09, s10. Kapsam dışı 287 görüntü karesi ve AAC sesi birebir aynı. Onarım durumu `art_repaired_technical_review_required`. Yeni karelerin doğru aralığa yerleşimi birebir doğrulandı.

Son düzeltmede her yeni parça hedef karelerine birebir yerleştirildi. Kapsam dışındaki kareler ve ses paketleri değişmedi. İndirme için H.264 High telefon kopyalarında 1080×1920 çözünürlük, 30 FPS, toplam kare sayısı ve AAC paket özeti doğrulandı. Teknik kalite ölçümleri Actions'taki kayıpsız MP4'lere aittir.

Analiz 15J.2 referanslarından ürünle açılış, müze nesnesine yakın plan, yumuşak ışık, tam ekran 9:16 kadraj ve anlatım kırılımlarına oturan kesmeleri uyguladı. Referans görüntüleri kullanılmadı. Final kare örnekleri, görsel kaynak tekrarları, renk ve hareket ölçümleri teknik rapora bağlandı. Editoryal plan endeksi insan estetik puanından ayrıdır. 40 uzman iki markaya 20'şer atanmış çevrimdışı roller ve 175 kayıt değişmeden kaldı.

İki filmde gerçek montaj Remotion, GSAP ve FFmpeg ile gerçekleştirildi. Faster Whisper Medium CPU ses eşleme, OpenCV ve PySceneDetect görüntü incelemesi, OpenTimelineIO zaman çizelgesi dışa aktarımı için çalıştı. Plan rotaları ve gerçekten çalıştırılan motorlar kanıt dosyasında ayrı kaydedildi. Lisans ve doğruluk gereği müze yazıtlarında kayıtlı fotoğraf, sağlık etiketinde onaylı ürün temsili ve özgün şema kullanıldı. Bu koşuda doğrulanmış bir GPU oturumu, AI video üretimi veya GPU tüketimi yok. [Görsel lisans ve atıfları](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/blob/d379459a06ba2f68d9baa2e92666cd39c394f01c/data/daily_15n_media.json) Model sunucusunun fiziksel kaynak kullanımı erişilebilir değildi.

## Kota ve maliyet

- Onaylı ücretsiz Gemini projesinde `gemini-3.8-flash-tts` ile 2 başarılı sentez. Toplam **3.929 token** (575 giriş, 3.354 çıkış). Yerel sınır 1 RPM, 12.000 giriş TPM, 8 RPD. Sağlayıcı tarafındaki proje kalanı doğrulanamadı.
- Cloudflare ücretsiz plan sorgusu HTTP 200. Projeye ait kalan nöron bakiyesi ölçülemedi. OpenRouter HTTP 200 ve sorgu anında 50 ücretsiz istek kalmıştı. İkisinde çıkarım çağrısı yok.
- Son üretim grubu 3 sağlayıcı üstveri isteği ve 2 gerçek ses çağrısı kullandı. İlk 15N erişim denemesinde ayrı 3 üstveri isteği daha vardı. Bu ölçümlerde ücretli API çağrısı ve ücretli GPU kullanımı **0**.
- Standart GitHub CPU yürütücüleri 4 mantıksal çekirdekti. Pimli Whisper çevrimdışı model dosyaları yürütücü başına yaklaşık 1,53 GB kapladı. Ölçülen günlük çıktı toplamı **472,80 MiB**. Aynı büyüklükte 30 paket yaklaşık **13,85 GiB** çıktı depolaması gerektirir.
- Ölçülen ilk seslendirme ve medya koşularında toplam **11,72 yürütücü dakikası** harcandı. Tekrarlı kalite ve onarımlar dâhil, kanıttaki tamamlanmış işler **55,17 yürütücü dakikası** tuttu. Paralel iş süreleri toplandığı için bu değerler geçen saat süresinden farklıdır.
- Doğrudan servis maliyeti bu koşuda **0 USD**. Aynı ücretsiz erişim koşullarıyla 30 paket için doğrudan servis tahmini 0 USD, 60 TTS isteği ve 117.870 token. Ücretsiz erişimin veya estetik geçiş oranının 30 gün süreceği doğrulanmadı. İş gücü ile uzun süreli arşiv maliyeti ölçülmedi. Hikâye renderı 2,143 sn ve 71,7 MiB tepe RSS, yedi hikâye onarımı 1,014 sn ve 69,7 MiB tepe RSS. [GitHub Actions ücretlendirme](https://docs.github.com/en/billing/concepts/product-billing/github-actions) · [Gemini fiyatlandırma](https://ai.google.dev/gemini-api/docs/pricing)

## GitHub Actions kanıtı

253 Python regresyon testi ve mevcut Actions denetimleri başarılı. 15N medya işi açık kalite bulguları nedeniyle başarısız durumuyla kapandı. [Regresyon](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46226264554)

[Onaylı sesler ve sağlayıcı erişimi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46208737478) · [İlk CPU renderı ve hikâyeler](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46224279483) · [Yedi hikâyeye sınırlı düzeltme](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46224614393) · [Görüntü ve ses kalite ölçümü](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46226264557)

GitHub'daki iki iş akışı seslendirme ve render adımlarını yürüttü. Render ve teknik ölçüm loopback ile sınırlı ağ ve temiz ortamda, sağlayıcı anahtarı olmadan çalıştı. Deneme iki bağlı Actions koşusuyla yürütüldü. Üretim takvimi ve otomatik paylaşım kapalı. Main dalında birleştirme yapılmadı. Sinematik yorum ve nihai izleme onayı elle verilir.
