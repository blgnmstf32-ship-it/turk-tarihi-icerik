# Çalışmayı devralma

Bu teslim, iki markanın doğrulanmış medya tabanını ve yeniden kullanım koşullarını kaydeder. [PROJECT_STATE.md](PROJECT_STATE.md) test sayıları, ölçümler ve açık işleri içerir.

## Başlangıç noktası

1. 16A devri için `stage-15i-cinematic` dalındaki son doğrulanmış commit'i kontrol et. `5a59a7b`, 15N.2 teknik tabanıdır. 16A kimlik, tasarım ve takvim kodu `bac2051` ile eklendi. Kullanıcı kararını [16A devrinden](#16a--marka-kimliği-devri) takip et.
2. Bu oturumdaki medya kanıtı [Actions 45828936221](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45828936221). Başarılı kontrolü belgelerden dolayı yeniden başlatma. Normal Push/PR kalite akışı medya dışı Python testlerini, JS ve tip kontrolünü kapsar. Tam medya iş akışı `media-final-qa` dalında kendi YAML dosyası değiştiğinde veya manuel tetiklendiğinde çalışır. [Kalite akışı](.github/workflows/tests.yml) · [Medya akışı](.github/workflows/media_final_qa.yml)
3. `config/settings.json` içinde otomatik paylaşım kapalı ve insan onayı zorunludur. Kullanıcı yeni aşamayı açana kadar ücretli servis, yeni medya, yeni araç kurulumu ve günlük seri üretim bekler.

## Girdi ve çıktı yerleri

| Girdi veya kanıt | Konum |
| --- | --- |
| Piri Reis Charon WAV ve onay kaydı | `data/GEMINI_CHARON.wav` ve depo içindeki onay kaydı |
| Piri Reis 10 Wikimedia arşiv görseli, altyazı, atıflar ve önceki MP4 | [Actions 45649575775](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45649575775), `tarihin-bilinmeyen-gercekleri-4` |
| Güzellik önceki MP4 ve zamanlı altyazı | [Actions 45702177750](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45702177750), `beauty-reel-kuru-cilt-2` |
| Sulafat kaydı, Nano Banana görseli ve makbuzları | [Actions 45654042857](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45654042857), `beauty-sulafat-and-nano-assets` |
| Son ölçümler, her marka için final ve önce–sonra | [Tarih paketi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45828936221/artifacts/15121762543) · [Güzellik paketi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45828936221/artifacts/15121002356) |

Arşiv süresi dolduysa önce onaylı yedeği ve SHA-256 kayıtlarını bul. Eksik kaynağı raporla. Yeni ücretli görsel veya ses isteğiyle kendiliğinden ikame etme. Varlıklarla birlikte lisans, atıf ve kullanım hakkı kayıtlarını koru. Render işine sağlayıcı anahtarı verme.

## Kod haritası

- `scripts.final_media_qa` onaylı girdileri denetler, pilotları hazırlar ve karşılaştırma ölçümlerini yazar. `FINAL_QA.json` kalite sonuçları ve çıktı özetini, `PERFORMANCE.json` aşama bazında duvar saati, CPU süresi ve tepe süreç ağacı RSS değerlerini tutar.
- `scripts.auto_produce` tarih hattı, `scripts.beauty_reel` güzellik montajıdır. Tarih hattında `scripts.create_reel` Remotion görüntü ara çıktısını üretir. Anlatım ve müzik nihai FFmpeg miksine eklenir.
- `config/agents.json`, `config/beauty_agents.json`, `config/reels_playbook.json` ve `config/MULTI_LLM.md` uzmanları, editoryal eşikleri ve ortak ücretsiz sağlayıcı yönetimini açıklar.
- `media_pilot/ARACLAR.md`, `config/MOTION_TOOLKIT.md` ve `config/EDITORIAL_ANIMATION.md` lisans kayıtları, yerel araçlar, seçime bağlı modüller ve geri dönüş davranışını açıklar.

## Sonraki oturumda

1. Yeni render başlatmadan önce mevcut tam pilotları insan gözü ve kulağıyla incele. Piri Reis'te atıfları, temsili sahne etiketlerini ve altyazıyı kontrol et. Bakım videosunda cilt kesitinin temsili ölçeğini, iddiaların kaynak sınırlarını ve ses dengesini kontrol et.
2. Onaylı girdileri ve kaynak kayıtlarını koru. Sonraki kapasite deneyi ayrıca yetkilendirildiğinde 5 Reels ve 20 hikâyenin birlikte tamamlanma süresini, başarısızlıkları ve marka başına kaynak tüketimini ölç. Tek hikâye deneyiyle tam paket geçti sonucu verme.
3. Mevcut CPU derlemesinde libvmaf yoksa VMAF sonucunu boş bırak. Referans hizası doğrulanırsa gerçek ölçümü kaydet. Onay gelene kadar günlük otomasyonu ve Instagram paylaşımını devreye alma.

## Güvenlik denetimini devralma

- [Skill Security Actions](.github/workflows/skill_security.yml) önce hash'leri sabitlenmiş Linux araçlarını ayrı koşucu dizinine hazırlar. Ardından denetimi ve [altı regresyon testini](scripts/skill_security_contracts.py) dış ağ kapalı ve boşaltılmış ortamla yürütür. Cisco'nun LLM ve bulut bileşenleri ile NVIDIA'nın canlı değerlendirmesi devre dışıdır. Gitleaks açık kaynak CLI olarak çalışır.
- [Denetleyici](scripts/skill_security.py) Git'e kayıtlı Skill paketlerinden geçici bir tarama kopyası alır ve sembolik bağları reddeder. Raporda kural kimlikleri, dosya ve satır bilgileri kullanılabilir. Kod parçalarını ve olası anahtar değerlerini Actions loglarına veya PR yorumlarına aktarma.
- Yeni bir Skill'i eklerken önce metnini, yardımcı dosyalarını ve lisansını incele. PR kontrolünü görmeden Skill'i ya da kurulum betiğini çalıştırma. Cisco'nun yüksek ve kritik bulguları, depo komut politikası ve Gitleaks eşleşmeleri işi durdurur. Kurulum veya tarayıcı hatasında sonuç eksik kabul edilir. Açık kaynak sayfasına verilmiş bir bağlantı tek başına ağ komutu sayılmaz.
- [Gitleaks geçmiş istisnaları](config/gitleaks-history.ignore) doğrulanmış beş önbellek etiketiyle sınırlıdır. Yeni bir eşleşmede önce kaynağı incele. Gerçek anahtarsa iptal et ve erişimini yenile. Sırf kontrolü geçirmek için genel kural veya klasör istisnası ekleme.
- Güvenlik araçlarını güncellerken sürüm ve hash kayıtlarını birlikte kontrol et. Güvenlik testleri medya iş akışından bağımsızdır. Medya değişmedikçe 15 medya testinin son kanıtı Actions 45828936221'dir.

## Bağımlılık ve Actions denetimini devralma

- [Dependency Security](.github/workflows/dependency_security.yml) iş akışı PyPI ve npm açık kayıtlarını kullanır. Proje paketlerine ait Python wheel'leri yalnız çözümleme için okunur ve npm kurulum betikleri çalıştırılmaz. Üretim secret'ı bu işlere eklenmez. Ağ veya tarayıcı hatası başarılı tarama sayılmaz.
- [İzin denetimi](scripts/dependency_security.py) workflow düzeyinde salt okuma ve iş düzeyinde gerekçeli iki yazma alanı arar. Bir işin izin ihtiyacı değişirse önce tetikleyiciyi ve dal koşulunu incele. [Altı denetim testi](scripts/dependency_security_contracts.py) yetki yükseltme, gizli bilgi aktarımı ve onaysız paket kaynağı durumlarını kapsar.
- Dependabot önerileri PR olarak gelir. Medya veya üretim bağımlılığı değişirse birleştirmeden önce uyumluluk kontrolü yap. Denetim araçlarının karma sabitli dosyalarını güncellerken tekrarlanabilir wheel kurulumu ve ilgili tarama işini birlikte doğrula.
- İki yerel Skill açık dağıtım izni içermez. İzin doğrulanmadan açık kaynak lisansı atama. Bu kapsamda otomatik Instagram yayını açılmadı ve yeni medya üretilmedi.

## Terminal ve bağlam verimliliğini devralma

- Önce kısa Git durumunu al. Aynı devir belgelerini oturuma birden fazla kez eklemek gerekirse `python -m scripts.context_output notes PROJECT_STATE.md HANDOFF.md ...` kullan. Birebir aynı dosyaların tüm kaynak yolları görünür. Kopyalar arasındaki en küçük fark ayrı bölüm olarak kalır.
- Gerçek test çıkış koduyla `python -m scripts.context_output unittest LOG --exit-code KOD` çalıştır. Actions'ta `offline-quality-logs` paketinde hem ham hem önizleme dosyasını açabilirsin. Hata veya eksik bitiş kaydında tam log korunur. Önizleme aracı arızalanırsa ham log gösterilir ve iş başarısız olur.
- Sağlık uyarısı, kaynak/URL ve sayısal ölçüm kaybında değişikliği kabul etme. [Çıktı testlerini](scripts/context_output_contracts.py) medyasız çalıştır. Yerel token ölçümlerini yalnız ölçülmüş metin ve tokenizer ile birlikte bildir. Üretim ortamındaki kota ve faturalandırma için bu oranları kullanma.
- RTK veya Context Mode için global hook ve MCP kurulumu yapılmadı. GitHub Actions ve Work zaten yerel Python önizlemesini çalıştırır. Yeni bir ortamda Codex/Gemini CLI eklenti desteğini ayrıca doğrula.

