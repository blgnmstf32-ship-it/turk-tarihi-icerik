# 15N.1 · Sinematik önizlemeler

29 Kasım 2026. `stage-15i-cinematic` dalında `c4620fb` üzerinden iki ayrı 20 saniyelik inceleme kopyası üretildi. Charon ve Sulafat'ın özgün AAC paketleri aynı zaman damgalarıyla kopyalandı. Son paketin oynatma süresi kapsayıcıda 20,000 saniye sınırına uyarlandı. Tam MP4'ler ve 20 hikâye korundu. İnsan onayı bekleniyor ve 16A beklemede. [Dosya ve ölçüm kanıtı](CINEMATIC_15N1_EVIDENCE.json)

## 15N neden Remotion, GSAP ve FFmpeg'e ağırlık verdi?

- Önceki üretim, iki markanın **10'ar sahnesini JPEG** olarak hazırladı. Mevcut güzellik şemaları da görüntü dosyası olarak geldi. Genel Yayın Yönetmeni'nin `cinematic_brief` kodu önce stok video, sonra görüntü varlığını değerlendiriyor. JPEG dalı varsa konunun alt sahne tarifine gelmeden Remotion'ı seçiyor. İki marka için yerel yeniden yürütme **20/20 Remotion birincil tercih** verdi. [15N varlık hazırlığı](scripts/daily_15n_render.py) · [Editoryal öncelik](scripts/reels_editorial.py)
- Scene Director JPEG açılışı için Depth Anything'i ancak ağırlık açıkça verilirse ve arşiv girişi tarih açılışı koşulunu sağlarsa seçebiliyor. 15N komutu model parametresini geçirmedi. Üç boyutlu tarif, konuya uygun tarif tanımı ve desteklenen sahne aralığı gerektiriyor. Tool Router'da Blender'ın mevcut günlük görevi güzellik ekibine bağlı. Tarih tapınağı 15N.1 için yerel ve açık bir önizleme adaptörüyle işlendi. [Scene Director](scripts/scene_director.py) · [Sahne hazırlığı](scripts/cinematic_visuals.py) · [Tool Router](scripts/tool_router.py)
- Remotion ortak kompozitör olarak kareleri ve altyazıyı çizdi. GSAP, bu kompozitördeki kamera eğrilerini işletti. FFmpeg kodlamayı, ses miksini ve son kontrolü yürüttü. GSAP'in burada görünmesi bağımsız bir hareketli görsel üretimi anlamına gelmez. 15N.1 yerel önizleme giriş yolu kaynağı sahneye göre seçiyor ve gerçek katman dosyalarını ayrı doğruluyor.

## Sahne kararları ve gerçek çıktı

| Motor veya kaynak | Plan | Gerçek çıktı |
| --- | --- | --- |
| Blender Cycles CPU | Ptolemaios döneminden esinlenen sütunlu iç mekân, keten giyimli dört figür, papirüs ve yanal ışık | 20 özgün PNG, 432×768, 6 FPS kaynak çekimi. 3,57 sn kadraja işlendi. Ekranda temsili canlandırma etiketi var. |
| Depth Anything V2 Small, Three.js | Gerçek Edfu sütun fotoğrafına bağıl derinlik ve hafif kamera hareketi | 16 bit derinlik PNG'si, 9.216 köşeli fotoğraf ağı, 37 gerçek 540×960 JPEG. Chromium SwiftShader işlemcide yazılım WebGL çalıştırdı. |
| Arşiv fotoğrafı ve FFmpeg | Reşit Taşı üst kenarının fiziksel kaybını görünür kılma | 115 karelik hareketli arşiv planı. Yazıtı yapay olarak tamamlama yapılmadı. |
| HyperFrames ve GSAP | Stok krem makrosu üzerinde SPF'nin anlamını yazıyla yerinde gösterme | 130 karelik 1080×1920 MP4. Gerçek stok görüntüsü oynadı. Güncellenen üst bilgi hareketi aynı kompozisyonda çizildi. |
| Pexels ve FFmpeg | Ellerde ürün dokusu, ardından açık havada yüz uygulaması | İki ayrı lisanslı stok çekim, dikey kadraj. Stok çekimlerin sesi kullanılmadı. |
| Blender Cycles CPU | Yumuşak ışıkta markasız örnek ambalaj ve okunur güneş koruyucu etiketi | 24 özgün PNG, 486×864, 6 FPS kaynak çekimi. Ekranda temsili ambalaj ibaresi var. |
| Wan 2.2 | Kısa temsili ek plan adayı | 15M'deki gerçek Wan çıktıları ve yayımlanmış erişim sınırları incelendi. 15N.1'de yeni GPU çalıştırması veya Wan ara klibi yok. |

