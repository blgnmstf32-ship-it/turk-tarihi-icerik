# 15J · Yerel görsel öğrenme ve anlatı kanıtı

## REA-Video değerlendirmesi

28 Kasım 2026. İncelenen REA-Video 0.1.0 revizyonu `70a0d5ea314329a617d493ab5b4c9eddcdd1365c`. Kod lisansı Apache-2.0. Referans için sahiplik veya yerel inceleme izni gerekir. İnceleme izni ayrı model ağırlıklarına ya da videonun çekim, tasarım, müzik ve marka öğelerinin yeniden kullanımına izin vermez. [Sabit kaynak](https://github.com/JuneYaooo/rea-video/tree/70a0d5ea314329a617d493ab5b4c9eddcdd1365c) · [Lisans](https://github.com/JuneYaooo/rea-video/blob/70a0d5ea314329a617d493ab5b4c9eddcdd1365c/LICENSE)

| Alan | Doğrulama ve karar |
| --- | --- |
| Bağımlılıklar | Üst paketin bildirimi Python ≥3.10, NumPy, OpenCV headless, Pillow, PyYAML, videomd ve ONNX Runtime içerir. Seçili 15J yolu mevcut NumPy, OpenCV headless, FFmpeg ve FFprobe ile çalıştı. |
| İsteğe bağlı özellikler | OCR ve ASR ayrı paket/model kullanabilir. Varsayılan tam CLI ses ayırmada model indirebilir. VLM ve yeniden üretim yolu dış servis ya da ek yürütücülere bağlanabilir. 15J kapsamında bu yollar kapalıydı. |
| Codex | Eklenti bildirimi, Skill ve marketplace girişleri üst depoda var. CLI aracılığıyla kullanım belgeleniyor. Doğrulama kaynak ve CLI arayüzü kapsamındaydı. Etkileşimli eklenti kurulumu ve testi ertelendi. |
| Güvenlik | Ayrı checkout ve boş HOME kullanıldı. Python kaynakları Git blob özetleriyle doğrulandı. Linux seccomp filtresi ağ soketi açmayı ve göndermeyi engelledi. Yalnız özetleri eşleşen iki yerel MP4 okundu. Kurucular, ortam dosyaları, dış servis ve model indirme yolları kapsam dışındaydı. |
| Veri biçimi | VIDEO.md dosyalarının katmanlı kanıt yaklaşımı değerlendirildi. Projede ölçüm alanları izin listesine göre sınırlı JSON kullanılır. Ham rapor metni, yeniden üretim prompt'u, medya yolu ve üst araç çağrıları üretim rotasına aktarılmaz. |

[Üst bağımlılık bildirimi](https://github.com/JuneYaooo/rea-video/blob/70a0d5ea314329a617d493ab5b4c9eddcdd1365c/pyproject.toml) · [Codex ve CLI belgeleri](https://github.com/JuneYaooo/rea-video/blob/70a0d5ea314329a617d493ab5b4c9eddcdd1365c/docs/en/cli.md) · [VIDEO.md belirtimi](https://github.com/videomd/videomd)

## Çalıştırılan yol

Kendi 15I.3 önizlemelerinin her biri 1080×1920, 30 FPS, 600 kare. REA-Video'nun kesme tespiti, kare örnekleme, görüntü düzleminde hareket, ışıklılık, renk paleti, kadraj tahmini ve ilk plan hareket adayı modülleri yerel CPU'da çalıştırıldı. [Tam ölçümler](VISUAL_LEARNING_15J_EVIDENCE.json)

| Ölçüm | Kültepe · kullanıcı 5,5/10 | Aplikatör · kullanıcı 6/10 |
| --- | ---: | ---: |
| Gerçek CPU duvar süresi | 8,422 sn | 7,889 sn |
| Tespit edilen plan | 4 | 4 |
| Medyan / en uzun plan | 5,133 / 6,733 sn | 6,033 / 6,100 sn |
| Görüntü düzlemi hareket tahmini | 3 yaklaşma, 1 sabit | 4 sabit tahmini |
| İlk plandaki hareket adayı | 2 | 1 |
| Aynı konu veya kaynak üzerinde kalan süre | Aynı tablet 14,133 sn | Aynı stok kaynak 12,100 sn |
| Görsel karşılığı olan / kısmi / eksik cümle | 2 / 2 / 1 | 2 / 1 / 2 |

Kültepe'de gerçek eser görünürken el ölçeği, borcun kapandığını somutlaştıran kaynaklı satır ve iki katalog numarasının birlikte gösterimi eksik. Güzellikte gerçek veya izinli örnek göz çevresi etiketi ve el yıkama/temiz uç işlemi görünmüyor. Ayrı aplikatörler kişisel kullanım cümlesini destekliyor. Mikrop aktarımı mekanizması görselde açıklanmıyor.

Hareket tahmini görüntü düzlemine dayanır. Bilinen Blender animasyonlu güzellik planları görüntüdeki ağırlıklı harekete göre sabit sınıflandı. Işık ölçümleri özne/arka plan parlaklığını, kompozisyon ise tahmini odak bölgesini kapsar. Kamera ekipmanı, ışık kurulumu, gerçekçilik ve estetik puan için insan değerlendirmesi gerekir. Bu turdaki gerçek kapsam iki mevcut önizlemedir. İzinli profesyonel bir eser sağlandığında aynı yöntemle ölçümler karşılaştırılabilir.

## Güvenli kullanım ve bağlar

1. Sahip olunan veya analiz izni belgelenmiş yerel MP4'ü seç. CPU yolu en çok iki dakikalık, sabit kare hızlı bir bölüm için tasarlandı. Bu sınır mevcut üretim sürelerini değiştirmez.
2. İncelenen commit'i ayrı, temiz checkout olarak hazırla. `tools/rea_video_cpu_probe.py` dosyasını bu checkout ve mevcut Python/OpenCV bağımlılıklarıyla, anahtar içermeyen boş HOME ortamında çalıştır. Argümanlar sırasıyla MP4 yolu, beklenen SHA-256 ve yeni JSON yoludur. Ağ filtresi kurulamazsa analiz durur.
3. `python -m scripts.reference_learning --help` ile ham iz ve yerel izin belgesinden normalleştirilmiş JSON oluştur. Scene Director'a `--visual-reference` ile ver. Zamanlar, varlıklar ve yayın kararı korunur.
4. Onaylı kelime zamanlarından cümle sınırlarını çıkar. Her cümle için beklenen etiketleri ve gerçek karelerde görülen etiketleri ayrı kaydet. Video Kalite Laboratuvarındaki `narration_visual` aynı medya SHA-256 değerine bağlıdır. Gözlenmemiş aralık inceleme bekler. Altyazı tek başına görsel kanıt sayılmaz. Görsel etiket için cümlenin dörtte biri danışma eşiğidir. Yayın kapısı ve insan onayı aynıdır.
5. Genel Yayın Yönetmeni ve Skill Router yalnız ilgili uzmanlara mevcut teknik notları iletir. 40 ana uzman ve 175 Registry kaydı korundu. Bu örneklerde tarihte 14, güzellikte 16 role referans notu yönlendirildi. Model ve ücretli API çağrısı 0.