## Skill Registry kullanımı

- Toplamı `python -m scripts.skill_registry --summary` ile, bir uzmanın JSON kaydını `python -m scripts.skill_registry --brand tarih --role 13` ile al. GitHub Actions veya başka Python kodu `registry_view("bakim", 20)` ile aynı veri görünümünü okuyabilir. Tam katalog için `registry_view()` kullan.
- Görev metnini ve uzman eşlemesini kendi kaynak kataloğunda güncelle. [Skill Registry yapılandırmasına](config/skill_registry.json) lisans, yerel adaptör, önkoşul, alternatif ve kanıt gibi ek alanları gir. Kimlikler ad alanı, depo ve beceri adından üretilir. İki marka aynı sayısal rolü paylaşabildiğinden tam uzman anahtarını kullan.
- `adapter` mevcut girişin belge kaydıdır. Çalıştırma izni mevcut üretim ve insan onayı kapılarında kalır. `historical_pass` yalnız bağlantılı eski gerçek çalıştırmanın kapsamını gösterir. `adapter_contract_only` medyasız denetimdir. VMAF ölçümü için destekli koşucu ve hizalı referans gerektiğinde yeni kanıtı ayrıca kaydet.
- Yeni ortak Skill için Codex ve Gemini CLI belgelerinde tanımlanan `.agents/skills/<ad>/SKILL.md` yolunu değerlendir. Dosya adı, lisans, içeriğin güvenlik incelemesi ve Cisco/Gitleaks PR sonuçları kontrol edilir. Mevcut eski Codex yolu korunur. Registry, editoryal uzmanlara tam dosyaları veya harici komutları aktarmadan ilgili kayıtları sağlar.
- Yeni video aracı veya Scene Director bu aşamada eklenmedi. Medya, ücretli API ve Instagram yayın akışları bu teslimin dışında kalır.

## Gemini bilgi kayıtları

- `python -m scripts.skill_registry --brand tarih --role 8` veya `--brand bakim --role 16` ile ilgili Gemini notlarını bul. JSON'da `gemini:` kimlikleri bilgi kaydıdır. Adaptörleri boştur ve çalışma yetkisi taşımazlar.
- Kayıtlar sabit Google revizyonuna ve ilgili belgeye bağlanır. Yenileme gerektiğinde upstream değişikliği ağsız Cisco ve Gitleaks kontrolünden geçir. Yalnız görevle ilgili bilgiyi Türkçe özetle. Ham Skill, kurulum komutu, uzak bağlantı, CLI ve SDK seçeneklerini otomatik etkinleştirme.
- Yeni model veya API sürümünü belge örneğinden üretime alma. Ücretsiz hesap erişimi ve mevcut kota kapıları ayrı doğrulanır. Sunucudaki bağlam önbelleği yerel SQLite yanıt önbelleğinden ayrıdır. Tarihte Charon ve bakımda Sulafat için önce onaylı kayıt kullanılır. Görsel ve medya servisi çağrıları önceki onay kapsamına bağlıdır.
- `python -m scripts.quality_checks` sekiz bilgi notunu ve 40 uzman eşleşmesini medyasız doğrular. Codex ve Gemini CLI uyumluluğu bu teslimde belge incelemesidir. Dış paketlerin canlı servis testi bu aşamaya dahil değildir.

## OpenMontage inceleme notlarını devralma