Ptolemaios dönemi mimari referansı temsilin sınırıdır. Edfu çekimi kararname toplantısının gerçekleştiği yerin görüntüsü olarak sunulmaz. Tarihî cümledeki tarih, kararname ve kırık yazıt için British Museum ve Museum With No Frontiers kayıtları esas alındı. [British Museum sergi rehberi](https://www.britishmuseum.org/sites/default/files/2022-10/Hieroglyphs_unlocking_ancient_Egypt_large_print_guide_The_British_Museum.pdf) · [EA24 nesne kaydı](https://sharinghistory.museumwnf.org/database_item.php?id=object%3BAWE%3Buk%3B107%3Ben&sh=1) · [Mısır Eski Eserler Bakanlığı](https://egymonuments.gov.eg/en/monuments/temple-of-edfu/)

Stok krem makrosu dokuyu destekler. SPF ve geniş spektrum açıklaması FDA'ya ve markasız ambalaj çizimine bağlıdır. Kaynak dosyalar, kırpım ve lisanslar manifestte kayıtlıdır. [FDA SPF](https://www.fda.gov/about-fda/center-drug-evaluation-and-research-cder/sun-protection-factor-spf) · [FDA geniş spektrum](https://www.fda.gov/drugs/understanding-over-counter-medicines/sun-and-your-medicine) · [Görsel atıfları](data/daily_15n1_assets.json)

## Cümle ve görüntü eşlemesi

| Video ve aralık | Anlatım | Ekrandaki karşılığı |
| --- | --- | --- |
| Tarih · 0,00–2,77 | Üç yazı taşıyan nesne | İlk açılış, müzedeki gerçek yazıt yüzeyi |
| Tarih · 2,77–8,73 | MÖ 196, Ptolemaios dönemi, rahipler kararnamesi | Tarih bilgisi, papirüs taşıyan temsili figürler, kaynak mimarisi |
| Tarih · 8,73–11,40 | Üst hiyeroglif bölümü | Gerçek taşın korunmuş hiyeroglif yakın planı |
| Tarih · 11,40–15,23 | Bir bölüm eksik, taş bütün değil | Gerçek fotoğrafta kırık üst sınırın görünmesi |
| Tarih · 15,23–20,00 | Ortadaki demotik ve bunun Mısır diliyle ilişkisi | Gerçek orta yazı bandı. Dil açıklamasını anlatım ve mevcut altyazı verir. |
| Güzellik · 0,00–2,67 | SPF süre vermez | Korunan ürün açılışı ve aynı mesaj |
| Güzellik · 2,67–9,13 | ABD etiketi ve güneş yanığına karşı koruma düzeyi | Ürün dokusu, SPF'nin anlamı ve cilt teması |
| Güzellik · 9,13–16,27 | Işığa maruz kalma değişir. SPF'den saat hesabı çıkmaz. | Gerçek açık havada yüz uygulaması. Süre uyarısı anlatım ve altyazıda. |
| Güzellik · 16,27–20,00 | Geniş spektrum ibaresi | Markasız fiziksel görünümlü ambalaj üzerinde Broad Spectrum ve UVA + UVB |

Her kopya 20,000 saniyeye kesildi. Sınırı geçen son cümlenin devamı tam kayıt içinde duruyor. İlk 20 saniyedeki cümlelerin görüntü karşılığı incelendi. Tam videolardaki sonraki cümleler 15N.1 estetik kapsamına girmedi.

## REA-Video, Registry ve estetik

15J.2'deki REA-Video incelemelerinden belgeselde nesneyi açılışta tanıtma, iddiaya bağlı görsel kanıt, genel plandan dokuya geçiş ve yanal ışık uygulandı. Güzellikte ürün dokusundan gerçek cilde ve uygulamaya, ardından ambalajın okunur yakın planına geçildi. Referansların görüntüsü ve sesi kullanılmadı. `cinecode:motivated-light`, `openmontage-15f:evidence-insert`, `video-shotcraft:product-detail-hold` ve diğer seçilen kayıtlar kararlara bağlandı. Toplam 175 Registry kaydı ve 40 rol korundu. İki markanın 20'şer uzman bağlamı çevrimdışı hazırlandı. [Referans analizi](PRO_REFERENCE_15J2.md) · [Kullanılan beceri ve çıktı makbuzları](CINEMATIC_15N1_EVIDENCE.json)

| Önizleme | Teknik kontrol | Editoryal estetik değerlendirmesi |
| --- | --- | --- |
| Reşit Taşı | 600 kare, 1080×1920, 30 FPS. 0 siyah kare ve donma aralığı. En düşük görsel mesafe 21. 10/10 altyazı örneği tespit edildi. Ölçülen ses −16,54 LUFS ve −1,88 dBTP. | **7,0/10.** Taş, tapınak ve kırık yüzey arasında belirgin kadraj çeşitliliği var. Temsili figürler stilize, kırık taş fotoğrafında vitrin yansıması kalıyor. |
| Güneş Koruyucu Etiketi | 600 kare, 1080×1920, 30 FPS. 0 siyah kare ve donma aralığı. En düşük görsel mesafe 22. 9/9 altyazı örneği tespit edildi. Ölçülen ses −16,06 LUFS ve −1,93 dBTP. | **7,5/10.** Ürün dokusu ve gerçek cilt çekimleri sunum hissini azalttı. Örnek ambalaj sade, açık havadaki ışık stüdyo benzeri plandan daha sert. |

Teknik örneklemede yakın tekrar eşiği 6. Kayıpsız ana önizlemelerde tarih 306, güzellik 80 önceki görüntü karesi birebir aynı kaldı. Her iki ana önizlemede altyazı şeridi 600/600 karede birebir eşleşti. Telefon kopyaları yeniden kodlandı ve altyazılar tekrar örneklendi. 269 Python testi geçti.

REA-Video `70a0d5e` revizyonu iki son MP4'ü CPU'da yeniden ölçtü. Tarihte altı plan ve güzellikte altı aday saptandı. Güzellik kurgusunda beş plan var. İlave 8,80 sn adayı, 7,00–9,13 sn arasındaki el hareketinin içinden geldi. Estetik notlar editoryal inceleme, önceki 5,5 ve 4,5 notları kullanıcının değerlendirmesi. İki yeni kopya kullanıcının onayını bekliyor.

## Kota ve yeniden üretim

- Hugging Face'in ZeroGPU belgesinde kimliksiz kullanım için günde 2, ücretsiz hesap için 5 dakika listeleniyor. Wan 2.2 demo rotası GPU işi olarak kaldı. Bu oturumda GPU tahsisi alınmadı ve canlı hesap bakiyesi ölçülmedi. Mevcut 15M kayıtları karşılaştırma kaynağıdır. [ZeroGPU kotaları](https://huggingface.co/docs/hub/spaces-zerogpu#usage-tiers) · [Wan 2.2](https://github.com/Wan-Video/Wan2.2) · [15M sonuçları](AI_VIDEO_15M.md)
- Cloudflare Workers AI genel ücretsiz sınırı günde 10.000 nörondur. Proje yazılım sınırı 9.000. Uygun görsel modelinin ücretsiz erişimi ve kalan hesap kotası canlı olarak teyit edilmedi. Gemini 3 Pro Image fiyat tablosunda ücretsiz API katmanı görünmüyor. Bu sağlayıcılarla görsel çıkarımı yapılmadı. [Workers AI fiyat ve sınırlar](https://developers.cloudflare.com/workers-ai/platform/pricing/) · [Gemini fiyat tablosu](https://ai.google.dev/gemini-api/docs/pricing)
- Önizlemeler bu nedenle lisanslı hazır çekim, kaynak fotoğrafı ve yerel CPU renderıyla tamamlandı. Ücretli servis maliyeti 0 USD, GPU hesabı kullanımı 0 ve yeni ses isteği 0. Piper kullanılmadı.

Üretim kodu `scripts/preview_15n1/` altında. Linux'ta sabitlenmiş mevcut Blender, HyperFrames 0.9.90, Three.js 0.187.0, Chromium, ONNX Runtime ve FFmpeg bağımlılıkları kullanılır. Görselleri manifestteki dosya adlarıyla yerleştir ve SHA-256 değerlerini doğrula. Mevcut 15N MP4'leri `baseline/` girdisidir. Önce sahne katmanları hazırlanır, sonra 600 karelik önizleme komutu çalıştırılır.

```bash
blender -b -t 5 --python-exit-code 1 --python scripts/preview_15n1/blender_scene.py -- temple "$PWD/checks/temple-pass" --frames 20
blender -b -t 4 --python-exit-code 1 --python scripts/preview_15n1/blender_scene.py -- product "$PWD/checks/product-pass" --frames 24
python -m scripts.preview_15n1.archive_depth assets/edfu-columns.jpg checks/archive-mesh assets/depth-small.onnx \
  --source-sha256 f232294cb2eb066e33c502d2db0e99adaa67f672168de9cad462d40c8416140c
node scripts/preview_15n1/archive_mesh.mjs "$PILOT_NODE_MODULES" "$THREE_BUILD" "$PWD/checks/archive-mesh" 37

mkdir -p checks/hyper
cp assets/cream-macro.mp4 checks/hyper/macro.mp4
cp scripts/preview_15n1/label_macro.html checks/hyper/index.html
cp "$PILOT_NODE_MODULES/gsap/dist/gsap.min.js" checks/hyper/
"$PILOT_NODE_MODULES/.bin/hyperframes" render checks/hyper --no-browser-gpu \
  --workers=2 --fps=30 --quality=looks --output "$PWD/checks/hyper.mp4"

python -m scripts.preview_15n1.build tarih --baseline baseline --assets assets --generated checks --output deliverables
python -m scripts.preview_15n1.build bakim --baseline baseline --assets assets --generated checks --output deliverables
```

`HYPERFRAMES_BROWSER_PATH` yerel Chromium ikilisini, `PILOT_NODE_MODULES` kurulu HyperFrames ve Puppeteer dizinini, `THREE_BUILD` Three.js build dizinini gösterir. 6 FPS Blender kaynak kareleri teslimde FFmpeg ile 30 FPS'e dönüştürülür. 15N'nin seslendirme, günlük üretim ve yayın işleri bu önizleme akışından çağrılmaz.
