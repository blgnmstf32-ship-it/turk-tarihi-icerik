# 15J.2 · İzinli profesyonel referans incelemesi

Graphify code-only başlangıç commit'i `c7471f3` ile eşleşti. Referans rotası ve kalite girişleri Git Grep ile doğrulandı. Mevcut REA ve VIDEO.md yolu korundu. İncelenen üç referans dosyası SHA-256 ile kayıt altında. [Kare ölçümleri ve izin kayıtları](PRO_REFERENCE_15J2.json)

| Referans | İzin ve kapsam | CPU analizi | Plan adayı / medyan |
| --- | --- | ---: | ---: |
| NASA Kennedy Space Center, Apollo 11 retrospektifi | ABD kamu malı kaydı, yerel inceleme | 8,823 sn | 25 / 3,667 sn |
| Amirreza Vanaiy, Radfar Beauty Clinic tanıtımı | Yükleyicinin CC BY beyanı, yerel inceleme | 10,818 sn | 16 / 1,802 sn |
| cottonbro studio, kumda kozmetik ürünü | Pexels lisansı, ışık ve odak için tek stok plan | 11,779 sn | 1 / 39,400 sn |

[NASA kaydı](https://commons.wikimedia.org/wiki/File:KSC-04-S-00294_(ksc_080504_apollo).webm) · [Tanıtım ve lisans kaydı](https://vimeo.com/1084068041) · [Ürün çekimi](https://www.pexels.com/video/a-cosmetic-product-on-the-sand-9748744/) · [Pexels lisansı](https://www.pexels.com/license/)

**Ölçülen.** Aday plan zamanları, yakın kare benzerliği, HSV doygunluğu, Lab açıklığı, odak bölgesinin kapladığı alan ve özne/arka plan gri düzeyleri ayrı kaydedildi. Belgeselin en uzun aday planı 13,417 sn. Tanıtımda 200 ms'nin altında dört aday parça bulundu. Bu sınırlar kurgu kararı vermeden önce kontrol edilmeli. Tanıtımın planları ürün dokusu, karışım, uygulama ve görünüm arasında değişiyor. Tek stok planda sıcak kum tonları, katmanlar ve odak değişimi ürün gruplarını ayırıyor.

**Tahmin edilen.** Belgeselde 17 çözülme, tanıtımda 14 düz kesme adayı tespit edildi. Tanıtımda görüntü düzleminde 11 yaklaşma tahmini var. El veya özne hareketi, kamera hareketi gibi sınıflanabilir. Ölçülen gri düzeyleri ışık ayrımını karşılaştırmaya yarar. Gerçek ışık düzeneği ve lens bilinmiyor.

**Anlatım ve görüntü.** Belgeselin İngilizce sesini çevrimdışı Whisper Tiny ile zamanlayıp karelerle karşılaştırdık. İlk ay adımı, ay yüzeyi görüntüleriyle; dönüş anlatımı, iniş ve karşılama arşiviyle destekleniyor. Alarm ve yakıt ayrıntılarının ekrandan kesin okunabildiği doğrulanmadı. Radfar tanıtımında ürün ve işlem sırası görüntüden takip ediliyor. Otomatik ses çözümlemesi güvenilir konuşma metni üretmedi. Tanıtımın cümle bazlı uyumu ve sessiz stok çekimin anlatı uyumu puanlanmadı.

**Üretim uygulaması.** Genel Yayın Yönetmeni, Skill Router ve Scene Director ortak metadata üzerinden her iddia için zamanında görsel kanıt, kaynak tekrarı, kadraj ve ritim denetimlerini alır. Video Kalite Laboratuvarı final medya SHA-256'sına bağlanan kaynak makbuzlarıyla aynı çekimin toplam ve en uzun bitişik kullanımını hesaplar. Önceki gerçek önizlemelerin makbuzları aynı NASA ya da kozmetik referansından bağımsız olarak Kültepe tabletinde 424 kareyi, güzellik stok çekiminde 363 kareyi buldu. Makbuzsuz aralık ayrı sayılır. Editoryal cümle denetimi ilk görsel desteğin geldiği kareyi ve yalnız cümlenin ikinci yarısında başlayan kanıtı gösterir. Mevcut destek eşiği ve insan onayı korunur.

Arşiv/tanıtım içeriği, ses, marka, kadraj veya kurgu dizisi yeniden üretilmedi. Kamuya açık tanıtım akışının video ve ses paketleri analiz için kodlama yapılmadan yerel kapsayıcıya alındı. REA analizi ağsız çalıştı. 34 hedefli test geçti. 40 uzman, 175 Registry kaydı ve kapalı Instagram ayarı korundu.