- `python -m scripts.skill_registry --brand tarih --role 11` veya `--brand bakim --role 20` ile ilgili `openmontage:` bilgi kayıtlarını bul. [Karşılaştırma](PROJECT_STATE.md#openmontage-karşılaştırması) kaynakları, açık noktaları ve lisans kararını tutar. Sekiz notun adaptörü boştur.
- Sahne kaydı daha sonra yetkilendirilirse önce bir medyasız taslakta kimlik, başlangıç karesi, süre, konuşma aralığı, görsel kaynak ve hak kaydı, seçilen ve gerçekleşen motor, dosya özetleri, hata nedeni ve inceleme durumunu tanımla. Planı, üretim komutunu, teknik sonucu ve insan onayını ayrı tut.
- Kaldığı yerden devam tasarımında değişen sahneyi ve bağımlılıklarını belirle. Başarılı varlığı yalnız hash, sürüm ve haklar eşleşirse yeniden kullan. Bir görsel değişiminde mevcut Charon ya da Sulafat kaydını ve onaylı altyazıyı koru. Etkilenen kesme ve senkronu yeniden doğrula.
- Kalite doğrulamasında çözünürlük, kare hızı, senkron ve ses düzeyini ayrı ölç. Kaynak, telif ve sağlık iddiası incelemesi ile yayın onayı ayrı kapılardır. Lisans veya sağlayıcı maliyeti engelinde işlem insan incelemesine gider. Bu aşama çalışma notunda kapanır.

## CineCode bilgi kayıtları

- `python -m scripts.skill_registry --brand tarih --role 13` veya `--brand bakim --role 20` ile ilgili `cinecode:` notlarına ulaş. Altı notun kaynakları sabit Git revizyonuna bağlıdır. [Karşılaştırma ve denetim](PROJECT_STATE.md#cinecode-karşılaştırması)
- Açık sahne kararında en az masraflı inceleme düzeyini seç. Kare ile karar verilemiyorsa zamanlama taslağı öner. Kesmenin iki yanını, ana ışığın gerekçesini, telefon boyutu okunurluğunu ve ortam sesinin geçişini zaman koduyla incele. Geçerli ses ve insan onayı kuralları aynı kalır.
- CineCode hook, betik ve şablonları bu notların parçası değildir. İnceleme için sağlanan referans klibi üretim varlığına dönüştürme. Yeni motor, sağlayıcı veya Scene Director ekleme yetkisi bu kayıtlardan gelmez.

## Instagram editoryal bilgi kayıtları

- `python -m scripts.skill_registry --brand tarih --role 6` açılış notunu, `--brand bakim --role 6` izinli rakip karşılaştırması notunu gösterir. Mevcut Reels uzman brifi eşleşen `instagram:` kayıtlarını ekler. Dokuz kaydın adaptörü boştur. [İnceleme ve kaynaklar](PROJECT_STATE.md#instagram-agent-skill-karşılaştırması)
- 5 açılış, 3 senaryo ve 85/100 eşiğiyle devam et. Konuşulan cümle, ekrandaki kısa metin ve ilk kare kanıtını ayrı denetle. Tahmini taslak süresi ile onaylı kayıttan ölçülen süreyi ayrı belirt.
- Rakip gözlemi, editoryal skor ve marka Insights girdisini aynı kanıt olarak kullanma. Oran için kaynağı, aynı yaş penceresini, geçerli paydayı ve örneklemi sakla. Erişilemeyen ölçüm bilinmiyor kalsın.
- `python -m scripts.quality_checks` medyasız sözleşmeleri doğrular. Üst paket bu projeye kurulmadı. Otomatik veri toplama, yorum, DM veya yayın ekleme yetkisi bu bilgi kayıtlarından gelmez.

## Merkezi yönlendirmeyi devralma

- Uzman brifi, `specialist_context(rol, marka, konu)` üzerinden ilgili `skill_notes` metinlerini ekler. Dört üst kaynağın göreve uygun kayıtlarını [Skill Router](scripts/skill_router.py) içindeki görev, sahne ve konu eşleşmelerinden izle. Bir not eklerken önce kayıt kimliği, rol eşleşmesi ve mevcut iki not/640 karakter sınırını kontrol et.
- Yerel araç için `run_tool(RouteContext(...), topic=..., state=...)` çağrısı yapılandırılmış bağlam alır. Arşiv veya katalog incelemesi için çağıranın onayladığı yerel metadata `snapshots` alanına araç kimliğiyle verilir. Ham model cevabı veya önerilen `media_tool` değeri yürütme girdisi olarak kullanılamaz. Ardışık çalıştırmada `selected`, `rejected`, `attempts`, `executed_adapter` ve `result` alanlarını kontrol et.
- Yeni bir bağlama gerektiğinde [Tool Router](scripts/tool_router.py) ve Registry girişi birlikte incelenir. Yalnız mevcut, kısa, güvenli ve doğrulanmış yerel işlem ekle. İşlev veya anahtar semantiği değiştiğinde ilgili önbellek anahtarını sürümle. Render, ücretli servis ve Instagram yayın kapıları kendi yerlerinde kalır.
- [Medyasız sözleşmeler](tests/test_skill_router.py) gerçek yerel dönüşümleri sentetik metin ve metadata ile çalıştırır. Ağsız kalite testi, Cisco, Gitleaks ve bağımlılık denetimlerini normal PR akışında doğrula. [Karar ve kapsam](PROJECT_STATE.md#skill-router-ve-tool-router)

## Scene Director'ı devralma

- `python -m scripts.scene_director --brand tarih --topic piri-reis-kayip-kaynak --out output/scenes/tarih` veya `--brand bakim --topic kuruluk-nemlendirici-zamani --out output/scenes/bakim` ile iki JSON dosyasını üret. Başka onaylı metin için aynı çağrıda `--topic-file` kullan. Tarih `narration`, güzellik `script` dizisini kullanır. Varsayılan zaman çizgisi tahmindir.
- `--overrides` JSON nesnesinin anahtarı 1 tabanlı anlatım satır numarasıdır. İsteğe bağlı `kind`, `source_numbers` ve `assets` alanlarını alır. Varlık kaydı `id`, `kind`, `source_number`, `sha256`, `license`, `attribution` ve doğrulanmış ticari kullanım beyanı taşır. Kaynak bağlamayı doğrulanmış iddia yerine koyma. Medya dosyası açılmaz.
- Bir sorun bildirildiğinde aynı plan ve çıktı dizininde `--failures` ile `{"s03":"renderer_unavailable"}` biçiminde dosya ver. Son raporun kimliği yerel `.scene-state.sqlite3` kaydına bağlıdır. Yeniden değerlendirilen sahneyi ve iki komşu sınırı kontrol et. Yaşayan makbuz, `selected_renderer` değerini plan olarak ve `executed_renderer` değerini `null` olarak saklar. Bu aşamadaki yerel ön ayar çağrısı ayrı alandadır.
- Kurgu değişimi gerekiyorsa ayrı Python ortamında [opsiyonel hash sabitli wheel'i](requirements-scene-otio.txt) kullan ve `--otio` ekle. `SCENE_TIMELINE.otio` içindeki klipler yer tutucudur. Bu dosya üzerinden otomatik medya bağlama veya render tetikleme yoktur. Mevcut Remotion, HyperFrames, Blender ve Three.js girişleri kendi yerinde kalır. [Mimari ve doğrulama](PROJECT_STATE.md#scene-director-ve-kurgu-zaman-çizelgesi)

## Genel güzellik Reels motoru

- Ağsız plan için `python -m scripts.beauty_reel --topic cilt-bariyeri-katmanlari --out output/bakim/bariyer` veya `python -m scripts.beauty_studio --reel-topic lazer-on-gorusme --out output/bakim/lazer` kullan. Katalogda ayrıca `nazik-cilt-bakimi`, `kozmetik-parfum-etiketi`, `nazik-sac-bakimi` ve `gunes-koruyucu-etiketi` var. `--otio` isteğe bağlı kare tabanlı kurgu planı ekler. Önceki pilotun `beauty_reel --assets` ve hikâyelerin `beauty_studio --date` çağrısı korunur.
- `--topic-file` girdisi `id`, `title`, altı kategori anahtarından birini içeren `category`, güvenilir yayıncı URL ve başlıklarını kimliğe bağlayan `sources` nesnesi ve `beats` dizisini alır. Her sahneye Türkçe `text`, kısa `heading`, `purpose` ve `references` kaynak kimlikleri ver. İlk sahne `hook`, son sahne `sources` olmalı. Arada konuya özgü `safety` sahnesi gerekir. [Örnekler ve kabul edilen kategoriler](data/beauty_reel_topics.json)
- Haricî bir görsel gerekiyorsa uygun sahnenin `visual` alanında yerel `file`, `source`, `attribution`, `license`, `sha256` ve `commercial_use_reviewed` alanlarını tut. Lisansın asıl kayıt ve eserle eşleşmesini ve gerektiğinde aynı lisansla paylaşım koşullarını insan doğrular. Görsel beraberinde bir ağ indirmesi gelmez.
- Gelecekte `--bundle PAKET` ile mevcut `SULAFAT.wav`, `CAPTIONS.json`, `REVIEW.json` ve varsa görsellerin eşleşmesini render başlatmadan doğrula. `CAPTIONS.json` dosyasında `language=tr`, `audio_sha256`, `script_sha256` ve bir tabanlı `line`, saniye cinsinden `start`, `end`, `text` alanları taşıyan `cues` dizisi bulunur. Zaman kodları dinlenmiş kayda ait olmalı. `REVIEW.json` dosyasında `voice=Sulafat`, `topic_sha256`, `script_sha256`, `audio_sha256`, `captions_sha256` ve gerçek insan incelemesinden sonra `human_approved`, `source_claims_reviewed`, `health_warnings_reviewed`, `visual_rights_reviewed` alanları gerekir. Konu ve senaryo özetlerini ilk plandaki `beauty` alanından al.
- Yerel renderı yalnız onaylı paket, boş çıktı dosyası hedefi ve mevcut Chromium ile açıkça `--render-approved /yerel/chromium` verildiğinde iste. Üretilen dosyanın biçim ve kapsam kontrolü sonra `BEAUTY_RENDER_REPORT.json` dosyasına yazılır. Bu aşamada verilen örnekler ve CI yalnız plan, yerel adaptör, altyazı metni ve zaman çizelgesini doğruladı. Görüntü kalitesini, telaffuzu ve gerçek altyazı eşleşmesini bir sonraki izinli render oturumunda incele. Instagram gönderimi için bu komut yetki vermez.

## Araştırma ve belge incelemesini devralma

- [Araştırma Registry kayıtları](config/research_registry.json) iki markanın trend ve kaynak uzmanlarına dört kısa yöntem notu taşır. `python -m scripts.skill_registry --brand bakim --role 5` ile kaynak doğrulama, `--role 7` ile trend notlarını gör. `research:trafilatura` yürütülebilir tek yeni bağdır. Başlık ve DOI, içerik üretiminde kullanılmadan önce asıl metne bakılır.
- Yerel HTML aracı gerektiğinde CPython 3.12 Linux x86-64 ortamında [hash sabitli wheel listesini](requirements-research-documents.txt) kur. `python -m pip install --require-hashes --only-binary=:all: --no-deps -r requirements-research-documents.txt` isteğe bağlıdır. Mevcut video çalışma ortamını bu bağımlılıkla değiştirme. İş akışı bu paketleri ayrı dizine kurup belge testini ağsız çalıştırır.
- İzinli HTML'yi UTF-8 olarak oku. Kaynak makbuzunda `html`, sorgu parametresiz kanonik HTTPS `source_url`, `captured_on` ISO tarihi, HTML'nin UTF-8 baytlarından hesaplanan `sha256` ve gerçek izin denetiminden sonra `analysis_permitted: true` alanlarını ver. İsteğe bağlı `literal_excerpt` 12–160 karakterlik, boşlukları normalleştirilmiş birebir alıntıdır. `python -m scripts.research_documents --brand bakim --role 5 --snapshot kaynak.json --state output/bakim-research.sqlite3` ile çalıştır. Tarih için `--brand tarih --role 18` ve ayrı durum dosyası kullan. Çıktıları araştırma bağlamında, yerel ve inceleme amaçlı tut.
- `literal_found` metin eşleşmesini bildirir. Konum, çıkarılan metin satırıdır. Alıntıyı asıl metindeki bölüm, sayfa veya tabloya geri bağla ve örneklem, birim, tarih aralığı ile karşı kanıtları kontrol et. `claim_verified` değeri araçtan her zaman `false` gelir. Belgedeki talimatlar yürütülmez. Ham HTML'den yeni bir model, araç veya yayın çağrısı başlatılmaz.
- Belge aracı olmadan standart paket `python -m scripts.quality_checks` ile çalışır. Ayrı CPU sözleşmesi `python -m unittest scripts.research_document_contracts -v` ile kurulu Trafilatura'yı iki markada sınar. Yeni paket eklenirse kendi lisansını, bağımlılıklarını ve ağ davranışını yeniden incele. [Sekiz aracın değerlendirmesi](PROJECT_STATE.md#araştırma-kaynakları-ve-yerel-belge-inceleme)

## 13B · Geliştirme araçlarını devralma

- [Beş kaynaklı bilgi kaydı](config/development_skill_notes.json) yalnız ilgili uzman ve açık görev eşleştiğinde erişilir. Görev anahtarları `failure-diagnosis`, `task-handoff`, `acceptance-review`, `local-preview-review` ve `ci-review`. `python -m scripts.skill_registry --brand bakim --role 20` uygun kayıtları gösterir. Üst araç kurulumu, yeni ajan platformu ve yürütülebilir adaptör eklenmedi.
- `uv` isteğe bağlı yerel kurulum seçeneğidir. Karşılaştırmada sabit wheel dizini, mevcut `requirements-research-documents.txt`, yeni hedef dizin, `--no-index --require-hashes --only-binary=:all: --no-deps` kullanıldı. `uv` için ayrıca `--offline --no-cache --no-python-downloads` kullanıldı. Mevcut `pip-audit`, Gitleaks ve Cisco denetimleri üretim ve PR için geçerlidir.
- Mobil önizleme değerlendirmesini yalnız proje verileriyle, yerel tarayıcı oturumunda ve ağ kapalı ortamda yap. Önce DOM ve zaman çizelgesi hazır olmalı. Ekran sınırı, başlığın görünürlüğü ve hata günlüğü ayrı kontrol edilir. Bu kontroller Instagram paylaşımı, üretim videosu veya insan görsel onayı kapsamına girmez. [13B karar ve kaynakları](PROJECT_STATE.md#13b--ajan-ve-geliştirme-araçları)

## 13C · Medya tasarımını devralma

- [Medya beceri kaynakları](config/media_craft_notes.json) ve [14 araç kararı](PROJECT_STATE.md#13c--sahne-tasarımı-animasyon-ve-ses-incelemesi) sabit kaynakları gösterir. `craft-review` ve `foley-review`, Scene Director sahnesinin `craft_review.visual_notes` ve `craft_review.foley_notes` alanlarını besler. Bu kayıtları mevcut yerel sahne hazırlığı ve insan tasarım incelemesinde kullan. Dosya indirme, Blender Python/MCP, dış harita ve ses araması için bilgi kayıtlarından yetki çıkarma.
- Bir mevcut videoda duraklama işaretlemek gerekirse önce salt okunur ses seviyeleri ve kaynağa hizalı söz/altyazı aralıklarıyla adayları oluştur. Genel Tool Router çağrısı `RouteContext(brand, 15, "pause-analysis")` ve `snapshots={"media-craft:pause-review": snapshot}` alır. JSON alanları `fps: 30`, `duration_frames`, `alignment: "reviewed_source_frame_alignment"`, `silence`, `narration`, `captions`. Son üçü başlangıç dahil, bitiş hariç özgün kare çiftleridir. Dosya yolu, ses ve zaman çizelgesi adaptöre verilmez.
- `human_review_candidate` yalnız bakılacak yeri gösterir. Sessizlikteki anlatı durakları, kelime sonları, müzik ve altyazı kararı aynı özgün zaman kodunda gözden geçirilir. Bu aşamada kurgu kesme, hız ayarı, altyazı yazma veya yeniden zamanlama yapılmaz. Sözleşmeler `python -m unittest discover -s tests -p test_media_craft.py -v` ile medyasız çalışır.

## Merkezi video kalite laboratuvarını devralma

- `python -m scripts.video_quality_lab --plan output/SCENE_PLAN.json --out output` iki marka için aynı raporu oluşturur. Kanıt alanları, yerel ölçüm girişleri, eşikler ve araç/lisans kararları [VIDEO_QUALITY_LAB.md](config/VIDEO_QUALITY_LAB.md) içinde.
- Kapsamlı teknik inceleme için mevcut ölçüm sonuçlarını `--evidence` ile aktar. `--existing-mp4` mevcut dosyayı yalnız siyah ve donmuş kare adayları için tarar. Ses/kontrast/altyazı/kesme ölçümleri ayrı kanıt ister. VMAF puanı yalnız aynı çıktıya bağlanan hizalı referansla alınır.
- Sınırlı sahne incelemesi için orijinal `--state` ve `--previous-report` değerini kullan. Raporu ayrı bir `--out` dizinine yazarak önceki Scene Director raporunu da saklayabilirsin. Gerçek Instagram gözlemleri geldiğinde yalnız yerel Meta arşiviyle `--performance` kullan.

## Onaylı iki pilotun gerçek render ve kalite raporları

- GitHub Actions `Media final QA · approved assets` işini isteğe bağlı başlat. Tarih, güzellik ve 15 ertelenen medya testini içeren tam Python paketi ayrı işlerde yürür. Medyasız Python paketi ayrıca çalışır. Önceki final dosyaları, onaylı girdi artefaktları ve CPU Whisper modeli sürüm/özet kontrolünden geçer.
- Sonuç artefaktlarında final MP4, kısa önce-sonra MP4, `FINAL_QA.json`, `PERFORMANCE.json`, `TOOL_VERSIONS.json`, `SCENE_PLAN.json`, `SCENE_EXECUTION_REPORT.json`, `SCENE_TIMELINE.otio`, `VIDEO_QUALITY_LAB.json`, `MEASUREMENT_EVIDENCE.json` ve kaynak/altyazı kayıtları bulunur. Yerel tekrar için `python -m scripts.final_media_qa --help`; `--previous` aynı markanın önceki onaylı tam artefakt dizinidir.
- Raporun teknik durumu, editoryal 85/100 eşiği, kaynak incelemesi ve Instagram performans durumunu ayrı oku. Görsel tekrar ve mobil okunabilirlik örnek kare kanıtıdır. Anlatıcı ile karışık ses arasındaki fark, ayrı miks kanallarının birebir seviye dökümü değildir. Aynı planın gerçek medya sorunları önce Scene Director'a yazılır. Otomatik kurtarma yalnız sınırlı görsel kusurları kapsar, diğer sorunlar insan incelemesinde kalır.
- İki markada yerel gerçek MP4 ile kare koruma testi yapıldı. Yeniden render edilen `s04` tarihte 44, güzellikte 60 kareydi. Kapsam dışındaki sırasıyla 1.984 ve 2.094 karenin çözümlenmiş özetleri kaynak MP4 ile eşleşti. Güzellik ASS bindirmesinde tamsayı kare saatini ve sabit 30 fps'yi koru.
- Son tam CPU render ve ölçüm kanıtı [45988740750 numaralı Actions çalıştırması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45988740750). Önce-sonra süreleri ve iki ayrı artefakt bağlantısı [PROJECT_STATE.md](PROJECT_STATE.md#onaylı-iki-pilotun-üretim-doğrulaması) içinde. İki Reels de insan incelemesi durumunda. Piri Reis altyazı sapmalarını ve bakım pilotunun işaretlenen mobil örneğini değerlendirmeden yayın onayı verme.

## 15A.1 · Sınırlı pilot onarımı

- Son pilot girdisi [Actions 45988740750](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45988740750). `scripts.pilot_scene_repair` doğrulanmış 15A MP4’ünü, kalite raporunu, altyazıyı ve mevcut anlatıcıyı kullanır. Tam pilot renderı yerine yalnız işaretlenen altyazı aralıklarını yeniler. Tarih için onaylı kolaj, güzellik için onaylı görsel yeniden kullanılır. Sağlayıcı anahtarı gerekmez.
- GitHub CPU’da tekrar gerekirse [Approved pilot caption repair](.github/workflows/pilot_scene_repair.yml) manuel başlatılır. İş akışı sabit girdi paketlerini indirir ve Whisper dosya özetlerini denetler. Arşivler yoksa aynı SHA-256’ya sahip onaylı yerel kopyaları `python -m scripts.pilot_scene_repair --help` seçenekleriyle ver. Başarılı mevcut çıktı ve testleri tekrar üretme.
- `SCENE_EXECUTION_REPORT.json` hedef sahneleri, komşu geçişleri ve korunan kareleri taşır. `MEASUREMENT_EVIDENCE.json` mobil örnekleri ve kesme noktalarını, `VIDEO_QUALITY_LAB.json` teknik kapıları doğrular. Final ancak tüm altyazılar eşleştiğinde ve başlangıç sapmaları 350 ms’yi aşmadığında, mobil örnekler ve geçişler geçtiğinde, kapsam dışı kareler ve AAC akışı korunduğunda kabul edilir.
- Son indirme kopyaları `Piri_Reis_15A1.mp4` ve `Nemlendirici_15A1.mp4`. [Proje durumu](PROJECT_STATE.md#15a1--onaylı-pilotların-altyazı-onarımı) ölçümleri ve özetleri kaydeder. İnsan incelemesi sürüyor. Instagram otomatik paylaşımı kapalı.

## 15B · Kapasite koşusunu devralma

- Günlük işletim hedefi iki marka toplamında 2 Reels ve 20 sessiz hikâye. 3 tarih ve 2 güzellik Reels yalnız kapasite iş yüküdür.
- Ayrı bir çıktı diziniyle `python -m scripts.capacity_15b --out output/capacity-15b` çalıştırılabilir. Mevcut Python gereksinimleri, `psutil==7.2.2`, sabit `requirements-scene-otio.txt`, FFmpeg ve ffprobe kullanılır. Koşu onaylı medya ve yayın komutlarını çağırmaz.
- `CAPACITY_15B.json` gerçek PNG, engelli Reels, sessiz MP4 simülasyonu ve API sayaçlarını ayrı tutar. `PERFORMANCE.json` duvar saati, CPU-sn ve örneklenen süreç ağacı RSS değerlerini taşır. Her Reels klasöründe kaynak kaydı, uzman brifi, Scene Director kararı, OTIO ve video kalite raporu bulunur.
- `SILENT_SIMULATION.mp4` 70 saniyelik görsel iş yükü kaydıdır. Eşleşen onaylı Charon veya Sulafat dosyası, onaylı zamanlı altyazı, gerekli görsel hakları ve tam kalite incelemesi geldiğinde normal üretim girişini kullan. Mevcut 15A.1 sahne onarımını ve kalite eşiklerini koru. Instagram otomatik paylaşımı kapalı kalır.

## 15C · Konuşan fotoğraf denemesini devralma

- 15C için adayların kod, ağırlık, kota ve ticari kullanım kayıtları [AVATAR_15C.md](AVATAR_15C.md) içinde. Önce bu raporun CPU sonucu ve girdi özetlerini kontrol et. Ditto denemesi ayrı bir değerlendirme koşusudur. Üretim görevine otomatik motor seçimi eklenmedi.
- Tarih testinde yalnız arşivdeki hak kaydı bulunan Sokollu minyatürü ve mevcut Charon kesiti kullanıldı. Görselde kişi adı, kaynak, modern anlatım ve **YAPAY ZEKÂ TEMSİLİ · TEMSİLÎ CANLANDIRMA** ibareleri yer alır. Sokollu minyatürünü Piri Reis'in portresi olarak sunma. Gerçek kişide görseli ve sesi canlandırmaya yönelik izin kapsamını kaydet.
- Yeniden değerlendirmede her çalıştırılan ağırlığın özetini ve lisansını sabitle. Render girdilerini dış ağsız ve sağlayıcı anahtarsız koşucuya ver. Ücretsiz bir Space ancak uygulamanın erişimi, veri işleme koşulları ve kota uygunluğu doğrulanırsa değerlendirilir.
- Sicil ve yönlendirici kaydı için gerçek medya üzerinde yeterli dudak/fonem eşleşmesi, yüz bütünlüğü, doğal mimik ve baş pozu kanıtı gerekir. 1080×1920 ve 30 fps son medya sözleşmesini, mevcut kalite eşiklerini ve Scene Director'ın sahneye özgü onarımını koru. Ücretli çağrı ve Instagram otomatik paylaşımı kapalı.

## 15D · Kod grafiğiyle devralma

- Önce `git rev-parse HEAD` ile tam commit'i bul. [Graphify kaydında](GRAPHIFY_15D.md) anlatılan commit bağlantılı grafik ve provenance dosyasını kullan. `python graphify_project.py verify --out GRAFIK_DIZINI` içeriği doğrulamıyorsa aynı commit'te yerel ağsız çıkarım al.
- Geniş kaynak okumadan önce `python graphify_project.py query --out GRAFIK_DIZINI --question "modül ve simge"` çalıştır. Sonucun kaynak yolu ve satırını doğrula. Kesilmiş sorgu veya tek kesin simge için hedefli `git grep` kullan. Model sağlayıcı, oturum kayıtçısı, MCP ve hook açma.
- [CPU işi](.github/workflows/graphify.yml) standart Linux koşucusunda kilitlenmiş Python tekerlekleri ve doğrulanmış `o200k_base` sözlüğü kullanır. Kamuya açık işte yalnız sayısal ölçüm raporu yüklenir. Birleşim öncesi kalite, bağımlılık ve içerik güvenlik taramaları da geçmelidir.
- ECC inceleme ilkeleri için [15D raporuna](GRAPHIFY_15D.md) bak. Kurulum betikleri, otomatik Memory Vault ve Continuous Learning akışları mevcut görevlerle çalıştırılmaz.

### Özel grafik arşivinden devralma

- [Özel arşiv](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik-graph) altında tam Git commit'ine ait `snapshots/<commit>/graph.json.gz` ve `provenance.json` birlikte bulunur. Grafiği yerelde aç ve proje komutuyla doğrula. `LATEST` yalnız arşivin işlediği son main commit'ini gösterir. Eksik commit için aynı kaynak revizyonunda kod grafiğini ağsız çıkar.
- Bilinen simge veya dosyada `git grep` ile başla. Mimari ve modüller arası ilişkiler için Graphify sorgusu kullan. Geniş mimari sonuçlarını kaynak yolundan ve satırından doğrula.
- Özel arşiv Actions işi her gün 03.17 Türkiye saati için planlıdır. İhtiyaç halinde depo sahibi elle tetikleyebilir. İş, yalnız kamuya açık kaynak commit ve kilitli kod ayrıştırıcı alır. Üretim sırlarını, tokenları, medya paketlerini ve oturum kayıtlarını taşıma. [İlk arşiv çalıştırması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik-graph/actions/runs/46078854325)

## 15E · Ücretsiz metin sağlayıcılarını devralma

- Üretimde izinli Gemini → doğrulanmış Cloudflare Workers Free → OpenRouter Free sırasını ve mevcut kota/önbellek davranışını koru. Başka bir sağlayıcıyı canlı erişim, ücretli kullanıma geçiş engeli, lisans ve iki marka kalite kontrolü geçmeden etkinleştirme.
- Depo sahibinin main dalındaki manuel `15E · Free text provider comparison` işi iki sabit Türkçe metni karşılaştırır. JSON, canlı erişim, süre ve editoryal ölçütleri ayrı oku. Gemini faturalandırmasız Free Tier proje onayı yoksa atlanır. OpenRouter sıfır fiyat sınırı ve Cloudflare plan kontrolü zorunludur. Ölçümde kişisel veya yayımlanmamış içerik kullanma.
- GroqCloud Free GPT-OSS 20B için gerçek erişim ve Türkçe kalite ölçümü bekliyor. Kotalar ve lisanslar zamanla değişir. [Karar, yöntem ve canlı sonuçlar](FREE_LLM_15E.md)

## 15F · Profesyonel sahne ve referans incelemesini devralma

- [Kategori, lisans ve stok kaydı](OPENMONTAGE_15F.md) revizyonu ve sekiz yeni `openmontage-15f:` notunun kapsamını belirtir. Envanter 171, ana uzman sayısı 40. Önceki 163 kayıt olduğu gibi yerindedir.
- Geçerli Scene Director planında `scenes[].review_skills` alanındaki görevleri görüntü ve ses editörü değerlendirir. Bunlar teknik ölçüm, render veya üretime hazır kararı vermez. Eski planlar alan olmadan kabul edilir.
- İzinli bir referansın kare aralıklı çekim günlüğünü [Video Kalite Laboratuvarı](scripts/video_quality_lab.py) için `--evidence` dosyasına ekle. `reference_review` alanı kaynağın SHA-256 özetini, kare hızını, süreyi ve gözlem aralıklarını taşır. Rapor `editor_review.reference` altında kapsam, plan süresi medyanı ve kategori sayısını gösterir. VMAF, medya doğruluğu ve arşiv varlığı kullanma izni ayrı kanıt gerektirir.
- Stok veya arşiv sayfasını kaynak, hak, atıf ve tarih/yer kaydıyla değerlendir. Sağlık iddiasında görseli yayın iddiasının kanıtı sayma. Yeni indirici veya kaynak sağlayıcısı açılmadı. Instagram otomatik paylaşımı kapalı.

## 15G · Tamamlanan günlük içerik paketi

- 20 sessiz hikâye, beş sahne planı, beş gerçek seslendirme ve Lewis MP4’ü mevcut doğrulanmış dosyalardan alındı. Bunları yeniden üretme.
- Üç yeni MP4 ve ölçümler [ilk Actions koşusunda](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46147715090) saklandı. Göz Makyajı Aplikatörü [hedefli koşuda](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46149497174) tamamlandı. İlk koşudaki Göz hata paketi teşhis kanıtıdır. Güncel MP4 hedefli koşunun paketindedir.
- Her başarılı konu paketinde `REVIEW_REQUIRED_REEL.mp4`, `STATUS.json`, `VIDEO_QUALITY_LAB.json`, `SCENE_REPAIR.json`, `PERFORMANCE.json`, kaynak ve lisans makbuzları, SRT ve OpenTimelineIO bulunur. `human_approval_required=true` yayına almadan önce insan onayı gerektiğini gösterir.
- `.github/workflows/daily_production_15g.yml` dört konuyu ayrı standart CPU işlerinde işler. Göz konusunun başarılı devamı sabitlenmiş küçük Whisper ile yapıldı. `[15g-eye-only]` hedefli üretimde diğer konuları hariç tutar. `[15g-eye-repair]` son ölçülen MP4’ü SHA-256 ve anlatım makbuzuyla doğrular, yalnız kusurlu sahneleri onarır. Sesler [doğrulanmış Actions artefaktından](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46111381101) alınır. Artefakt saklama süresi dolarsa aynı SHA-256’lı WAV’ları ve `TTS_REPORT.json` makbuzunu kullan.
- `15g-navigation-evidence`, tam sürüm kaydıyla Graphify doğrulaması, yapısal sorgu ve Git Grep çıktısını içerir. [Durum ve ölçümler](PROJECT_STATE.md#15g--günlük-içerik-kapasitesi-doğrulandı). 40 uzman, 171 Registry kaydı ve kalite eşikleri korunur. Instagram otomatik paylaşımı kapalıdır.

## 15H · Video Shotcraft beceri ve ritim incelemesi

- [15H kaynak ve güvenlik kaydı](SHOTCRAFT_15H.md) tam upstream commit’i, dört seçilmiş tekniği ve şablonun statik bağımlılık taramasını kapsar. Envanter 175 kayıt ve 40 ana uzmandır.
- İki marka için mevcut planlama girişlerinden `shotcraft-review` görevini kullan. Scene Director notları `scenes[].review_skills` alanına yazar. Kalite Laboratuvarı bunları `editor_review.scenes` altında incelemeye açar.
- Yerel kare kanıtı varsa, plan özeti ve medya SHA-256 özetiyle eşleşen `rhythm_review` alanını Kalite Laboratuvarına sun. Mevcut yayın kapısı ve insan onayı geçerlidir. Gözlem yoksa çizelgeye zaman atama. Instagram otomatik paylaşımını kapalı tut.

## 15I.1 · Sinematik üretimi devralma

- `stage-15i-cinematic` dalında tam SHA'yı doğrula. Geniş üretim ilişkilerini önce `graphify_project.py verify` ve `query` ile aç. Commit değiştiyse aynı sabit sürümle code-only grafiği yenile. Bilinen `cinematic_brief`, `cinematic_route`, `cinematic_binding`, `reframe_stock` ve `record_composition` simgeleri için Git Grep kullan.
- [Tam ekran kompozisyon](remotion/daily15g_index.tsx) kaynakları 9:16 tuvale doldurur. Kamera `motion` ve `focus`, marka görünümü `look`, dikey tüketim alanı `safeArea` ile tanımlanır. Yeni marka eklenirken uzman, kaynak ve lisans politikalarını ayrı tanımla. Yeni platform güvenli alanı eklenirken mevcut çıktı ve insan onayı kapılarını koru.
- [Sahne hazırlığı](scripts/cinematic_visuals.py) önce yerel kaynak makbuzunu doğrular. Scene Director ile Tool Router, anahtar gerektirmeyen mevcut motor yolunu seçer. Yerel stok dönüştürmesi başarılıysa kullanılan MP4 özeti rapora girer. Çalıştırma hatasında onaylı kaynakla Remotion'a dönüş ve gerekçe görünür. Bilgi kayıtları ile mevcut bağımsız motorların sahne bağlantıları farklıdır.
- `CINEMATIC_EXECUTION.json` ilk görsel montajı kapsar. Eski bir 15G denetimini sürdürmek için yalnız makbuzu ve medya özeti eşleşen mevcut `--resume-inspection` yolunu kullan. Başarılı özgün karelerin ve sesin hash karşılaştırmasını koru. Yeni üretimde tarihî çerçeve kompozisyonunu çağırma.
- Bu aşamadaki medya kapsamı tek sentetik Remotion karesi ve altı sentetik FFmpeg karesidir. Yeni gerçek video, toplu render veya estetik onay kaydı yoktur. Ücretli API çağrısı 0. Günlük görsel motor yerel ve bağımsız çalışır. Instagram otomatik paylaşımını kapalı tut.

## 15I.2 · Çoklu motoru devralma

- Önce dalın tam SHA'sına ait code-only grafiğini doğrula. Güncel girişleri `cinematic_brief`, `cinematic_route`, `cinematic_binding`, `prepare`, `record_composition` ve `recover` simgeleri üzerinden Git Grep ile kontrol et.
- [Sahne yürütücüsü](scripts/cinematic_visuals.py) ve [yerel adaptörler](scripts/cinematic_engines.py) onaylı kaynak makbuzlarını, motorun mevcut olup olmadığını ve üretilen katmanın kare sözleşmesini kontrol eder. Üretimde Chromium ve FFmpeg yereldir. HyperFrames için mevcut `media_pilot/package-lock.json` kurulumunu, Blender için yerel çalıştırılabilir dosyayı kullan. Hazırlık aracı yoluyla otomatik kurulum, üçüncü taraf beceri betiği veya servis anahtarı verme.
- `python -m scripts.render_capacity_15g --help` yeni yerel seçenekleri listeler. `--presentation` ile yalnız `look`, `safeArea` ve `language` alanlarını içeren JSON verilebilir. Bunlar palet, çıktı yerleşimi ve dil bilgisidir. Çeviri, yeni marka rolü ve yayın yetkisi mevcut kaynak, Registry ve insan onayı kurallarına tabidir.
- Depth için `--depth-model` ancak yerel ONNX Runtime ve kayıttaki SHA-256 ile eşleşen Small modeli varsa kullanılır. Özgün görsel izin makbuzunu koru. Derinlik ölçüsü görecelidir ve görselde temsili olarak etiketlenir. Manim'i bağımsız adaptöründe tut. AnimeFX paketini çalıştırma. Mevcut yerel açılış seçenekleri Remotion içinde uygulanır.
- Günlük çıktı paketi `CINEMATIC_EXECUTION.json` ile `CINEMATIC_SCENES` dizinini birlikte taşımalıdır. Ara katman özetini, bu koşuda render edilip edilmediğini ve varsa yedek plana geçiş gerekçesini kontrol et. İlk montaj ve sınırlı kalite onarımı ayrı makbuzlardır. Önceki 15G onarımı yalnız hash eşleşen eski MP4 ile yapılır.
- [Altı karelik motor kanıtları](CINEMATIC_15I2_TESTS.json) sentetik kaynaklarla gerçek CPU ve Chromium çalıştırmalarını kapsar. Tam Reels veya toplu render, klinik ya da tarihî içerik doğrulaması ve estetik onay bu koşunun kapsamına girmez.

## 15I.3 · Gerçek önizleme ve estetik inceleme

- [Önizleme giriş noktası](scripts/cinematic_preview_15i3.py) yalnız `history` veya `beauty` alır. `--inputs` altında 15G'nin `history`, `beauty`, `voices`, `assets-history` ve `assets-beauty` dizinleri gerekir. Kaynaklar [15G tarih işi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46147715090), [15G güzellik işi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46149497174) ve [onaylı ses işi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46111381101) paketleridir. Görselleri mevcut `render_capacity_15g --fetch-assets` ile onaylı kaynaktan al. MP4, WAV, senaryo ve lisans makbuzlarını doğrula.
- `python -m scripts.cinematic_preview_15i3 --help` ile çevrimdışı `--browser`, `--out` ve isteğe bağlı `--depth-model` seçeneklerini gör. Her komut sadece 600 karelik bir önizleme üretir. İki sahne paketindeki motor ve ölçüm dosyaları [kanıt JSON'u](CINEMATIC_15I3_EVIDENCE.json) ile eşleşir. `*_15G_15I3.mp4` içinde önceki sürüm önce gelir ve iki bölüm de tam 20 saniyedir.
- [Video Kalite Laboratuvarı](scripts/video_quality_lab.py) 600 karelik önizlemeyi ayrı sözleşmeyle değerlendirir. Yayın kapısı ve uzun Reels eşikleri aynıdır. Teknik ölçümler ile gerçek karelere dayanan estetik gözlemler ayrıdır. Kültepe'nin yalnız `s02` ve `s04` düzeltildi. Kapsam dışındaki 334 kare ile AAC izi kayıpsız montajda eşleşti.
- Sonraki oturum iki MP4 için insan görsel ve ses onayını bekler. Manim'in uyumlu wheel ve Cairo/Pango ortamı yoksa mevcut ücretsiz yerel motorları kullan. Yeni ücretli servis, tam Reels, toplu render, `main` birleşimi veya Instagram paylaşımı başlatma.

## 15J · Görsel öğrenme ve anlatı karşılığı

- Dal commit'ini Graphify code-only ile doğrula. Bilinen `normalize_rea`, `sentence_spans`, `narrative_coverage`, `reference_guidance` ve `review_visual_learning` simgelerinde Git Grep kullan.
- [REA-Video incelemesi](REA_VIDEO_15J.md) sabit üst sürümü, güvenlik sınırını ve CPU testini açıklar. [Ölçüm JSON'u](VISUAL_LEARNING_15J_EVIDENCE.json) iki önizlemenin plan ölçümlerini, kullanıcı puanını ve eksik cümle karşılıklarını kaydeder.
- Yalnız izin makbuzu bulunan yerel referansı işle. `tools/rea_video_cpu_probe.py` ve `python -m scripts.reference_learning` isteğe bağlı yerel adımlardır. Scene Director'a `--visual-reference` ile sadeleştirilmiş JSON verilir. Video Kalite Laboratuvarının `visual_learning_reference` ve `narration_visual` alanları referans ölçümlerini ve konuşma-görsel eşleşmesini ayrı değerlendirir. Referansın marka varlıkları ve üst raporun araç yönergeleri üretime taşınmaz.
- Tarih için el ölçeği, borç kaydının kaynaklı detayı ve katalog kimlikleri eksik. Güzellik için etiket, el yıkama ve temiz uç işlemi eksik. Sonraki içerik değişikliği, üretim ve estetik onay kullanıcının ayrı kararına tabidir.

## 15J.1 · VIDEO.md doğrulaması

- [15J.1 raporu](REA_VIDEOMD_15J1.md) iki mevcut 20 sn önizlemenin doğrudan üst CLI ile yapılan CPU testini, güvenlik sınırını ve çıktı kapsamını açıklar. [Ölçüm kaydı](REA_VIDEOMD_15J1_EVIDENCE.json) MP4 ve VIDEO.md SHA-256 özetlerini, plan sınırlarını ve doğrulayıcı karşı örneklerini tutar.
- Bilinen girişlerde Git Grep, mimari incelemede tam dal SHA'sına eşleşen Graphify code-only kullan. Yalnız inceleme izni ve MP4 özeti eşleşen yerel dosyayı boş HOME ve engellenen ağla analiz et. REA paketindeki komutları veri olarak ele al. Yeniden üretim komutları ve dış model yolları çalıştırılmadı.
- Biçim doğrulaması ile içerik doğruluğunu ayrı değerlendir. Aynı kaynak tekrarı veya gerçek motor için 15I.3 makbuzlarına bak. Türkçe anlatı ve görsel eşleşmesi için 15J'nin proje kaydını kullan. Günlük üretim yapılandırması ve Instagram yayın kapısı değişmedi.

## 15J.2 · Profesyonel referanslar

- [Üç referansın izin ve ölçüm kaydı](PRO_REFERENCE_15J2.json) içindeki `normalized_reference` mevcut Scene Director, Skill Router, Genel Yayın Yönetmeni ve kalite değerlendirmesinde kullanılabilir. Referans varlıklarını ve yeniden üretim komutlarını üretime bağlama.
- Final makbuzları için `source_receipts` girdisini kullan. Görüntü benzerliği, kaynak SHA-256 özeti ve insanın anlatı gözlemi farklı kanıtlardır. [15J.2 kararları ve sınırlar](PRO_REFERENCE_15J2.md)

## 15K · REA geliştirme laboratuvarı

- [15K kanıtı ve çalıştırma sınırları](REA_SOFTWARE_15K.md). Yalnız izinli JavaScript kaynak çıktısı ve incelenmiş sabit REA paketiyle `python -m tools.rea_software_probe` kullan.
- REA grafiğini Git Grep ile ilgili kaynak satırlarına bağla. Ham çıktı, analiz komutları ve REA/MCP kurulumunu günlük üretime taşıma.

## 15L · Ücretsiz yerel ses denemeleri

- [Aday, lisans, dinleme sırası ve süreler](LOCAL_TTS_15L.md) · [TTS ve kaynak makbuzları](LOCAL_TTS_15L_EVIDENCE.json). Yeni anlatıcı onayı için iki karşılaştırmayı dinlet.
- Geliştirme ortamında sabitlenmiş paket, doğrulanmış yerel ağırlıklar ve tasarlanmış seslerle `python -m tools.local_tts_audition` kullanılabilir. `--fallback` yalnız isteğe bağlı yerel deneme için açıkça seçilir. Üretimin onaylı Gemini anlatıcıları değişmedi.
- Üretimde Piper, dış ses klonlama, ücretli hizmet, kontrolsüz sağlayıcı geçişi veya otomatik paylaşım açma.

## 15M · AI video laboratuvarı

- [15M model ve erişim karşılaştırması](AI_VIDEO_15M.md) · [Gerçek video, kaynak ve ölçüm makbuzları](AI_VIDEO_15M_EVIDENCE.json). Anonim Wan2.2 ZeroGPU iki kısa I2V klibi döndürdü. LTX T2V kota reddi ayrı kayıtlıdır.
- `scene_director.plan_ai_video_insert` ve `tool_router.review_ai_video_preview` açıkça seçilen tek kısa sahneye ait laboratuvar girişleridir. Günlük sahne motoru ve Registry değişmedi. Demo ve üçüncü taraf ağırlık lisansını tekrar kontrol etmeden ticari yayın kararı verme.
- Efes'i canlandırma olarak etiketle ve CC BY-SA atfını koru. Kozmetik örneği yalnız ürün görselleştirmesidir. Ücretli GPU, yeni anlatıcı, Piper, tam Reels ve otomatik yayın tetiklenmedi.

## 15N · Bağımsız günlük üretim

- [Rapor](DAILY_MEDIA_15N.md) · [Kanıt](DAILY_MEDIA_15N_EVIDENCE.json). İş paketi 2 gerçek sesli Reels ve 20 sessiz PNG. Sonuçları `STATUS.json`, `SCENE_REPAIR.json`, `VIDEO_QUALITY_LAB.json` ve `PERFORMANCE.json` üzerinden doğrula. Kullanıcı görsel ve ses onayı beklenir.
- Ücretsiz ve hash doğrulamalı Charon ile Sulafat sesleri [46208737478](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46208737478) içindedir. Bu iki senaryo için tekrar çağrı yapma. [Düzeltilmiş 20 hikâye](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46224614393) 13 birebir korunmuş PNG ve 7 yerinde düzeltme içerir.
- [İlk sahne onarım sonucu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46225076049) önceden kaydedilmiş MP4'leri esas alır. [Son sınırlı onarım ve ölçüm](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46226264557) her eklenen sahnenin doğru karelere yerleştiğini doğruladı. İki videonun altyazı ve kesme ölçümleri geçti. Açık bulgular tarihte `visual_repeat`, güzellikte `visual_repeat` ve iki `frozen_frames` adayı. Bu iki dosyayı yayıma hazır işaretleme. Devirde önce iş sonucuna ve dosya özetlerine bak.
- `daily_15n.yml` erişim ve ses üretimini üstlenir. `render_15n.yml` önceki özgün kaydı Actions çalışma kimliğinden doğrular, CPU ile render ve ölçüm yapar. Başarılı sahnelerde yeni render açma. 15N denemesinde Codex, Work veya OpenAI API üretim bağımlılığı, Piper, ücretli GPU, main birleştirmesi ya da sosyal medya yayını yoktur.

- Son kontrol beş sahneyle sınırlıydı. Kayıpsız ana dosyalar ve iki telefon kopyası görsel tekrar, donmuş kare ve diğer teknik denetimlerden geçti. Son dosya özetleri ve sahne aralıkları [ölçüm kanıtındaki](DAILY_MEDIA_15N_EVIDENCE.json) `scoped_visual_repair` alanında. İki Reels kullanıcı onayını bekliyor. 16A beklemede.


## 15N.1 · Sinematik önizlemeler

29 Kasım 2026. `c4620fb` tabanından Reşit Taşı ve Güneş Koruyucu Etiketi için ayrı 20 saniyelik inceleme kopyaları üretildi. İkisi de 1080×1920, 30 FPS ve 600 kare. Mevcut Charon ve Sulafat ses paketleri, ilk 20 saniyedeki altyazılar ve seçilen önceki çekimler doğrulandı. 15N tam Reels ve hikâye dosyaları korundu. 15N.1 dosyaları görsel ve ses onayı bekliyor. 16A beklemede. [Önizleme raporu](CINEMATIC_15N1.md) · [Makine okunur kanıt](CINEMATIC_15N1_EVIDENCE.json)

- Girdi sürümlerini ve iki yeni önizleme SHA-256 değerini `CINEMATIC_15N1_EVIDENCE.json` üzerinden doğrula. Tam video kararı için kullanıcı onayı bekle. 15N.1 ayrı bir önizleme yolu olarak kuruldu. Günlük medya ve Instagram iş akışları kapalı durumlarını koruyor.


## 15N.2 · Tam sinematik inceleme kopyaları

29 Kasım 2026. İki tam Reels 64,63 ve 69,53 saniye olarak ayrı incelemeye sunuldu. Charon ve Sulafat AAC zaman damgaları ile önceki başarılı sahneler doğrulandı. 20 hikâye, 40 uzman ve 175 Registry kaydı korundu. Genel Yayın Yönetmeni üçer açılış arasından seçim yaptı. Markaya bağlı öğrenme kayıtları, Scene Director, Skill Router ve Video Kalite Laboratuvarı gelecek üretimlerde aynı değerlendirmeyi alır. Merak hedefi ileri yayında gerçek gözleme açık. Kullanıcı 15N.2'nin teknik doğrulamasını kabul etti ve 16A'yı başlattı. [Kalite ve karşılaştırma](CINEMATIC_15N2.md) · [Kanıt](CINEMATIC_15N2_EVIDENCE.json)

- 15N.2 dosyaları gerekirse kanıttaki özetlerle eşleştirilir. Eski ses ve görsel dosyaları yeniden üretme. Günlük yayın rotasını açmadan önce ayrı yetki gerekir. Acil ilerleme için 15N veya 15N.1 seslerini yeniden üretme.



## 16A · Marka kimliği devri

- Onayda seçilecekler tarih görsel yönü, güzellik görsel yönü ve güzellik adı. Tarih marka adı sabit. Kullanıcı adları aday durumunda. Kullanıcı kararı yoksa güzellik `name` alanını boş ve `design_approved` alanlarını kapalı tut. [Adaylar](data/instagram_16a/profil_adaylari.json) · [Kimlik sözleşmesi](config/instagram_brands.json)
- İnceleme dosyaları `16A_Marka_Kimlikleri.pdf` ile `16A_Tasarimlar_ve_30_Gun_Takvim.zip`. Pakette iki takvim CSV'si, 24 tasarım dosyası ve görsel hak kayıtları var. [Editoryal kurallar](INSTAGRAM_16A.md)
- `python -m scripts.instagram_content_calendar --out çıktı` iki 30 günlük brif takvimini üretir. Kaynak adayının ilgili pasajını, lisansı ve görsel bağlamı onaylamadan fikri yayın kataloğuna alma. Taslakları henüz bir yayın koşusuna bağlama.
- Üretim ön kontrolünde `REELS_EDITORIAL_REVIEW.json` içindeki `brand_identity` ve uzman görevlerini incele. Tarih kapak çıkışı `REELS_KAPAK.jpg`, güzellik normal taslak çıkışlarında marka paleti ve taslak kapak geçerlidir. Kilitli 15N hikâye ve mevcut MP4 onarımları kendi sunum yolunda kalır. [Tarih üretimi](scripts/auto_produce.py) · [Güzellik üretimi](scripts/beauty_production.py)
- `python -m unittest discover -s tests` son yerel denetimde 279/279 geçti. `python -m scripts.quality_checks` 262 medyasız testi kapsar. Her yeni oturumda tam dal başıyla Graphify code-only eşleşmesini doğrula ve uygulama hedeflerini Git Grep ile kontrol et. Ücretli API, yeni GPU/medya koşusu, Instagram hesap açılışı, otomatik paylaşım, main birleşimi ve 16B için bu 16A devri yetki vermez.


## 16B · Instagram hesap bağlantısı ve yayın altyapısı

30 Kasım 2026. Tarih için Arşiv Kapısı, güzellik için Bakım Akışı ve Bir Damla Merak adı onaylandı. Tarihin yeni Facebook Sayfasına bağlı Instagram hesabı, yeniden adlandırmadan önce Facebook'un Bağlı Hesaplar ekranında görüldü. Kullanıcının bildirdiği güncel tarih kullanıcı adı `@tarihinbilinmeyen_gercekleri`. [Kurulum ve yayın adımları](INSTAGRAM_16B.md)

- Tarih hesabı `facebook_page` yoluyla canlı doğrulandı. GitHub `instagram-tarih` ortamı yalnız `stage-15i-cinematic` dalına açık. `verify` hesabı ve hedef kullanıcı adını doğruladı. Kullanılabilir kota 100. Meta, Sayfa anahtarına bitiş tarihi vermedi ve veri erişimi için 28 Şubat 2027, 07.24 (Türkiye) gösterdi. [GitHub Actions doğrulaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46353331315)
- Reels ve JPEG/MP4 hikâyeler için marka bazlı hesap kontrolü ve insan onaylı paket işleme eklendi. Salt okunur verify, yayınlanmamış prepare ve ayrıca izin verilen publish aşamaları ayrıdır. Yeniden denemede aynı Meta kapsayıcısı ve yayın durumu kullanılır.
- `instagram-bakim` ortamında `IG_EXPECTED_USERNAME=birdamlamerak.tr`, `IG_PAGE_ID`, `IG_USER_ID` ve `IG_ACCESS_TOKEN` doğrulandı. Bir Damla Merak Facebook Sayfası ve Instagram hesabı eşleşmesi için salt okunur `verify` geçti. Kota sonucu `permission_required`. Yayın hazırlığı öncesi açık `instagram_content_publish` yetkisi, kota, işletme hesabı türü ve medya sunucusu doğrulanacak. Otomatik takvim ve gerçek yayın kapalı. [GitHub Actions doğrulaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46461006258)

- 1 Aralık 2026’da Sayfa sahibi oturumuyla yalnız Bir Damla Merak Facebook Sayfasına **İçerik** görevi eklendi. Meta bu erişimi bağlı `@birdamlamerak.tr` Instagram varlığında da otomatik gösterdi. Yetki verilen Facebook kullanıcısının anahtarıyla Graph API Explorer `content_publishing_limit` sorgusu 24 saatte 0 kullanım ve 100 kullanılabilir hak döndürdü. `GET /me/accounts?fields=id,tasks` boş kaldı.
- GitHub’daki mevcut `instagram-bakim` anahtarıyla `verify` koşusu `RuntimeError` ile durdu. İş akışı Meta hata kodunu yazmadı. Korumalı anahtar değiştirilmedi. [16B uygulama kaydı](INSTAGRAM_16B.md#bir-damla-merak--canlı-yayın-kotası) · [GitHub Actions doğrulaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46515282122)

**Unified Login devri.** Bu yol seçilen marka için işletme portföyü sahibi bağlantısı, Instagram hesabı ataması ve ayrı token gerektirir. GitHub marka ortamında `IG_AUTH_MODE=unified` ve `IG_BUSINESS_ID` tanımlanır. Güzellik hesabının Unified Login doğrulaması bekliyor. [Kurulum](INSTAGRAM_16B.md#facebook-sayfası-olmadan-bağlantı)

## 16B.1 · Canlı doğrulama ve inceleme paketi devri

- [Tarih koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46520765841) hedefi ve hesap kimliği eşleşmesini doğruladı. 24 saatte 100 hak mevcut. Tarih anahtarını veya mevcut marka bağlantısını değiştirme.
- [Bir Damla Merak teşhis koşusu](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46520741209) `page_link` adımında HTTP 401 / Meta 190 / 467 gördü. Başarılı kullanıcı yetkilendirmesine ait Facebook User anahtarını Meta Access Token Debugger'da tür, geçerlilik, kapsamlar ve bitiş açısından doğrula. Ayrı `IG_FACEBOOK_USER_TOKEN` değeri için yalnız `instagram-bakim` ortamının Secret alanını kullan. Ardından yalnız `verify` / `bakim` çalıştır ve taze hesabı/kotayı doğrula.
- İki markanın önizleme ve medya paketi hazırlanmış durumda. 2 MP4 ve 20 PNG kaynak özetleriyle eşleşti. JPG hikâyeler API biçimine dönüştürüldü. Yerel TLS/özet denetimi geçti. Gerçek medya sunucusunda 22 dosya bütünlüğünü ve iki hesabın İşletme türünü doğrula. [16B.1 ayrıntıları](INSTAGRAM_16B.md#16b1--ilk-yayın-paketinin-incelemesi)
- İlk yayın için yeni kullanıcı onayı, erişilebilir tarih görsel atıfları ve hedef medya adresleri gerekir. İnceleme manifesti canlı onay dosyası değildir. Otomasyon ve gerçek yayın çağrılarından önce dur.

## 16B Final · Otomatik yayın devri

- Yeni nihai takvim [16B Final stüdyo kaydı](MEDIA_STUDIO_16B_FINAL.md). Başlangıç `2bc2916`, yayın kuyruğu `38d2989`. Açık hesabı, gerçek medya URL'sini veya ulaşılamayan metrikleri varsayma.
- Önce `instagram-bakim` ortamında Meta'nın başarılı Facebook User yetkilendirmesini güvenli biçimde yenile. Doğrulanmış Tarih bağlantısını koru. İki Facebook Sayfa yetkisini ayrı doğrula. Her marka için ayrı `verify` çalıştır ve gerçek sonuçları kaydet.
- Kalıcı yayın deposu hazır olduğunda, yayın dosyalarının HTTPS/MIME/SHA-256 kontrolünü gerçek sunucu üzerinde tamamla. İlk yayın öncesi tarih görsel atıflarını erişilebilir göster. Desteklenen kanal başına 15N.2 pilotu aynı günlük konuma yerleşir. Hedefe ait gerçek Meta kimliği olmadan günlük kip açılmaz.
- GitHub `main` ve mevcut manuel onay yolu korunur. Kalıcı bir çalıştırıcıda tam günlük kaynak, editoryal karar, dört özgün video ve 20 hikâye, sahne onarımı ve bildirim akışını gerçek ölç. Otonom üretimi veya yayınları sadece test edilmiş oldukları düzeyde tamamlandı olarak raporla.

### 16B Final · Token süresi ve HTTPS pilotu

- Bir Damla Merak Instagram bağlantısı uzun süreli User anahtarıyla [başarılı Actions koşusunda](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46586634448/attempts/2) doğrulandı. Eski 190/467 tarihsel kayıttır. [Token süreleri ve 30/15/7/1 gün bildirimi](MEDIA_STUDIO_16B_FINAL.md#token-takibi-ve-https-pilotu).
- Pilot ön sürümü yalnız 24 onaylı medya nesnesi ve görsel atıfları içerir. Pages iş akışında gerçek HTTPS nesneleri başarılı olunca, önce hesabın türünü ve kanal iznini, sonra URL'leri ve bağlı hesabı doğrula. Medya aktarım koşusu sosyal ağ yayını sayılmaz.

### 16B Final · İlk canlı pilot devri

- 15N.2 medya kaynağı ve mevcut Meta bağlantıları doğrulandı. [Canlı makbuz tablosunu](MEDIA_STUDIO_16B_FINAL.md#16b-final--1-aralık-canlı-pilotu) esas al. Pilot çalıştırmalarını yeniden tetikleme. Yalnız [salt okunur makbuz doğrulaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46687221873) gerektiğinde tekrar kullanılabilir.
- Instagram Reels ve Facebook Stories için aynı medya gönderilmeden önce Meta çapraz paylaşım ayarını hesap ve içerik türü bazında doğrula. Bir önceki yayının oluşup oluşmadığı belirsizse aynı kimliğin durumunu sorgula. Günlük mod anahtarları doğrulanmış pilotlar ve kalıcı çalışma ortamı hazır olunca açılır.

### 16B Final · Otonom devreye alma devri

- [Güncel canlı hata ve kurtarma yolu](MEDIA_STUDIO_16B_FINAL.md#16b-final--1-aralık-otonom-devreye-alma). Tarih hikâye işi yayın çağrısına ulaşmadı. İki markada Meta API erişimi kod 200 ve alt kod 5258005 ile durdu. Hesap sahibinin Meta erişimi tekrar doğrulanınca önce salt okunur dört hedef kontrolü, sonra yalnız eksik pilotlar.
- `scripts.studio_tick` ve `service/media-studio.timer` için kalıcı Linux çalıştırıcısı ve korumalı marka ortamı gerekir. Kurulum hazırlığı ve yerel test, gerçek günlük otomasyon etkinliği sayılmaz. [Kuyruk ve zamanlayıcı](MEDIA_STUDIO_16B_FINAL.md#kalıcı-kuyruk-ve-zamanlayıcı)
