# 15J.1 · Yerel REA-Video ve VIDEO.md doğrulaması

29 Kasım 2026. `stage-15i-cinematic` dalında `9d5c9ca` ile eşleşen Graphify 0.9.121 code-only grafiği kullanıldı. `normalize_rea`, `review_visual_learning` ve üst deponun `cmd_videomd` girişleri Git Grep ile kontrol edildi. [Ölçüm ve doğrulama kanıtı](REA_VIDEOMD_15J1_EVIDENCE.json)

## Sürüm, lisans ve çalışma sınırı

REA-Video 0.1.0 `70a0d5ea314329a617d493ab5b4c9eddcdd1365c` kodu Apache-2.0 lisanslıdır. Lisans videoları, üçüncü taraf varlıkları ve model ağırlıklarını kapsamaz. Üst paket Python ≥3.10, NumPy, OpenCV headless, Pillow, PyYAML, videomd ve ONNX Runtime bildirir. Test edilen yol Python 3.12, FFmpeg/FFprobe 7.1.5 ve videomd 1.2.0 ile çalıştı. ONNX Runtime, OCR ve ASR paketleri bu deneyde gerekmedi. [Kaynak ve lisans](https://github.com/JuneYaooo/rea-video/tree/70a0d5ea314329a617d493ab5b4c9eddcdd1365c) · [Bağımlılık bildirimi](https://github.com/JuneYaooo/rea-video/blob/70a0d5ea314329a617d493ab5b4c9eddcdd1365c/pyproject.toml)

Codex eklenti bildirimi, yerel marketplace girişi ve beceri dizini kaynakta doğrulandı. Eklenti kurulumu ve etkileşimli Codex çalıştırması denenmedi. Yerel CLI kendi başına çalıştı. Üst kurucu, hook, üçüncü taraf CLI yönergeleri ve yeniden üretim komutları yürütülmedi. [Codex bildirimi](https://github.com/JuneYaooo/rea-video/blob/70a0d5ea314329a617d493ab5b4c9eddcdd1365c/.codex-plugin/plugin.json) · [Marketplace bildirimi](https://github.com/JuneYaooo/rea-video/blob/70a0d5ea314329a617d493ab5b4c9eddcdd1365c/.agents/plugins/marketplace.json)

İki mevcut MP4'ün tam SHA-256 özeti çalışma öncesi ve sonrası kontrol edildi. Ayrı çalışma dizini, anahtarsız boş HOME ve Python kaynakları için Git blob doğrulaması kullanıldı. Linux seccomp ağ soketlerini engelledi. YuNet'in ilk çalışmada başlattığı indirme denemesi ağ sınırında kaldı ve iki analiz de OpenCV Haar ile tamamlandı. Python yazma ve FFmpeg çıktı denetimleri video uzantılarını engelledi. Kareler, ses grafiği ve analiz için kısa ses örnekleri yerelde oluştu. Yeni video dosyası, model çağrısı ve ücretli API çağrısı sayısı sıfırdır.

Aynı sınırlar altında üst CLI'ın `decompose` ve `videomd --check` komutları doğrudan çalıştırıldı. `--no-vlm --no-whole --no-ocr --no-packaging --no-asr --no-speakers --no-survey --no-stems --no-moments --workers 1` kullanıldı. Tepe RAM tablodaki Python sürecine aittir.

## İki gerçek önizlemenin sonuçları

| Ölçüm | Kültepe kil tableti | Göz makyajı aplikatörü |
| --- | ---: | ---: |
| Süre, çözünürlük, kare sayısı | 20 sn, 1080×1920, 600 | 20 sn, 1080×1920, 600 |
| Yerel analiz duvar süresi | 20,471 sn | 22,635 sn |
| Tepe Python RAM | 330,223 MiB | 391,434 MiB |
| Tespit edilen plan başlangıçları | 0 / 4,400 / 7,400 / 14,133 sn | 0 / 1,833 / 7,833 / 13,933 sn |
| Medyan / en uzun plan | 5,133 / 6,733 sn | 6,033 / 6,100 sn |
| HSV doygunluğu, plan aralığı | 0,314–0,681 | 0,159–0,543 |
| Lab açıklığı, plan aralığı (0–100) | 18,476–29,450 | 22,634–44,482 |
| Aynı görsel konu veya kaynak | İlk üç planda aynı tablet, 14,133 sn | Ortadaki iki planda aynı stok kaynak, 12,100 sn |
| `videomd --check` | Geçti, çıkış 0 | Geçti, çıkış 0 |

**Ölçülen.** Plan sınırları önceki 15J ölçümüyle kare düzeyinde eşleşti. Güzellikte 7,833 sn’deki sınır bir sıçramalı kesme adayıdır. Kültepe’de seçilen odak bölgeleri orta eksene yakın ve arka plandan parlak. Güzellikte odak üstten alta ve tekrar ortaya kayıyor. İki orta planda odak arka plandan koyu. Önceki 15J kare örneklerinde benzer bitişik kare oranı Kültepe’de plan başına %0–1,52, güzellikte %15,43–58,76. Görsel kimlik tekrarı, 15J’nin sahne ve varlık kayıtlarıyla doğrulandı. Yakın kare benzerliği donma veya aynı kaynak kimliği kanıtı değildir. [Önceki kare ve varlık ölçümleri](VISUAL_LEARNING_15J_EVIDENCE.json) · [Motor ve kaynak makbuzları](CINEMATIC_15I3_EVIDENCE.json)

**Tahmin edilen.** Kültepe'de üç yaklaşma ve bir sabit plan, güzellikte dört sabit plan çıkarıldı. Güzellikte Blender animasyonlu açılış ve kapanışın sabit görünmesi, hareket tahmininin sınırını gösterdi. İki stok planın `cg_3d` etiketlenmesi ve Blender planlarının `code_render` etiketlenmesi mevcut motor kayıtlarıyla çelişiyor. Odak bölgesine dayanan kadraj, ışık yönü ve renk tonu sınıfları insan incelemesi için ipucudur. Miks içindeki müzik kaynağı ve efekt adayları da doğrulanmamış tahminlerdir.

**Doğrulanmayan.** Kamera/lens ve fiziksel ışık kurulumu, rengin Kelvin değeri, 3D gerçekçilik, özgün kaynak kimliği ve lisansı, otomatik estetik puan veya Türkçe anlatı ile görüntünün anlamsal eşleşmesi CPU deneyinden çıkarılamaz. Transkript, OCR, ASR, konuşmacı ayrımı, ses ayrıştırma ve VLM bu ayarlarda çalıştırılmadı. Kullanıcı estetik değerlendirmeleri 5,5/10 ve 6/10 olarak kayıtlıdır.

## VIDEO.md hangi bilgileri taşıdı?

Her pakette v1 kaynak kartı, 12 girişli dosya haritası, dört planlık zaman çizelgesi ve dört plan belgesi oluştu. Ritim ve ses alt belgeleri ile görsel kanıt kareleri oluştu. Makine okuması `videomd.read()` ile doğrulandı. Zaman çizelgesinin insan için gösterimi saniyenin onda birine yuvarlanır. Kesin plan sınırı için plan kaydındaki kare numarası kullanılır. Özet metnindeki `camera` ve ışık etiketleri sayısal özelliklerden türetilmiştir. `made~` ile `material~` üretim ve kaynak tahminidir.

Doğrulayıcı deneme kopyasında eksik zaman çizelgesini ve geçersiz v99 işaretini yakaladı. Kaynak kartına hatalı bir üretim iddiası yazıldığında paket geçerli kaldı. Yapısal uygunluk, içerik doğruluğu veya estetik onay vermez. Oluşan yeniden üretim önerileri ve servis komutları çalıştırılmadı. Proje kayıtları ham paket yerine ayıklanmış ölçüm kanıtını içerir. [VIDEO.md belirtimi](https://github.com/videomd/videomd) · [Üst paket yazıcısı](https://github.com/JuneYaooo/rea-video/blob/70a0d5ea314329a617d493ab5b4c9eddcdd1365c/rea_video/videomd.py)

258 Python testi geçti. 40 uzman, dört tarih destek görevi, 175 Registry kaydı ve mevcut günlük üretim bağımlılıkları korundu. Instagram otomatik paylaşımı kapalı.
