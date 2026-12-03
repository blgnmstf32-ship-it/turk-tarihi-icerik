# Codex proje talimatları: Tarihin Bilinmeyen Gerçekleri

Bu proje Türk ve dünya tarihini kapsayan kaynaklı Türkçe Instagram Reels taslakları üretir. `config/agents.json` içindeki ilk **20 uzman rolünü aynen koru**; sonlarına 4 Three.js görev modülü eklenmiştir. Bunlar tek ücretsiz yürütmede çalışan iş modülleridir; bağımsız LLM ajanı olduklarını iddia etme. 3D LLM çağrısı varsayılan olarak kapalıdır.

## Kodda gezinme

- Bu devir belgesi, `AGENTS.md` ve görev için gerekli proje kayıtlarından sonra, uygulama kaynaklarını geniş kapsamda açmadan önce tam Git commit'i ile eşleşen Graphify grafiğini sorgula. Grafik doğrulamasını `python graphify_project.py verify --out GRAFIK_DIZINI`, kapsamlı sorguyu `python graphify_project.py query --out GRAFIK_DIZINI --question "ilgili modül ve simgeler"` ile yap.
- Bilinen simge, dosya veya ayar için önce hedefli `git grep` kullan. Geniş mimari sorularında Graphify ile başla. `EXTRACTED` ile `INFERRED` bağları ayır ve kritik sonucu ilgili kaynak satırından doğrula. Grafik eksikse, eşleşmiyorsa veya sonuç kesildiyse hedefli `git grep` ve dar kapsamlı kaynak okuması kullan.
- Grafiği yalnız yerel yapısal kod modunda üret. Kaynakları, grafiği ve sorguları üçüncü taraf model hizmetine gönderme. Otomatik hook, MCP ya da oturum kaydı açma.

## Sırasıyla uygula
1. Önce resmî veya akademik kaynakları bul; kaynağı açmadan yeni bir iddiayı doğrulanmış olarak işaretleme.
2. `data/topics.json` içine konuyu, üç somut olguyu, kronolojiyi, dönemi ve kaynak URL'lerini ekle.
3. Büyük iddialar, tartışmalı tarihler, tartışmalı etnik tanımlar, tarihî alıntılar ve nedensellik için ek kaynak iste/araştır.
4. Sahte alıntı, uydurma savaş diyalogu, çarpıtılmış tarihî fotoğraf, telif ihlali ve sahte kronoloji üretme.
5. `python -m scripts.run --topic KONU-ID --out output/...` ile taslak üret.
6. `python -m unittest discover -s tests -v` çalıştır.
7. Üretim için **0 ücretli API hedefi** koru; ücretli API çağrılarını kullanıcı onayı olmadan etkinleştirme.
8. Instagram'da yayın yapma; insan onayı, Meta uygulaması, token ve doğrulanmış kamuya açık medya URL'si olmadan yayın kapısını açma.
9. Savaş konularında `scripts/three_scene.py` ile kuşbakışı Three.js savaş haritası; şehir/fetih konularında şehir uçuşu veya kuşatma sahnesi planla. Ana Remotion + FFmpeg montajı aynı kalır.
10. 3D sahneleri kısa tut (sahne başı yaklaşık 7–9 saniye, video başına en çok 3). Temsili canlandırma olarak etiketle; taktik ayrıntıyı kaynak olmadan kesin tarihî gerçek gibi gösterme.
11. 3D WebGL renderı hata verirse aynı Remotion kurgusunu 3D kapalı yeniden üret ve `three_d` raporunda `fallback_2d_after_3d_failure` olarak kaydet.
12. Ücretsiz prosedürel Three.js/React Three Fiber kullan. Blender isteğe bağlıdır; zorunlu bağımlılık yapma. Ücretli 3D üretim servislerini açma.

## Üslup
Doğru, tarafsız, merak uyandırıcı, özlü. Kökenleri, dönemleri, devletleri ve bireyleri birbirine karıştırma. Tarihî yeniden canlandırmaları açıkça etiketle. Her gönderide kaynakları sakla ve uygun yerde paylaş.

## Maliyet
Çoklu uzman görevini mümkün olduğunca aynı yürütmede işle. Ödeme gerektiren modeller ve paralel subagent'lar yalnızca ölçülmüş iyileştirme ve önceden belirlenmiş bütçeyle açılsın.

## MUTLAK VİDEO KALİTE KAPISI (öncelikli)

