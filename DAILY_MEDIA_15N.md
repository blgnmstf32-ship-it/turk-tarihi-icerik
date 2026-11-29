# 15N · Bağımsız üretim, kalite ve maliyet

29 Kasım 2026. İki sesli MP4 ve 20 sessiz hikâye gerçekten üretildi. Teknik Reels geçişi **0/2**. Hikâye format ve bütünlük geçişi **20/20**. Estetik değerlendirme ve paylaşım için insan onayı bekleniyor. Gözlem bir üretim paketini kapsıyor.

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
| Azami altyazı farkı (ölçülenlerde) | 80,0 ms · 32/33 | 80,0 ms · 31/32 |
| Telefon ölçüm kapsamı | 33/33 | 31/32 |
| Algılanan planlı kesme | 9/9 | 9/9 |
| Teknik kalite | İnceleme gerekli | İnceleme gerekli |
| Editoryal plan endeksi | 100/100 | 100/100 |
| MP4 boyutu | 17,54 MiB | 86,66 MiB |

- **Reşit Taşı: Bir kararname nasıl okundu?**. Açılış nesneyi hemen gösteriyor. Yazıt yakın planları ve üç yazının karşılaştırması konuyu taşıyor. Kalenin bulunması ve başka yazıtlarla karşılaştırma sahnelerinde şemalar soyut kalıyor.
  Açık teknik bulgular: `subtitle_sync, frozen_frames`.
  Sahneler: s02, s10. Kapsam dışı 1536 görüntü karesi ve AAC sesi birebir aynı. Onarım durumu `original_retained`.
- **Güneş koruyucuda sayı, kapsam ve talimat**. Makro ürün açılışı ile veri şemalarının dilleri farklı. UVA/UVB ve 40/80 dakika ayrımları görünür. Ürün görüntüsü ağırlıkla açılışta kalıyor. Saat ve ambalaj şemalarının ağırlığı, reklam estetiğinin sınırı.
  Açık teknik bulgular: `visual_repeat, subtitle_sync, frozen_frames`.
  Sahneler: s02, s03, s04, s05, s06, s07, s09, s10. Kapsam dışı 287 görüntü karesi ve AAC sesi birebir aynı. Onarım durumu `art_repaired_technical_review_required`.

Analiz 15J.2 referanslarından ürünle açılış, müze nesnesine yakın plan, yumuşak ışık, tam ekran 9:16 kadraj ve anlatım kırılımlarına oturan kesmeleri uyguladı. Referans görüntüleri kullanılmadı. Final kare örnekleri, görsel kaynak tekrarları, renk ve hareket ölçümleri teknik rapora bağlandı. Editoryal plan endeksi insan estetik puanından ayrıdır. 40 uzman iki markaya 20'şer atanmış çevrimdışı roller ve 175 kayıt değişmeden kaldı.

İki filmde gerçek montaj Remotion, GSAP ve FFmpeg ile gerçekleştirildi. Faster Whisper Medium CPU ses eşleme, OpenCV ve PySceneDetect görüntü incelemesi, OpenTimelineIO zaman çizelgesi dışa aktarımı için çalıştı. Diğer motorlar bu pakette çalıştırılmış sayılmadı. Lisans ve doğruluk gereği müze yazıtlarında kayıtlı fotoğraf, sağlık etiketinde onaylı ürün temsili ve özgün şema kullanıldı. Bu koşuda doğrulanmış bir GPU oturumu, AI video üretimi veya GPU tüketimi yok. Model sunucusunun fiziksel kaynak kullanımı erişilebilir değildi.

## Kota ve maliyet

- Onaylı ücretsiz Gemini projesinde `gemini-3.8-flash-tts` ile 2 başarılı sentez. Toplam **3.929 token** (575 giriş, 3.354 çıkış). Yerel sınır 1 RPM, 12.000 giriş TPM, 8 RPD. Sağlayıcı tarafındaki proje kalanı doğrulanamadı.
- Cloudflare ücretsiz plan sorgusu HTTP 200. Projeye ait kalan nöron bakiyesi ölçülemedi. OpenRouter HTTP 200 ve sorgu anında 50 ücretsiz istek kalmıştı. İkisinde çıkarım çağrısı yok.
- Son üretim grubu 3 sağlayıcı üstveri isteği ve 2 gerçek ses çağrısı kullandı. İlk 15N erişim denemesinde ayrı 3 üstveri isteği daha vardı. Bu ölçümlerde ücretli API çağrısı ve ücretli GPU kullanımı **0**.
- Standart GitHub CPU yürütücüleri 4 mantıksal çekirdekti. Pimli Whisper çevrimdışı model dosyaları yürütücü başına yaklaşık 1,53 GB kapladı. Ölçülen günlük çıktı toplamı **105,31 MiB**. Aynı büyüklükte 30 paket yaklaşık **3,09 GiB** çıktı depolaması gerektirir.
- Doğrudan servis maliyeti bu koşuda **0 USD**. Aynı ücretsiz erişim koşullarıyla 30 paket için doğrudan servis tahmini 0 USD, 60 TTS isteği ve 117.870 token. Ücretsiz erişimin veya estetik geçiş oranının 30 gün süreceği doğrulanmadı. İş gücü ile uzun süreli arşiv maliyeti ölçülmedi. [GitHub Actions ücretlendirme](https://docs.github.com/en/billing/concepts/product-billing/github-actions) · [Gemini fiyatlandırma](https://ai.google.dev/gemini-api/docs/pricing)

## GitHub Actions kanıtı

[Onaylı sesler ve sağlayıcı erişimi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46208737478) · [İlk CPU renderı ve hikâyeler](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46224279483) · [Yedi hikâyeye sınırlı düzeltme](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46224614393) · [Görüntü ve ses kalite ölçümü](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46225076049)

GitHub'daki iki iş akışı seslendirme ve render adımlarını yürüttü. Render ve teknik ölçüm loopback ile sınırlı ağ ve temiz ortamda, sağlayıcı anahtarı olmadan çalıştı. Günlük takvim, main birleştirmesi ve otomatik sosyal medya paylaşımı açılmadı. Sinematik yorum ve nihai izleme onayı elle verilir.