- Sessiz yazı slaytlarını bitmiş Reels olarak sunma. Önizlemeyi asla `reel.mp4` veya `ready` olarak etiketleme.
- Varsayılan taslak 60–75 saniye, 9:16, 1080×1920 ve 30 fps olmalı; Remotion sahne/altyazı hareketini, FFmpeg konuşma ve ses miksajını üretmeli.
- En az 10 ayrı sahne ve her cümleyle ilgisi bulunan görsel gerekir. Mümkünse doğrulanmış açık lisanslı tarihî fotoğraf, eser, alan, harita veya arşiv görseli kullan; canlandırmaları gerçek arşiv görüntüsü gibi gösterme.
- Altyazı konuşmaya zamanlanmalı ve kelime/ifade vurgusuyla hareket etmelidir. Anlatı Türkçe, coşkulu ama ölçülü belgesel tonunda olmalıdır.
- Türkçe belgesel anlatıcısı Gemini Charon'dur. Proje sahibi 3 Aralık 2026'da tarih markası için yedek anlatıcı olarak yazgı-tts-1 `male-04` sesini onayladı (Apache-2.0); yalnız Charon kaydı alınamadığında kullanılır. Telaffuz ve doğallık için insan incelemesi gerekir.
- Gerçek kaynak doğrulaması yapılmadan savaş sayıları, komutan alıntıları ve kesin taktik iddiaları ekleme.
- Ücretli video/ses modeli gerekiyorsa kullanıcı izni olmadan çağrı yapma.
- `python -m scripts.release_check ...` teknik kontrolleri ve ardından insan görsel/ses kalitesi onayını gerektir.

## Varsayılan belgesel video biçimi
- Varsayılan 1080×1920, 30 fps; 60–75 saniye ve 10–12 ayrı sahnedir.
- Charon yeni kayıtları için faturalandırmasız Free Tier onayı gerekir. Kota veya hata durumunda üretimi durdur ve raporla.
- Wikimedia Commons görsellerinde lisans adı, kaynak sayfası ve atıf korunur; 10 uygun fotoğraf bulunmazsa yerel temsili görseller kullanılır ve gerçek tarihî fotoğraf diye sunulmaz.
- faster-whisper ve PySceneDetect isteğe bağlı, yerel QA kontrolleridir; varsayılan olarak kapalıdır ve model dosyalarını ağdan indirmez.
- Yerel Task Observer JSONL dosyalarına gizli bilgileri ayıklayarak hata/geri bildirim yazar. Instagram Insights gelecekteki salt-okunur iskelettir; yayınlama uç noktası yoktur.

## v0.7 belgesel video biçimi
- Varsayılan üretim: `python -m scripts.auto_produce --topic antikythera-disli --out output/auto`.
- İlk 20 görev modülü korunur; 3D Sahne Planlayıcı, 3D Animasyon Ajanı, 3D Render Ajanı ve 3D Kalite Kontrol Ajanı görevleri sona eklenmiştir. Toplam 24 iş modülü aynı ücretsiz üretim hattında çalışır; dört 3D görevi ek LLM çağrısı başlatmaz.
- `visual_mode: battle_map` savaş başlığında; `visual_mode: siege_city` fetih/şehir başlığında 1–2 kısa prosedürel Three.js sahnesini etkinleştirir. Belirtilmemiş konular için yerel anahtar kelime sınıflandırması vardır.
- Three.js sahneleri `@remotion/three` ile ana Remotion zaman çizelgesine eklenir; Chromium WebGL renderı `--gl=angle` kullanır. Blender bulunmadan da üretim çalışmalıdır.
- 3D render başarısızlığında ana 2D Remotion/FFmpeg akışı yeniden denenir; plan `3D_SCENE_PLAN.json`, sonuç `AUTO_REPORT.json` içine yazılır. Üretilen sahneler temsili canlandırmadır ve insan incelemesi ister.
- Kurgu Remotion ile 30 fps dikey kompozisyon, yavaş sinematik kamera hareketi, sahne geçişleri ve kelime/ifade vurgulu hareketli altyazı üretir; FFmpeg anlatım, müzik ve son H.264/AAC MP4 karışımını yapar.
- En az 10 ayrı görsel sahne kullan. Öncelik, Wikimedia Commons üzerinden lisans/atıf verisi doğrulanmış kamu malı veya ticari kullanıma açık tarihî eser, arkeolojik alan, nesne, harita ve arşiv görüntüleridir. Dosya başına yazar, lisans ve kaynak sayfası `MEDIA_ATTRIBUTION.md` içine yazılır. Gerçek fotoğraf olmayan canlandırmaları görsel üzerinde **TEMSİLÎ CANLANDIRMA** olarak belirt; görseli arşiv fotoğrafı diye sunma.
- Konuşma yönü: doğal Türkçe belgesel anlatıcısı; merak uyandıran sakin giriş, olgular net ve ölçülü, dönüm noktalarında canlı vurgu, kısa anlamlı duraklar. Bağırma, düz okuma ve habersiz ses efekti yapma.
- Kullanıcının onayladığı Charon kaydını yalnız senaryo ve WAV doğrulaması eşleşince yeniden kullan. Konuşmayı hızlandırıp/yavaşlatarak süreye zorlama.
- `scripts/instagram_publish.py` yalnızca açık insan onayı ve manuel çağrıyla çalıştırılabilir. GitHub `instagram-production` environment kurulu olmadan devreye almayın.
- Ücretli API ve ücretli görsel/ses servislerini kullanıcı izni olmadan etkinleştirme. Wikimedia Commons sorguları ücretsiz ve anahtarsız medya aramasıdır; dış LLM anahtarı yoksa hiçbir LLM çağrısı yapma.
- İnsan onayı, kaynak/lisans kontrolü ve ses/görüntü dinlemesi tamamlanmadan taslağı yayına hazır sayma. Instagram otomatik yayınını açma.

## Tarihin Bilinmeyen Gerçekleri

- Altı yayın kategorisi az bilinen gerçekler, gizemler, kayıp şehirler ve antik yapılar, arkeolojik keşifler, unutulmuş savaşlar ve hükümdarlar, Türk ve dünya tarihinden sıra dışı hikâyelerdir.
- `data/editorial_ideas.json` ilk 10 fikri tutar. `data/topics.json` içindeki kaynaklı ve anlatımı hazırlanmış adaylar varsayılan seçime girer. Eski Türk tarihi arşivi açık kimlikle kullanılabilir.
- İlk üç saniyede açık bir merak sorusu veya görsel ipucu ver. Olguyu, varsayımı ve efsaneyi anlaşılır dilde ayır. Yeni iddia eklemeden önce kaynağın kendisini aç. Başlık, DOI ve model çıktısı kaynak doğrulamasının yerine geçmez.
- `scripts.editorial_research` Google Trends, kamuya açık YouTube akışları, erişilebilen sayaçlar ve Crossref araştırma ipuçlarına bakar. Erişilemeyen rakip paylaşım, yorum veya diğer sayaçları uydurma. Sayaç tarihini ve platformu koru.
- `scripts.editorial_board` haftalık karar raporunu üretir. Konu Avcısı, İçerik Stratejisti ve Tarih Doğruluk Denetçisi ayrı LLM istemleriyle birbirinin önerisini değerlendirir. AI Genel Yayın Yönetmeni gerekçeli karar ve karşı görüşü yazar. Yapılandırma yoksa rapor kurallı ön değerlendirmeyi açıkça etiketler.
- Ücretsiz LLM için `ENABLE_FREE_LLM=1`, `OPENROUTER_API_KEY` ve `editorial_intelligence.free_llm_enabled` gerekir. Rota yalnızca sabit ücretsiz `:free` sürümleri ve `openrouter/free`. Ücretli yedek yoktur. `ENABLE_20_LLM_AGENTS=1` yerelde seçici uzman modunu açar. Yönetmen konu başına en fazla iki uzman görevlendirir ve görüşlerini karşılaştırır. Editoryal ve uzman çağrıları aynı kota sayacını ve önbelleği kullanır. Dört 3D görevi deterministik kalır.
- Yeni fikirlerin kaynak ve anlatım incelemesini tamamla, sonra render kataloğuna ekle. Anadolu, Türk ve dünya tarihi arasında konu çeşitliliğini izle.
- Rapor her fikir için görsel, Charon seslendirmesi, kurgu, süre ve doğrudan servis maliyeti tahmini verir. 0 TL tahmini iş gücü ve donanımı kapsamaz.
- Insights salt okunur ve isteğe bağlıdır. Tarih ve kategori bağlamını koruyarak veriyi `data/performance.jsonl` dosyasına kaydet. Ayrı Instagram yayın onayı ve ücretli hizmet onayı zorunludur.

## Canlı çağrı ve uçtan uca doğrulama

- OpenRouter için anahtarı ortam veya GitHub Actions secret üzerinden al. Yalnız sabit ücretsiz sürümler veya `openrouter/free` rotası kullan ve fiyatı sıfırla sınırla. `--require-llm` ile gerçek dört görüşün tamamlandığını doğrula. Çalışmayan bir görüşü başarılı sayma.
- Gemini TTS yalnız `--voice-provider gemini_tts --confirm-gemini-free-project` ile ve faturalandırma bağlanmamış projeye ait `GEMINI_API_KEY` sağlandığında çalışır. Tek konuşma çıktısı al, hızı ve durakları modele bırak, altyazıyı yerelde konuşmaya eşle. Kota veya hata durumunda dur. Ücretli veya otomatik sağlayıcı geçişi ekleme.
- `python -m scripts.verify_production --out ...` araştırma, editoryal görüş, konu seçimi, kaynaklı senaryo, ses, görseller, montaj ve son MP4 aşamalarını ayrı denetler. Konuşma denetimi son MP4 sesinden yapılır. GitHub'da çalışan sürümü ancak uzak commit ve Actions sonucu doğrulandıktan sonra bildir.

## Terminal çıktısı ve devir bağlamı

- Kısa durum için `git status --short --branch` kullan. Uzun medyasız kalite testinde ham çıktıyı dosyaya kaydet, gerçek çıkış kodunu not et ve `python -m scripts.context_output unittest DOSYA --exit-code KOD` ile önizle.
- Hata durumunda ham kaydı incele. Kaynakları, URL'leri, sayıları ve sağlık uyarılarını birebir koru. Aynı devir belgesi birden çok kez istenirse `python -m scripts.context_output notes PROJECT_STATE.md HANDOFF.md ...` tam kopyaları kaynak yolu ile işaretler.
