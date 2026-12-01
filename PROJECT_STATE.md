# Proje durumu

30 Kasım 2026. Etkin çalışma dalı `stage-15i-cinematic`. 15N.2'nin teknik kabulü `5a59a7b` medya tabanına dayanır. 16A kimlik entegrasyonu ve takvimleri `bac2051` ile kaydedildi. Logo ve güzellik adı kullanıcı tarafından onaylandı. Tarih için Facebook Sayfası ve güncel Instagram kullanıcı adı, GitHub Actions üzerinden canlı Meta API ile doğrulandı. [16B durumu](#16b--instagram-hesap-bağlantısı-ve-yayın-altyapısı). Eski pilot sonuçları aşağıda kendi commit'leriyle kayıtlıdır.

## Korunan altyapı

| Alan | Durum |
| --- | --- |
| Uzmanlar | Tarih ve güzellik için 20'şer ana rol. Tarih yapılandırmasında ayrıca dört yardımcı 3D görev modülü bulunur. Genel Yayın Yönetmeni konuya göre uzman seçer. |
| Multi-LLM | Gemini → Cloudflare Workers AI → OpenRouter Free. Ortak önbellek, kota, sınırlı tekrar ve başarısız görev kuyruğu korunur. Cloudflare yazılım sınırı 9.000 nöron/gün, OpenRouter sınırı 40 deneme/gün. NVIDIA NIM ve Groq kapalı. [Yönlendirme ayrıntıları](config/MULTI_LLM.md) |
| Editoryal öğrenme | Her pilotta render öncesinde 5 açılış ve 3 senaryo değerlendirildi. Eşik 85/100. Piri Reis 86, güzellik 100 aldı. Bu puan editoryal indekstir. Kaynak, lisans ve insan onayı ayrı kapılardır. [Araştırma](config/REELS_ARASTIRMASI.md) · [Kurallar](config/reels_playbook.json) |
| Ses ve görsel | Tarihte onaylı Charon, güzellikte onaylı Sulafat. Güzellikte mevcut Nano Banana görseli, tarihte 10 arşiv görseli ve atıfları kullanıldı. Piper kullanılmaz. |
| Render ve denetim | Remotion, HyperFrames, Three.js, GSAP, Blender, FFmpeg, Faster Whisper Small CPU INT8, Earshot, CC0 uisfx, OpenCV ve PySceneDetect iki pilotta ilgili işlerde doğrulandı. Real SFX tasarımından yararlanıldı. Üst depo betikleri çalıştırılmadı. [Araçlar ve lisanslar](media_pilot/ARACLAR.md) · [İsteğe bağlı araçlar](config/MOTION_TOOLKIT.md) · [Animasyon](config/EDITORIAL_ANIMATION.md) |
| Yayın ve maliyet | Otomatik Instagram paylaşımı kapalı, insan onayı zorunlu, ücretli servisler kapalı. İki markalı günlük seri üretim yetkilendirilmedi. Mevcut haftalık tarih taslak takvimi ayrı bir akıştır. |

## Kayıtlı medya doğrulaması

[Actions 45828936221](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45828936221) üç başarılı iş içerir. 128 medyasız Python testi ve 15 medya testi toplam **143/143** geçti. JavaScript **2/2**, Remotion tip kontrolü başarılı. Render iki Linux CPU işinde, 4 mantıksal çekirdek ve yaklaşık 16 GiB RAM ile yapıldı. Render adımı yalnız yerel döngü arayüzüne erişebildi. İki rapor 0 ücretli çağrı ve otomatik yayın kapalı sonucunu verir. Her final MP4'ün SHA-256 özeti arşivdeki `FINAL_QA.json` ile eşleşti. İki final de 1080×1920, 30 fps, H.264/AAC ve `human_review_required` durumundadır.

| Ölçüm | Tarih · Piri Reis | Güzellik · Nemlendirici için doğru an |
| --- | ---: | ---: |
| Süre | 67,60 sn | 71,80 sn |
| Ana render duvar saati / CPU süresi / tepe süreç ağacı RSS | 285,00 sn / 288,79 CPU-sn / 4.090 MiB | 133,75 sn / 339,47 CPU-sn / 1.805 MiB |
| Özel sahneler | HyperFrames kolajı 17,46 sn, kesintisiz Three.js/GSAP Atlas kamerası, 2 yerel 2.5D kâğıt katmanı | Blender cilt kesiti 36,28 sn ve 96 kare, İki Three.js/GSAP makro sahnesi 14,41 ve 14,80 sn |
| Türkçe ASR kelime hata oranı, önce → sonra | %7,75 → %7,04 | %4,17 → %4,17 |
| Ortalama altyazı başlangıç farkı, önce → sonra | 96,0 → 66,4 ms, 25/25 eşleşme | 16,2 → 17,9 ms, 47/47 eşleşme |
| Gerçek ses tepesi, önce → sonra | −1,23 → −4,19 dBTP | −0,81 → −1,27 dBTP |
| PySceneDetect belirgin kesmeler, önce → sonra | 2 → 4 | 5 → 5 |
| OpenCV örnek kare keskinlik göstergesi | 2.473,882, aynı | 1.440,492, aynı |
| VMAF | Ölçülmedi, libvmaf yok | Ölçülmedi, libvmaf yok |

Ortalama altyazı farkı ASR zamanlarıyla karşılaştırıldı. OpenCV göstergesi estetik puan değildir. PySceneDetect yalnız sabit eşikte bulduğu kesmeleri sayar. Her marka için özgün çizimli 5 saniyelik Remotion animasyonu ayrı çıktı olarak oluştu. Piri Reis 2.5D katmanları elle tasarlandı. Depth Anything V2 çıkarımı ve dış GeoJSON harita katmanı bu çalıştırmada kullanılmadı.

- [Tarih Actions paketi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45828936221/artifacts/15121762543) · [Güzellik Actions paketi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45828936221/artifacts/15121002356)
- İki pakette `FINAL_QA.json`, `PERFORMANCE.json`, tam MP4 ve `ONCE_SONRA.mp4` bulunur. Tarih paketinde arşiv atfı ve ayrı HyperFrames klibi de vardır. Actions saklama süresi 14 gündür.

## Açık işler

- İki pilotun insan editör tarafından görüntü, telaffuz, ses dengesi, tarihsel doğruluk ve güzellik iddiaları açısından son onayı.
- Günlük 3 tarih ve 2 güzellik Reels ile 20 hikâyenin birlikte gerçek yük deneyi. Ölçülen montaj, foley ve miks süreleriyle, aynı girdi tipleri için tek koşucuda yaklaşık 21 dakika hesaplanır. Bu tahmin araştırma, kaynak indirme, yeni anlatım, tekrarlar ve incelemeyi kapsamaz. Hikâye ölçümü marka başına tek yerel tasarım örneğidir.
- VMAF ancak libvmaf destekli bir makine ve hizalı referans bulunduğunda ölçülebilir. Freesound ticari işte kapalıdır. İsteğe bağlı araçların durumu ve lisansları [katalogda](config/MOTION_TOOLKIT.md) kayıtlıdır.
- Actions giriş paketlerinin süresi dolmadan onaylı dosyalar, özetleri ve kaynak/izin kayıtları kalıcı erişimde tutulmalı. Uygulama adımları [HANDOFF.md](HANDOFF.md) içindedir.

## Skill ve gizli bilgi güvenliği

26 Kasım 2026. [Skill Security Actions](.github/workflows/skill_security.yml), PR'larda ve `main` dalına gönderimlerde üretimden ayrı çalışır. Cisco Skill Scanner 2.3.2, Git'e kayıtlı `SKILL.md` paketlerini statik ve davranışsal analizle denetler. Depo kuralları yaygın dış bağlantı komutlarını, özyinelemeli silme ve kabuğa borulanan komutları ek olarak engeller. Gitleaks 8.30.1, geçerli commit'ten erişilen Git geçmişini tarar. NVIDIA SkillEvaluator 1.2.1 değerlendirildi. Statik taramaları mevcut kontrollerle örtüştüğü ve canlı değerlendirme ayrı sağlayıcılar ile çalışma ortamı gerektirdiği için eklenmedi.

Taramalar ve altı güvenlik testi ağsız Linux ağ alanında çalışır. Skill dosyaları veri olarak okunur. Üretim API anahtarları tarayıcılara verilmez. Beş eski Actions önbellek etiketi, içerikleri doğrulandıktan sonra yalnız ilgili geçmiş eşleşmenin kimliğiyle istisna edildi. Statik denetim tek başına bir Skill'in güvenliğini garanti etmez.

- [Cisco 2.3.2 ve Apache-2.0 lisansı](https://pypi.org/project/cisco-ai-skill-scanner/2.3.2/) · [NVIDIA 1.2.1 ve Apache-2.0 lisansı](https://github.com/NVIDIA/SkillEvaluator/tree/v1.2.1) · [Gitleaks v8.30.1 ve MIT lisansı](https://github.com/gitleaks/gitleaks/tree/v8.30.1)

## Bağımlılık ve Actions izin güvenliği

26 Kasım 2026. [Dependency Security Actions](.github/workflows/dependency_security.yml) PR, `main` gönderimi ve haftalık tetikleyicide çalışır. Mevcut Cisco ve Gitleaks iş akışı korunur.

| Araç | Depodaki karar |
| --- | --- |
| pip-audit 2.10.1 | Linux/Python 3.12 için, beş uygulama gereksinim dosyasının ortak çözümü ve iki karma sabitli tarayıcı listesi PyPI açık kayıtlarına göre taranır. Uygulama paketleri kurulmaz. Sabit Git revizyonlu Earshot'ın kayıtlı PyPI bağımlılıkları çözülür. Earshot kaynak kodu bu taramanın kapsamında değildir. [PyPA](https://github.com/pypa/pip-audit) |
| npm audit | Ana proje ve `media_pilot` kilitleri, paket kurmadan ve yaşam döngüsü betiği çalıştırmadan npm kayıt hizmetine karşı denetlenir. [npm belgeleri](https://docs.npmjs.com/cli/v11/commands/npm-audit/) |
| Dependabot | Pip, iki npm dizini ve GitHub Actions için haftalık güncelleme PR'ları yapılandırıldı. Karma sabitli iki denetim listesi elle güncellenir. [Ayarlar](.github/dependabot.yml) · [GitHub belgeleri](https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference) |
| Trivy | Bağımlılık ve gizli bilgi taramaları mevcut araçları tekrar eder. Kapsamda yayımlanan konteyner veya Kubernetes yoktur. Eklenmedi. [Trivy](https://github.com/aquasecurity/trivy) |
| Semgrep CE | Uygulama kodu için SAST sunar. Bu aşamanın kapsamı bilinen bağımlılık açıkları ve Actions izinleri. Harici kural paketi yüklenmedi. [Semgrep](https://github.com/semgrep/semgrep) |
| OpenSSF Scorecard | Depo uygulamalarını ve izinleri puanlar. Bu ihtiyaç, puan yayınlamayan ve yazma yetkisi istemeyen yerel Actions izin denetimiyle karşılandı. Eklenmedi. [OpenSSF Scorecard](https://github.com/ossf/scorecard) |

Başlangıç npm raporunda ana kilitte 16 paket bulgusu, Python raporunda Pillow 12.3.0 için 42 açık kaydı vardı. Remotion ailesi 4.0.547, Zod 4.6.7 ve Pillow en az 13.0.0 sürümüne alındı. Son taramalarda her iki npm kilidi ve seçilen Python bağımlılıklarında bilinen bulgu kalmadı. Uygulama kaynak kodu ve mevcut 40 uzman korunur. Bu aşamada medyasız Python, JavaScript ve tip kontrolü çalıştırıldı. Yeni sürümlerle 15 medya testi ile üretim tekrarına girilmedi.

19 iş akışı izin açısından denetlenir. Kullanılmayan üç işin depo yazma yetkisi kaldırıldı. İki kayıt işinin `contents: write` yetkisi olay ve iş koşuluna bağlı olarak dar kapsamda kalır. Günlük üretim çağrısı adlandırılmış sır alanlarıyla sınırlıdır ve onaylı demo bunları almaz. Bağımlılık işi yalnız okuma izniyle ve sağlayıcı anahtarları olmadan çalışır.

Depo geçmişi ve iki Skill klasöründe açık lisans kaydı bulunamadı. Her iki Skill alanı `LicenseRef-No-License-Granted` olarak kaydedildi. Bu kayıt mevcut lisans durumunu belirtir ve yeni dağıtım izni vermez. [GitHub lisans açıklaması](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository) · [Agent Skills alan tanımı](https://agentskills.io/specification#license-field)

## Bağlam ve terminal çıktısı

26 Kasım 2026. [Yerel çıktı aracı](scripts/context_output.py) üçüncü taraf hook, MCP sunucusu, model veya API kullanmadan Python ile çalışır. [Kalite iş akışı](.github/workflows/tests.yml) başarılı unittest kayıtlarını gruplandırır ve tam logu yedi gün saklar. Başarısız ve tamamlanmamış loglar olduğu gibi gösterilir. Kaynaklar, URL'ler, sayısal değer taşıyan satırlar, sağlık uyarıları ve tanılama metni korunur. Aynı devir belgesinin birebir kopyaları yalnız açık dosya listesi üzerinde bir kez gösterilir ve tekrarların dosya yolu kalır.

| Araç | Lisans, platform ve karar |
| --- | --- |
| RTK OSS 1.2.1 | Ölçülen OSS paketi Apache-2.0. Tam sürümün motoru ayrıca BUSL-1.1. Codex ve Gemini CLI hook desteği üretici belgesinde var. Bağımsız CLI, Actions koşucusunda da çağrılabilir. Work içinde SHA-256 doğrulanmış ikiliyi yalnız tekil komutlarda telemetri kapalı denedik. `rtk test` görünümü tanılama, URL, sayısal ölçüm ve sağlık uyarısı bulunan deneme bloklarını göstermedi. Hook kurulmadı. [RTK](https://github.com/rtk-ai/rtk/tree/v1.2.1) |
| Context Mode 2.2.4 | Elastic License 2.0. Ücretsiz yerel MCP ve SQLite araması ile ayrı abonelikli Gateway sunar. Codex ve Gemini CLI entegrasyonları belgelidir. Çalıştırma aracı host kullanıcısının dosya ve ağ yetkileriyle çalışır. Bu depoda veya Work'te MCP, hook ve Gateway kurulmadı. Actions'ta test edilmedi. Belgelenen verimlilik üreticinin iş yüküne aittir. [Context Mode](https://github.com/mksglu/context-mode/tree/v2.2.4) |
| Planning with Files | MIT. Codex ve Gemini CLI desteği var. Markdown devir notları CI içinde de okunabilir. Otomatik yeniden ekleme hook'ları ek bağlam ve kalıcı durum yaratır. Mevcut PROJECT_STATE ve HANDOFF aynı ihtiyacı karşılıyor. [Planning with Files](https://github.com/OthmanAdi/planning-with-files) |
| Graphify | Apache-2.0. Codex/Gemini CLI eklentileri ve Actions'ta çalışabilecek yerel kod ayrıştırması bulunur. Karma belge ve medya dizininde çıkarım sağlayıcı kullanabilir. Kod gezinmesine yarar. Test logu denetimi için eklenmedi. [Graphify](https://github.com/Graphify-Labs/graphify) |
| Caveman | Apache-2.0. Codex ve Gemini CLI'de kısa yanıt tarzı ve yerel proxy seçenekleri belgelenmiş. Actions test logu için gereken birebir kanıt koruma koşulu doğrulanmadı. Proxy ve model yönlendirmesi eklenmedi. [Caveman](https://github.com/JuliusBrussee/caveman) |
| LLMLingua | Kod MIT, kullanılan model ağırlığı ayrıca incelenmeli. Yerel Python kitaplığı Actions'ta çağrılabilir. Bu sürüm için yerleşik Codex/Gemini CLI adaptörü doğrulanmadı. Model tabanlı metin elemesi kelime ve bağlam kaybına yol açabileceğinden kanıt loglarında kullanılmadı. [LLMLingua](https://github.com/microsoft/LLMLingua) |

Yerel ölçüm `88ba142` tabanındaki çalışma kopyasında, aynı girdiler kuyrukta tekrar kullanılarak yapıldı. `tiktoken 0.14.0 / o200k_base` yalnız metin gövdesini saydı. Bu sayım hesap kullanım limitini veya Codex/Gemini'nin gerçek oturum tüketimini ölçmez.

| Örnek | Ham → seçilen görünüm (bayt) | Ham → seçilen görünüm (token) | Token azalması |
| --- | ---: | ---: | ---: |
| Aynı çalışma ağacında `git status` → `git status --short --branch` | 300 → 104 | 71 → 22 | %69,0 |
| Gerçek 128 medyasız unittest kaydı | 22.388 → 4.104 | 5.138 → 986 | %80,8 |
| Önceki PROJECT_STATE ve HANDOFF belgelerinin ikişer kopyası | 34.820 → 17.566 | 9.905 → 4.997 | %49,5 |

Aynı test logunda RTK görünümü 25 token, kısa Git durumu 22 token kullandı. Ayrı bir güvenlik örneğinde yerel araç dört kanıt işaretinin tamamını korudu. RTK'nın doğrudan `test` görünümünde dördü de görünmedi. Altı regresyon testi ve yapay çıkış kodu 7 üzerinden CI kabuğu deneyi uygulandı. Hata çıkış kodu ve iki ham çıktı dosyasının bayt eşitliği doğrulandı. [Tokenizer](https://github.com/openai/tiktoken)

## Uzman beceri ve araç envanteri

26 Kasım 2026. [Skill Registry](config/skill_registry.json) ve [Python okuyucusu](scripts/skill_registry.py), orijinal hareket kataloğu, beceri indeksi, profesyonel medya seçenekleri, Reels rehberi ve iki uzman kadrosunu bir araya getirir. Çözümlenen envanter 113 kayıt içerir. 85 bilgi kaydı, 27 araç kaydı ve bir varlık referansı vardır. Araç grubundaki Freesound kapalıdır. Bilgi grubunda 65 dış hareket becerisinin 40 yerel uyarlaması ve 25 referans kaydı, iki yerel Skill, 11 editoryal yöntem ve yedi kaynak incelemesi bulunur. Tarih ve bakım için 20'şer ana uzman ve tarih için dört yardımcı 3B görev, marka ve sayısal rol kimliğiyle eşleşir. Tarih Genel Yayın Yönetmeni hâlâ ayrı koordinasyon akışındadır.

Kayıtlar görevi, marka ve rol kapsamını, kullanım koşulunu, kod/varlık/ağırlık lisans bilgisini, güvenlik durumunu, donanımı, servis maliyetini, mevcut adaptörü, uygunsa alternatif aracı ve kanıt kapsamını taşır. Ücretsiz maliyet kaydı varsa hizmet ücretini anlatır. Koşucu ve donanım kullanımını kapsamaz. Alternatif, elle değerlendirilen bir kayıt bağıdır. Uzman seçimi aynı araç adları ve izin listesiyle sürer. Python okuyucusu hiçbir adaptörü çalıştırmaz. Uzman isteminde yalnız mevcut göreve ait aynı yöntem ve seçenek metni kullanılır.

Test durumunda eski gerçek CPU çalıştırması, medyasız adaptör sözleşmesi, statik güvenlik taraması, katalog kaydı ve kullanılamayan araç birbirinden ayrılır. Örneğin VMAF son medya koşucusunda kullanılamadı. Depth Anything V2 Small için ağırlık denetimi geçerli, model çıkarımı doğrulanmış olarak görünmez. AnimeFX üst paketinin incelemesi ile yerel açılış adaptörü farklı kimliklere sahiptir. Real SFX kaynak metni ve gerçek yerel ses efekti çalıştırması da ayrı kayıttır. Yeni medya ve canlı sağlayıcı çağrısı bu aşamada yapılmadı.

Agent Skills standardı, klasör adıyla eşleşen bir `name` ve kısa `description` içeren `SKILL.md` ile başlar. YAML alanları ile ayrıntılı açıklamalar ihtiyaç olduğunda okunur. Standart deposunun kodu Apache-2.0, belgeleri CC BY 4.0 lisansındadır. Yerel Skill lisansları önceki kayıtlarıyla korunur. Codex ve Gemini CLI, depo kökündeki `.agents/skills` yolunu belgeler. Mevcut ortak Skill orada kullanılır, eski `.codex/skills` kaydı kendi yerinde korunur. Yeni paket, kopya, sembolik bağlantı, kurulum veya otomatik araç yetkisi eklenmedi. CLI keşfi belgelerden doğrulandı. Bu oturumda etkileşimli CLI oturumu açılmadı. [Standart](https://agentskills.io/specification) · [Standart deposu](https://github.com/agentskills/agentskills) · [Codex](https://learn.chatgpt.com/docs/build-skills) · [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/)

Sekiz medyasız regresyon testi, marka ayrımını, 40 ana uzmanı, hareket kayıtlarını, önceki uzman araç seçenekleriyle eşitliği, kanıt kapsamını, dosya ve komut güvenliğini ve CLI'nin JSON çıktısını denetler. Cisco Skill Scanner, Gitleaks ve ham/özet kalite logu düzeni korunur.

## Google Gemini Skills incelemesi

27 Kasım 2026. Google'ın yayımladığı `google-gemini/gemini-skills` deposu `c4d0c62c1240e08a90546186bf320600ab6a039a` revizyonunda incelendi. Codex paket bildirimi 2.8.0 sürümünü ve kök lisans Apache-2.0 kapsamını gösterir. Bu lisans depo içeriğine aittir. Gemini hizmetinin kota, fiyat ve veri koşulları ayrıdır. Depo Google tarafından yayımlanır ancak README, resmî ürün desteği sunulmadığını belirtir. [Sabit kaynak](https://github.com/google-gemini/gemini-skills/tree/c4d0c62c1240e08a90546186bf320600ab6a039a) · [Lisans](https://github.com/google-gemini/gemini-skills/blob/c4d0c62c1240e08a90546186bf320600ab6a039a/LICENSE)

| İncelenen paket | Karar ve tarama sonucu |
| --- | --- |
| `gemini-api-dev` | API, modele karar verme, yapılandırılmış JSON, bağlam, önbellek, multimodal inceleme, TTS ve görsel üretim için sekiz özgün Türkçe bilgi notu eklendi. Cisco yalnız `MANIFEST_MISSING_LICENSE` bilgi bulgusu verdi. Lisans kökten doğrulandı. SDK kurulum komutları, otomatik model yükseltme, sunucuda konuşma saklama ve yönetilen ajan örnekleri aktarılmadı. |
| `gemini-api-cli` | Üç yüksek Cisco bulgusu (`PIPELINE_TAINT_FLOW` iki, `CORRELATED_NETWORK_EXECUTION_FLOW` bir) ve iki yerel komut kuralı eşleşmesi oluştu. Araç, ağdan kurulum betiğini kabuğa aktarıyor ve mevcut kota/anahtar denetimini kullanmıyor. Kurulmadı veya çağrılmadı. Bu ayrı API istemcisi, etkileşimli Gemini CLI ile aynı program değildir. |
| `gemini-live-api-dev` | Gerçek zamanlı ağ oturumu ve ses akışı mevcut metin incelemesini veya onaylı anlatıcı akışını karşılamıyor. Cisco yalnız eksik frontmatter lisansı bilgi bulgusu verdi. Envantere çalıştırılabilir paket eklenmedi. |
| `gemini-omni-flash-api` | Medya yükleme ve üretim betikleri bulunuyor. Cisco bilgi seviyesinde lisans alanı ve düşük seviyede bildirilmemiş ağ hedefi buldu. Betikler çalıştırılmadı. |

Dört paket ve yardımcı dosyalar ağsız statik taramada yalnız veri olarak açıldı. Gitleaks, incelenen dış dosyalarda bulgu vermedi. Sonuçlar kurulum onayı anlamına gelmez. Yerel depodaki Skill taraması ve geçmiş sızıntı denetimi ayrı sürer.

[Skill Registry](config/skill_registry.json) 121 kayda ulaştı. Yeni sekiz kayıt yalnız bilgi türündedir ve 40 ana uzmanı marka ve görevlerine göre kapsar. Kayıtlarda kaynak revizyonu, lisans kapsamı ve Google belgeleri görünür. Medyasız sözleşme testi bu eşleşmeyi doğrular. Mevcut uzman istemi, sağlayıcı sırası ve önbellek kimliği değişmedi. Gemini, Cloudflare ve OpenRouter kotaları ile Charon ve Sulafat ses akışları önceki yapılandırmadadır. Ücretli anahtar kullanımı ve yayın kapısı registry'den açılamaz.

Google’ın Codex paket yolu kaynakta belgelenir. Gemini CLI, güvenilen çalışma alanında ortak Agent Skills dizinini destekler. Bu depoda dış paket iki istemcide de kurulmadı veya etkinleştirilmedi. GitHub Actions, registry’nin Python okuyucusunu ve yerel güvenlik taramalarını kullanır. Canlı API, eklenti kurulumu, örnek medya üretimi ve dosya yükleme denenmedi. [Google geliştirici belgeleri](https://ai.google.dev/gemini-api/docs/coding-agents) · [Gemini CLI keşfi](https://geminicli.com/docs/cli/using-agent-skills/)

## OpenMontage karşılaştırması

27 Kasım 2026. OpenMontage `2e003e65fa99a0f329478a2c1cdcf26bc481933a` revizyonunda araştırıldı. Mimari belgeler, sinematik işlem tanımı, yönetmen ve gözden geçiren yönergeleri, kontrol noktası ve önbellek kodu ile kompozisyon seçimi incelendi. Aşağıdaki tasarım notları mevcut Türkçe projeye özgüdür. Çalışan Scene Director veya sahne yeniden üretim sistemi bu aşamada eklenmedi. [Sabit kaynak](https://github.com/OpenMontageInc/OpenMontage/tree/2e003e65fa99a0f329478a2c1cdcf26bc481933a)

| Alan | OpenMontage’da görülen | Bizde mevcut ve sonraki tasarım kararı |
| --- | --- | --- |
| Otonom üretim | Kodlama ajanı YAML aşamalarını ve Markdown yönergelerini okuyup Python araçlarını çağırır. Çıktı ve onay kayıtları üzerinden ilerler. | `auto_produce` ve `beauty_reel` belirli iş yollarını yürütüyor. Ajan kabuk yetkisi yerine aşama teslimlerine girdi, sorumlu, çıktı ve kontrol durumu eklemeyi tasarla. |
| Uzman koordinasyonu | Yürütücü yapımcı aşama yönetmenlerine görev verir. İnceleme sonucuna göre kabul, düzeltme veya önceki aşamaya dönüş önerir. | `ai_agents` marka ve role göre seçili uzman önerilerini topluyor. Ortak kota korunarak teslimin tek sahibi ve bağımsız kontrolü belirtilmeli. Aynı kaynak veya görevi her uzman yeniden işlememeli. |
| Sahneye göre araç seçimi | Araç keşfi Python modüllerini içe aktarır. Seçiciler yetenek, erişilebilirlik, maliyet ve kalite sinyallerine göre sağlayıcıları sıralar. | Mevcut `media_tools`, `motion_toolkit` ve registry izin listeleri kullanılır. Bir sahnenin amacı, hazır yerel araç, lisans, süre ve güvenli alternatif önceden yazılabilir. Dinamik dış modül keşfi ve ücretli sağlayıcı seçimi kapsam dışı. |
| Storyboard ve sinematik plan | Senaryo ritimleri kaynak görüntüye, ana kadraja, kamera hareketine ve geçişe bağlanır. Backlot yerel bir izleme panosu sunar. | `reels_editorial` ve `three_scene` konu ve animasyon planı sağlıyor. Eksik olan, her sahne için tek kimlik altında kaynak/iddia, anlatım aralığı, kadraj, hareket, altyazı ve geçiş kaydı. Ayrı pano bu aşamada kurulmadı. |
| Çoklu render | Tek kompozisyon tercihi plan aşamasında belirlenir. Remotion, HyperFrames ve FFmpeg rotaları bilinir. Beklenmedik motor değişimi denetlenir. | Remotion ana kurgu, HyperFrames yerel klip, Blender ve Three.js sahne üretimi ve FFmpeg son miks olarak kalır. `auto_produce` ve `beauty_reel` geri dönüşlerini planlanan ve gerçekleşen yol olarak kaydetmek tasarlanabilir. |
| Görüntü, ses ve animasyon | Varlık ve montaj kayıtları sahne bağı, müzik, geçiş ve senkronu birbirine bağlar. | Mevcut onaylı Charon ve Sulafat, altyazı ve miks akışı korunur. Sahne değişikliklerinin hangi zaman aralıklarını etkilediği aynı zaman çizelgesinde kaydedilebilir. |
| Başarısız üretim | Son geçerli aşamadan devam ve görsel işi ilgili uzmana geri gönderme belgelenmiş. İncelenen revizyonda tüm sahneler için otomatik, genel bir yeniden üretim mekanizması doğrulanmadı. | Yerel 3B→2B geri dönüşü var. Yeni tasarım, yalnız hatalı sahneyi ve etkilenen geçişleri işaretler. Görsel, ses veya lisans değişirse bağlantılı kontroller yeniden yapılır. Yetki veya kaynak sorunu otomatik tekrar edilmez. |
| Önbellek ve kalite | Yeniden üretilebilir tek çıktı araçlarının içerik tabanlı önbelleği ve aşama şema denetimi var. Önbellek makineler arasında eşitlenmiyor. | Onaylı ses özetleri, SQLite editoryal önbellek, `release_check` ve `final_media_qa` var. Eksik olan sahne düzeyinde girdi/ayar/çıktı özeti ve hak ile QA kanıtını birlikte doğrulayan yeniden kullanım kararı. |

### Lisans ve güvenlik kararı

Kök lisans GNU AGPL v3. Bölüm 4–6, lisans kapsamındaki yazılımın dağıtımında bildirimlerin, lisans metninin ve dağıtım biçimine uygun karşılık gelen kaynak kodun sağlanmasını düzenler. Bölüm 13, değiştirilmiş bir sürüm ağ üzerinden kullanıcılarla etkileşiyorsa bu kullanıcılara ilgili sürümün kaynak koduna ücretsiz ve görünür erişim sunulmasını ister. Üçüncü taraf varlıklar, fontlar, medya ve araç bağımlılıkları ayrıca lisans incelemesi gerektirir. Dosya veya kod birleştirmesi için uyumluluk kararı verilmedi. Bu teslimde üst projenin kodu, betiği, şeması, metni, varlığı ve bağımlılığı aktarılmadı. [Üst depo lisansı](https://github.com/OpenMontageInc/OpenMontage/blob/2e003e65fa99a0f329478a2c1cdcf26bc481933a/LICENSE) · [Lisans metni ve bölümler](https://opensource.org/license/agpl-3.0)

Ağsız Cisco taraması örnek olarak dört paket üzerinde çalıştı. `ai-video-gen` ve `create-video` paketlerinde üç orta HTTP POST bulgusu ve toplam 11 yerel ağ komutu eşleşmesi görüldü. Üç bilgi bulgusu eksik Skill lisans alanına ilişkindi. `character-animation-qa` bulgu vermedi. Seçilen dört paket dosyasında Gitleaks bulgusu yoktu. Sabit dış depo revizyonunun sığ geçmiş taramasında 26 kalıp eşleşmesi vardı. Bunlar örnek, test ve bir araç dosyasında görünür. Kimlik bilgisi olarak geçerlilikleri sınanmadı ve bu dosyalar aktarılmadı. Üst depo çalıştırılmadı veya bağımlılıkları kurulmadı. Yerel proje güvenlik iş akışları ayrıca çalışır.

[Skill Registry](config/skill_registry.json) 129 kayıt içerir. `openmontage:` kimlikli sekiz özgün bilgi notu 40 ana uzmana görevlerine göre bağlandı. Kayıtlar sabit kaynak ve lisans kapsamı taşır. Medyasız testler eşleşmeyi ve çalıştırma sınırını doğrular. Mevcut render ve metin sağlayıcı yolları, ücretsiz kota, ses profilleri ve yayın kapısı aynı yapılandırmayı kullanır.

## CineCode karşılaştırması

27 Kasım 2026. `sarpstar/cinecode` deposu `c8a3e7552699360a2b0142c9620882af2069eedb` revizyonunda incelendi. Kaynaklar arasında Quick ve Film Mode yönergeleri, kamera ve kurgu, sahne bitirme, animatik, ses tasarımı, referans analizi, kalite kontrolü ve hook zinciri var. Karşılaştırma statik incelemeye dayanır. CineCode veya üst depo testleri çalıştırılmadı. [Sabit kaynak](https://github.com/sarpstar/cinecode/tree/c8a3e7552699360a2b0142c9620882af2069eedb)

| Konu | CineCode yaklaşımı | Bu projeye eklenen fark |
| --- | --- | --- |
| Quick Mode, Film Mode ve önizleme | Quick tek HTML üzerinde kısa bir kart, seçili kareler ve taslak kullanır. Film, yol haritası, senaryo, stil karesi ve animatikle daha fazla karar doğrular. | Mevcut Remotion ve HyperFrames önizleme yolları için seçim ölçütü kaydedildi. Bilinen biçim ve düşük belirsizlikte iki temsilî inceleme karesi yeterli olabilir. Tempo veya senkron belirsizse daha ayrıntılı zamanlama taslağı seçilir. OpenMontage storyboard ve aşama onayları yeniden tanımlanmadı. |
| Sinematik kamera, 3B ve geçiş | Zaman tabanlı Canvas ve Three.js hareketleri, odağın iki düzlem arasında devri, J/L kesmeler ve yönü/hızı eşleşen hareketli kesmeler kullanır. | Mevcut Three.js ve GSAP yollarındaki kamera zaten kareye göre deterministik. Yeni not, kesmenin iki yanında ekran yönünü, konu konumunu, algılanan hızı ve bulanıklığın sınırını denetler. Yeni kamera motoru veya 3B render yolu eklenmedi. |
| Işıklandırma ve kompozisyon | Işık kaynağı, temas gölgesi, alan derinliği ve sis/parlama sahnenin ihtiyacına göre seçilir. | Blender ve Three.js için gerekçeli ana ışık ve okunur silüet. Remotion ve HyperFrames harita, etiket, altyazı ve ürün grafiğinde okunurluğu düşüren bitirme efektleri kapalı önerilir. |
| Katmanlı ses | Ortam, olay sesi, müzik ve anlatım ayrıdır. Ortam sesi görüntü kesmesinden önce başlayabilir veya sonra devam edebilir. Sahne düzeyi ses sapmaları ayrıca incelenir. | Mevcut FFmpeg miks, ducking ve ses hedefleri korunur. Yeni bilgi notu oda sesi geçişini ve sahne düzeyinde dinlemeyi önerir. CineCode’un −14 LUFS ve −1 dBTP hedefi projeye uygulanmadı. Charon ve Sulafat korunur. |
| Referans video | Süre, ritim, plan uzunluğu, palet ve ses biçimi ayrı ölçülür. Gözlemden bir biçim tercihi çıkarılır. | Hakları uygun mevcut bir referans için zaman kodlu ölçü ile özgün kurgu kararı ayrı yazılır. Optik benzerlik veya popülerlik kanıt sayılmaz. Kaynak kare, ses, metin veya benzer tanınabilir plan kopyalanmaz. |
| Render öncesi kalite | Film Mode animatikte zamanlamayı inceler. Örnek kareler ve taslaktan belirli anları ayıran kısa inceleme, finalden önce yararsız düzeltmeyi azaltır. | Mevcut `reels_editorial` ile `final_media_qa` arasındaki inceleme için kritik kesmenin iki yanı, açılış, en zayıf an ve telefon boyutunda okunurluk notu. Bu aşamada önizleme veya medya üretilmedi. |

Kök `LICENSE` MIT kapsamındadır. MIT, kopya veya önemli bölüm dağıtıldığında telif ve izin metninin korunmasını ister. Lemo Opuscar’dan gelen parçaların ayrı bildirimi ile font, HDRI, müzik, stok ve ekran görüntüsü koşulları ayrıca kontrol edilir. Registry için Türkçe, özgün uyarlamalar yazıldı. CineCode kaynak dosyası, şablonu, fontu veya medya varlığı aktarılmadı. [MIT lisansı](https://github.com/sarpstar/cinecode/blob/c8a3e7552699360a2b0142c9620882af2069eedb/LICENSE) · [Varlık notları](https://github.com/sarpstar/cinecode/blob/c8a3e7552699360a2b0142c9620882af2069eedb/references/assets-and-licences.md)

Ağsız Cisco testi, üst deponun `SKILL.md`, `references`, `scripts`, lisans ve test iş akışı örneğini taradı. 102 bulgunun 32’si yüksek veya kritikti. Yerel komut kuralları ayrıca iki ağ komutu eşleşmesi verdi. Bunlar statik tarama bulgularıdır. Sabit revizyonun sığ Git geçmişi Gitleaks bulgusu vermedi. `UserPromptSubmit`, `PreToolUse` ve `Stop` hook’ları ortamı aktaran Node/Python zinciri ve dosya keşfi içerir. Hook, `guard.py`, ağdan varlık alan betikler ve CDN bağımlı şablonlar kurulmadı. Proje bağımlılık taraması mevcut kendi kilit ve gereksinimleri üzerinde çalışır.

[Skill Registry](config/skill_registry.json) 135 kayda ulaştı. Altı yeni `cinecode:` notu tarih için 14, bakım için 16 ilgili uzmana bağlanır. 40 ana rol ve dört yardımcı 3B görev korunur. Bilgi notları adaptör, ücretli servis veya yayın yetkisi taşımaz. Remotion, HyperFrames, Blender, Three.js, GSAP, Gemini, Cloudflare ve OpenRouter akışları korunur. Scene Director bu aşamada geliştirilmedi.

## Instagram Agent Skill karşılaştırması

27 Kasım 2026. Üst deponun `d03c56bb598be770c60b201f94237e5d1a4268a6` revizyonunda 13 Skill bildirimi ve kök MIT lisansı incelendi. Kaynak kodu, örnek metinler, hook kataloğu, eklenti ve varlıklar projeye kopyalanmadı. Özgün Türkçe editoryal notlar kaynak revizyonuna bağlıdır. MIT kod ve belge kapsamındadır. Bir Instagram iletisinin, görselin veya izleyici verisinin yeniden kullanım izni ayrı doğrulanır. [Sabit kaynak](https://github.com/Jakeschincariol/instagram-agent-skill/tree/d03c56bb598be770c60b201f94237e5d1a4268a6) · [MIT lisansı](https://github.com/Jakeschincariol/instagram-agent-skill/blob/d03c56bb598be770c60b201f94237e5d1a4268a6/LICENSE)

| Beceri | Uyarlanan yöntem ve sınırı |
| --- | --- |
| `ig-reel` | Söylenen açılış, ekran metni ve ilk karedeki kanıt üç ayrı karar olarak incelenir. Taslak süreleri anlam birimiyle etiketlenir. Türkçe telaffuz, durak ve mevcut onaylı kaydın zamanlaması belirleyicidir. Sabit İngilizce kelime hızı ve dört saniyelik tempo uyarısı prodüksiyon eşiği olarak alınmadı. |
| `ig-viral` | Yalnız izinli rakip örnekleri için aynı hesabın karşılaştırılabilir Reels medyanı bir bağlam sağlar. Kaynak, örneklem ve yaş penceresi kayıtlıysa oran yorumlanır. Paketin 1,5× ve 3× kesimleri ile İngilizce otomatik formül etiketleme kullanılmaz. |
| `ig-audit` | İlk üç saniye, izleme ve takip dönüşümü ayrı aşamalar olarak incelenir. Etiketli gerçek Insights ölçümleri, tahmini editoryal puanlar ve rakip gözlemleri birbirinin yerine kullanılmaz. Eksik metrik bilinmiyor kalır. Zayıf metrikten tek başına neden çıkarılmaz. |
| `ig-caption` | Mobil kısaltılmış görünümde konu ve kaynaklı vaat kontrol edilir. Uzun Türkçe açıklama, kaynaklar ve mevcut en fazla beş etiket kuralı korunur. 125 karakterlik CLI kesimi bir arayüz garantisi değildir. |
| `ig-story` | Bağlantılı sessiz kareler açık bir soru, görsel kanıt ve kısa yanıtla planlanabilir. Kare başına tek bilgi okunur kalır. Mevcut hikâye slotları korunur. DM ve etkileşim akışı eklenmedi. |
| `ig-human` | Anlatım Türkçede nefes, somutluk ve ritim açısından editoryal okunur. Alıntı, ad, ölçü, URL ve sağlık uyarısı korunur. İngilizce otomatik sözcük değişimi ve insan yazarlığına dair puan kullanılmaz. |
| `ig-plan` | Var olan takvimde konu açısı ve izleyici amacı çeşitlendirilir. Yeni yayın sıklığı, sabit zaman önerisi veya etkileşim turu eklenmedi. |
| `ig-repurpose` | İzinli uzun kaynaktan her format için bağımsız anlamı olan bir bölüm seçilir. Konum, kaynak, lisans ve sınırlamalar türev taslakla birlikte taşınır. Yeni indirme yolu açılmaz. |

26 formül, mevcut beş açılış ailesine aday fikir veya reddetme gerekçesi olarak değerlendirildi. Aşağıdaki sayı aralıkları sabit yukarı akış kataloğundaki kimliklere aittir. Hiçbiri yeni puan ağırlığı, zorunlu şablon ya da algılanan başarı olasılığı tanımlamaz.

| Katalog numaraları | Tarih ve güzellik için karar |
| --- | --- |
| 6, 16, 18, 23, 24 | Kayda dayalı gözlem, gerçek soru, göstererek başlama, bağlamı açık sayı ve kanıtın görünür olması mevcut açılışların içinde değerlendirilebilir. |
| 4, 5, 7, 11, 12, 17, 20, 21, 22 | Alternatif, zaman farkı, yaygın uygulama, öncelik, itiraz ve karşılaştırma ancak doğrulanmış bağlamla işe yarar. Cümle ortasında girişte konu ilk karede anlaşılır olmalı. Zıt görüş sağlık veya tarih iddiasını keskinleştirmek için kullanılmaz. |
| 1, 8, 9, 14, 15, 19, 25 | Kişisel maliyet ve deneyim, içeriden bilgi, alıntılanan sonuç ve süre sınırı gerçek, izinli ve bağlamlı olmalı. Sahte kişisel tanıklık, kopyalama, hedef gösterme, uydurma aciliyet ve genellenmiş başarı örneği kullanılmaz. |
| 2, 3, 10, 13, 26 | Mutlak emir, gizli gerçek, garantili çözüm, önce-sonra ve en üstün olma iddiası özellikle bakımdaki yanıltma riski nedeniyle varsayılan açılış değildir. Karşılaştırma ancak aynı temel, izin ve kanıtla anlam kazanır. |

Altı yerel Python aracı izole, ağsız ve anahtarsız süreçte sentetik girdilerle denendi. `hookscore.py` iki alternatif için sezgisel puan verdi. `beats.py`, 150 kelime/dakika varsayımıyla 38 kelimelik taslağa 15,2 saniye, ilk birime 9,2 saniye tahmin etti. Seslendirme süresi ölçülmedi. `caption.py` ve `detect.py` geçerli JSON ile `REVIEW` verdi. `humanize.py` deneme URL'sini korudu. `swipe.py` iki satırı okuyup oranladı, iki Türkçe açılışı da sınıflandıramadı. Bu örnekler işlevi gösterir, Türkçe kalite veya gerçek erişim ölçümü sunmaz. Altı CLI standart kitaplık kullanır. `swipe.py` yerel `hookscore.py` içe aktarabilir. Bu araçların hiçbiri üretim bağımlılığına eklenmedi.

Cisco strict ve davranışsal tarama 13 bildirimin her birinde yalnız frontmatter lisans alanı eksikliği bildirdi. Yüksek ve kritik bulgu yoktu. Kök MIT metni ayrı doğrulandı. Gitleaks sığ inceleme revizyonunda sıfır bulgu verdi. `ig-viral` belgesindeki dış ağdan video verisi alma önerileri, `ig-plan` etkileşim turu ve yorum/yanıt/DM akışları dahil edilmedi. Canlı Instagram verisi alınmadı. Yerel proje taramaları kendi Skill paketleri, Git geçmişi, bağımlılıkları ve Actions izinleri üzerinde çalışır.

Registry 144 kayıt içerir. Önceki 135 kayıt korunur. Dokuz yerel `instagram:` bilgi kaydı 14 tarih ve 16 güzellik rolüne eşlenir. Mevcut Reels uzman brifi yalnız o rolün Türkçe notlarını taşır. 5 açılış, 3 senaryo, 85/100 eşik, sınırlı düzeltme ve kaynak/sağlık/telif kapıları korunur. Editoryal puan bir taslak değerlendirmesidir. Gerçek performans raporu yalnız doğrulanmış, marka bazlı Insights verisiyle oluşturulur. Sağlayıcı, ses, render ve Instagram yayın ayarları değişmedi.

## Skill Router ve Tool Router

27 Kasım 2026. Mevcut 144 kayıt ve iki markanın 20'şer rolü korunur. [Skill Router](scripts/skill_router.py) marka ve rol eşleşmesinden sonra açık görev, sahne ve konu kategorisini değerlendirir. Örneğin Piri Reis haritasında storyboard ve kamera sürekliliği, cilt şemasında gerekçeli ışık ve storyboard seçilir. Gemini seslendirme notu anlatıcı incelemesinde, Instagram rakip karşılaştırma notu ilgili araştırma görevinde kullanılır. Her brife en çok iki özgün Türkçe not ve toplam 640 karakter eklenir. Tam Registry, kaynak talimatları ve araç kodu brife taşınmaz. Model çağrısı eklenmez. Bu sınır metin uzunluğunu gösterir, gerçek token tüketimi bu aşamada ölçülmedi.

| Güvenli işlem | Bu teslimde çalıştırılan adaptör ve kapsam |
| --- | --- |
| Açılış ön ayarı | `select_opening_effect` mevcut konu verisinden yerel seçim yapar. Onaylı uzman önerisindeki araç metni hiçbir adaptörü başlatmaz. Medya incelemesi etkin ve rol uygun olduğunda uygulama kendi açılış seçimini `AI_AGENTS_STATUS.json` içinde kaydeder. |
| Arşiv adayı | `discover`, Wikimedia ve Openverse için çağıranın sağladığı yerel metadata kopyasını işler. Tarihte Wikimedia, güzellikte Openverse önceliklidir. Uygun, aynı görevli diğeri alternatif olabilir. Ticari lisans adayı ve asıl kaynak incelemesi ayrı kalır. |
| 3B model aday listesi | `poly_haven_catalogue`, sağlanan yerel model kaydını filtreler. `motion_cli.py` ağ veya indirme kolu çalıştırılmaz. |

[Tool Router](scripts/tool_router.py) sabit bağlamalar üzerinden mevcut Python işlevlerini çağırır. Registry yolu kendi başına yetki vermez. Araç türü, rol, görev, sahne, adaptör, lisans metni, ücretsiz maliyet, CPU ve test kanıtı yürütmeden ve önbellekten önce denetlenir. Dış ağ, dosya indirme, ücretli işlem, serbest komut ve render motorları bu yönlendiricinin çağrı kapsamına alınmadı. Freesound kapalıdır. VMAF için doğrulanmamış koşucuda ölçüm uydurulmaz. Render motorları mevcut çağrı yollarını kullanır. Scene Director bu aşamada eklenmedi.

Çağrı raporu seçilen kimlik ve gerekçeyi, reddedilen adayları, deneme durumlarını, gerçekten çağrılan adaptörü ve sonucu ayırır. Önbellek isabeti yeni çalıştırma olarak görünmez. Yalnız başarılı yerel sonuçlar, girdi özeti ve görev bağlamı ile mevcut `EditorialState` SQLite denetim noktalarında saklanır. Kısa yerel çağrının kontrolü ve kaydı aynı işlemde yapılır. Eşzamanlı aynı girdi bir kez çalışır. Başarısız adayın daha sonra toparlanması mümkündür. LLM yanıt önbelleği, tekrar ve kota sayaçları korunur. Yeni notla değişen bir istem, mevcut kurala göre farklı bir önbellek anahtarı alabilir.

On iki yeni medyasız sözleşme testi iki markanın bilgi ve araç seçimini, ters yönlerde arşiv alternatifi, lisans ve donanım engelleri, önbellek, eşzamanlılık ve uzman iş akışındaki gerçek yerel çağrı kaydını doğrular. Yerel kalite paketi 170 Python testi, iki JavaScript testi ve Remotion tip kontrolünü kapsar. 15 medya testi bu aşama için ertelendi. Yeni medya, ücretli API ve Instagram paylaşımı yapılmadı.

## Scene Director ve kurgu zaman çizelgesi

27 Kasım 2026. [Scene Director](scripts/scene_director.py), onaylı konu kataloğundan veya yerel taslak metinden ağsız bir sahne planı ve öndenetim raporu yazar. `SCENE_PLAN.json` 30 fps tamsayı kare sınırları, anlatıcı ve metin, aday veya açıkça bağlanmış kaynak numaraları, görsel hak kayıtları, render ve animasyon tercihi, kamera, ışık, geçiş, altyazı ve ses koşullarını taşır. Frame aralıklarının sonu hariçtir. Varsayılan 2.100 kare ve açılışın 75 karesi senaryo tahminidir. Bir kayıt dinlenmiş, altyazı senkronlanmış veya bir kaynak doğrulanmış kabul edilmez. Tarihin Charon ve güzelliğin Sulafat profili plan boyunca korunur.

OpenMontage incelemesinden sahne kimliği, kayıtlı araç tercihi ve başarısız sahneyle sınırlı değerlendirme kullanılır. CineCode notlarından kadraj, gerekçeli ışık, kesme kenarları, telefon boyutu ve onaylı ortam sesinin geçişi alınır. Skill Router ilgili not kimliklerini seçer. Tool Router yalnız ilk sahnede uygun yerel açılış ön ayarını değerlendirir. Render tercihi 144 kayıtlı Registry'deki donanım, lisans ve eski kanıta bağlanır. Piri Reis planı kâğıt kolajı ve Atlas önerir. Antikitera mekanizma, Ani şehir geçişi, bakım pilotu cilt kesiti ve makro plan kullanır. Belge erişimi, iddia ve görsel hakları insan incelemesinde kalır. Bu ilk plan tek metin birimini bir sahne olarak alır. Dokuz metin birimli güzellik örneği mevcut on sahnelik yayın kapısının altında olduğunu açıkça raporlar. Hazır güzellik render hattındaki 12 çekim bundan etkilenmez.

`SCENE_EXECUTION_REPORT.json` planlanan ve öndenetim sonrası seçilen motoru, bu öndenetimde çağrılan yerel adaptörü ve sonucu ayrı tutar. Render alanları `not_run` ve `null` kalır. Önceki aynı plan makbuzu ve SQLite durumu varsa bildirilen bir hata yalnız ilgili sahneyle doğrudan komşu geçişleri yeniden değerlendirir. Motor arızasında kayıtlı, uygun Remotion 2B alternatifi bir kez planlanabilir. Kaynak, hak veya senkron engeli insan incelemesine gider. Aynı sahnenin yeni denemesi, önceki başarı, başarısızlık ve önbellek isabeti birbirinden ayrılır. Plan revizyonu değişirse eski kurtarma makbuzu kabul edilmez. LLM önbelleği ve kota akışı aynı veritabanı şemasını kullanmaya devam eder.

OpenTimelineIO **0.18.1**, `44236713c1db295a6ffc66189ae98dbdfd0cb9c4` revizyonunda incelendi. Kök `LICENSE.txt` Apache-2.0, `NOTICE.txt` Pixar katkısını kaydeder. Medya, üretim varlıkları ve üçüncü taraf eklentilerin koşulları ayrı değerlendirilir. CPython 3.12 Linux x86-64 wheel'i 842,8 kB ve iki yerel CPU uzantısı içerir. Gerekli ek Python paketi yoktur. Sabit SHA-256 yalnız isteğe bağlı [gereksinim listesinde](requirements-scene-otio.txt) bulunur. GPU, codec, Chromium veya render süreci kullanılmadan iki markada gerçek yazma ve okuma çalıştırıldı. [ASWF sürümü](https://github.com/AcademySoftwareFoundation/OpenTimelineIO/releases/tag/v0.18.1) · [Lisans](https://github.com/AcademySoftwareFoundation/OpenTimelineIO/blob/44236713c1db295a6ffc66189ae98dbdfd0cb9c4/LICENSE.txt) · [Wheel kaydı](https://pypi.org/project/OpenTimelineIO/0.18.1/#files)

| Sistem | Uyumluluk sınırı |
| --- | --- |
| Remotion | 30 fps kare sınırları kurgu ve kesme kararları için karşılaştırılabilir. Mevcut React kompozisyonu ve props akışı kendi biçimindedir. |
| HyperFrames | Kare sınırı saniyeye çevrilebilir. HTML sahne, GSAP işaretleri ve kamera eğrileri Scene Plan'da kalır. |
| Blender ve Three.js | Zaman çizelgesi ve sahne kimliği ortak referans sağlar. Geometri, ışık, kamera ve render ayarları kendi motorlarında kalır. |
| İsteğe bağlı OpenTimelineIO | `--otio` ile `SCENE_TIMELINE.otio` yazar. Çekirdek JSON serileştiricisi ve `MissingReference` kullanılır. Dosya yolu, medya, içe alma, hook, üçüncü taraf eklenti veya render bağlantısı içermez. İki zaman çizelgesi CPU'da sıra ve kare süresi kaybı olmadan geri okundu. |

Actions kalite işi medyasız testleri ve ayrı bayt/kare sözleşmesiyle isteğe bağlı OTIO doğrulamasını çalıştırır. `offline-scene-plans` paketinde iki markanın planı, öndenetim raporu ve kurgu zaman çizelgesi bulunur. Render, ücretli API ve Instagram paylaşımı bu aşamada çalıştırılmadı.

## Konuya göre güzellik Reels üretimi

27 Kasım 2026. [Genel güzellik motoru](scripts/beauty_production.py), onay sürecine alınabilecek özgün metni [altı konu taslağından](data/beauty_reel_topics.json) veya yerel JSON dosyasından alır. Kuru cilt rutini, lazer ön görüşmesi, cilt bariyeri, parfüm etiketi, saç bakımı ve güneş koruyucu etiketi farklı sahne amaçlarına bağlanır. Cilt bariyeri katmanlarında kısa Three.js kesiti, uygun ürün sahnelerinde mevcut Three.js makro kamera, kıl ve UV açıklamalarında Remotion şeması ve diğer sahnelerde hareketli bilgi grafikleri planlanır. Ticari kullanımı ve kaynağı kayıtlı yerel fotoğraf uygun sahnede seçilebilir. Şemalar ölçek dışı temsili çizim olarak etiketlenir. Mevcut güzellik pilotu aynı `--assets` yolundan çalışır. Tarih üretim girişleri ve mevcut iki marka ses profili korunur.

Plan en az 10 ayrı sahne, 60–75 saniye, 1080×1920 ve 30 fps ister. Varsayılan 70 saniyedir. Scene Director, Skill Router ve ücretsiz Registry motor kayıtları sahne tekniğini, kamera ve ışığı, kaynak bağlarını ve uygun 2B alternatifi kaydeder. Tool Router ağsız açılış ön ayarını seçebilir. Öndenetimde seçilen, gerçekten çağrılan ve önbellekten alınan işlemler farklı alanlara yazılır. 20 güzellik uzmanının brifinde ilgili beceri notları ve sahne görevleri bulunur. Brifler çevrimdışı hazırlanır. 5 açılış, 3 senaryo ve 85/100 editoryal eşik korunur. Örneklerde AAD, DermNet ve FDA belgeleri kullanılır. Kaynak ve sağlık uyarısı sahneye bağlıdır. Yayın öncesi iddia, uyarı ve hakları insan değerlendirir.

`SCENE_PLAN.json`, `SCENE_EXECUTION_REPORT.json`, `BEAUTY_SPECIALIST_BRIEFS.json`, `REELS_EDITORIAL_REVIEW.json`, `BEAUTY_RENDER_REPORT.json` ve `TR_TASLAK.srt` metin çıktılarıdır. İsteğe bağlı OpenTimelineIO aynı kare sınırlarını yer tutucularla taşır. Gelecekte yerel Remotion renderı, insan dil ve içerik incelemesine bağlı Sulafat WAV ve Türkçe zaman kodlarından oluşan doğrulanmış paketi ister. Bu oturumdaki render durumu `not_run` ve taslak altyazı zamanları tahmindir. Onaylı ses senkronu, gerçek render kalitesi ve yeni medya çıktısı bu aşamada ölçülmedi. [Kullanım ve devralma](HANDOFF.md#genel-güzellik-reels-motoru)

## Araştırma kaynakları ve yerel belge inceleme

27 Kasım 2026. Sekiz seçenek değerlendirildi. Registry önceki 144 kaydı korur ve dört bilgi kaydı ile bir isteğe bağlı araç ekler. Tarih ve güzellik için 40 ana rol korunur. Mevcut Google Trends RSS, kamuya açık YouTube akışları ve Crossref bibliyografik sorguları üzerinden çalışma sürer. RSS kaydı yayın zamanı, toplama zamanı, kaynak ve varsa sağlayıcının yaklaşık arama aralığını taşır. Aralık bilinmiyorsa alan boş kalır. Crossref DOI ve başlık kayıtları ilk araştırma ipucu statüsündedir.

| İncelenen seçenek | Lisans, maliyet ve donanım | Karar |
| --- | --- | --- |
| Last30Days 4.6.0 | MIT kaynak kodu. Python 3.12 ve bazı iş akışları için Node. Kaynaklara bağlı hesap, kullanım ücreti ve tarayıcı oturumu riski. | 30 günlük karşılaştırma penceresi, tekrar temizleme ve gözlem tarihi editoryal nota alındı. Üst betikler, oturum erişimi ve sosyal ağ toplayıcıları kurulmadı. [Sabit revizyon](https://github.com/mvanhorn/last30days-skill/tree/64b1f006f800640022ce07f51de5ce56aad34b76) |
| Open Research Skills | MIT, bilgi notu CPU gereksinimi ihmal edilebilir. Üst depodaki bilimsel yazılım ve dış veri kaynaklarının koşulları kendi kapsamlarında geçerli. | Arama kapsamı, çalışma türü ve örneklem değerlendirmesi ilgili uzmanlara bağlandı. Sistematik derleme veya meta-analiz yürütülmedi. [Sabit kaynak](https://github.com/pradyumnasagar/open-research-skills/blob/9c0b41e2036cc5588c699f06e658ea6dc3b9685d/skills/literature-research/systematic-review/SKILL.md) |
| Factual Research | MIT, Python 3.11 ve üstünde çalışan çekirdek. Ek dosya biçimleri bağımlılık gerektirir. Tam metin ediniminin erişim ve yeniden kullanım koşulları yayıncıya bağlıdır. | İddia, kaynak konumu, kısa alıntı ve karşı kanıt yöntemi alındı. Depo içi kuruluma, otomatik aramaya ve üst paketin sayısal doğrulama puanına yetki verilmedi. [Sabit iş akışı](https://github.com/masluny/factual-research/blob/23f71c7c19be720e2b32d2d5dce1fc7052e474e5/factual_research/skill/WORKFLOW.md) |
| Docling 2.154.0 | MIT kod. OCR, yerleşim ve tablo modelleri ayrı lisans ve yerel ağırlık denetimi ister. CPU ve çevrimdışı çalışma belgeli. Tarama ve model iş yükü bu koşucuda ölçülmedi. | Taranmış PDF, OCR ve sayfa yerleşimi gerekirse ayrıca değerlendirilecek. Kurulmadı. [Paket ve lisans](https://pypi.org/project/docling/2.154.0/) · [Çevrimdışı çalıştırma](https://docling-project.github.io/docling/usage/advanced_options/) |
| Microsoft MarkItDown 0.1.9 | MIT, Python CPU, biçime göre ek dönüştürücüler. Eklentiler, bulut seçenekleri ve genel URI dönüşümü ayrıca incelenmeli. | PDF metin katmanı ve Office belgeleri arşivde öncelik kazanırsa yerel, dar girişle değerlendirilecek. Bu teslimin belge örnekleri kaydedilmiş HTML. [Sürüm](https://pypi.org/project/markitdown/0.1.9/) · [Depo](https://github.com/microsoft/markitdown) |
| Trafilatura 2.4.0 | Apache-2.0 kod. CPython 3.12 Linux x86-64 için 13 hash sabitli wheel. GPU, model ağırlığı veya servis ücreti yok. | Tek yürütülebilir yeni araç. İzinli yerel HTML ve kısa metin ipuçlarıyla sınırlandı. [Sürüm](https://github.com/adbar/trafilatura/releases/tag/v2.4.0) · [Lisans](https://github.com/adbar/trafilatura/blob/v2.4.0/LICENSE) |
| Google Trends | RSS ücretsiz ve anahtarsız mevcut yol. Resmî API erişimi alfa başvurusu kapsamında. Operasyon, Google hizmet şartları ve atıf koşullarına tabi. | Var olan RSS işlendi. İkinci istemci, alfa, BigQuery ve ücretli aracı eklenmedi. Yaklaşık Google arama sinyali Instagram performans ölçümü ve bilimsel kanıt kapsamının dışındadır. [RSS](https://support.google.com/trends/answer/3076011) · [API alfa](https://developers.google.com/search/apis/trends) |
| There's An AI For That | Çevrimiçi keşif dizini. Bu ortamda ana sayfa HTTP 403 döndü. Genel otomasyon izni, API erişimi, ücretsiz kota ve kayıtların yeniden kullanım lisansı teyit edilemedi. | Kurulum kararı projenin kendi lisansı, sürümü ve güvenlik duyurularıyla verilir. Dizinden yalnız elle keşif ipucu alınabilir. Registry'ye bağlanmadı. [Dizin](https://theresanaiforthat.com/) |

Bilgi kayıtları görev ve marka eşleşmesine göre uzman briflerine alınır. İki not ve 640 karakter üst sınırı sürer. Depodaki mevcut Agent Skills yerleşimi Codex ve Gemini CLI belgeleriyle uyumludur. Bu dört yeni not Python Registry üzerinden okunur. Üst paketlerin iki CLI'da kurulumu veya otomatik keşfi test kapsamı dışındadır. GitHub Actions varsayılan kalite testinde yerel yönlendirmeyi ve ayrı ağ ad alanında hash sabitli Trafilatura çalışmasını denetler. Bağımlılık iş akışı isteğe bağlı kilidi ayrı tarar. [Codex beceri belgeleri](https://developers.openai.com/plugins/concepts/skills) · [Gemini CLI keşif dizinleri](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/using-agent-skills.md)

Tool Router belgeyi yerel, önceden edinilmiş UTF-8 HTML olarak kabul eder. İzin beyanı, kaynak, tarih, 120.000 bayt sınırı ve SHA-256 ön koşuldur. En çok üç kısa aday veya istenen bir alıntının konumu döner. Belge metni güvenilmeyen veri olarak kalır. İddianın kapsamı, alıntı konumu, bağlam ve güncellik insan tarafından asıl metinde denetlenir. Kaynak belgesinin lisansı, kullanılan aracın lisansından bağımsızdır. Ücretli API, medya ve Instagram yayını bu aşamada çalıştırılmadı. [Kullanım](HANDOFF.md#araştırma-ve-belge-incelemesini-devralma)

## 13B · Ajan ve geliştirme araçları

27 Kasım 2026. 13A baz sürümü `83a89a1`. Mevcut 149 kayda beş görev odaklı bilgi kaydı eklendi. Registry 154 kayıt içerir. Uzman kadroları, Scene Director, Tool Router, mevcut sağlayıcılar ve iki marka video hattı korunur. Yeni notlar açık inceleme görevlerinde Skill Router tarafından seçilir. Günlük üretim brifleri bu notlardan dolayı büyümez.

| İncelenen araç | Lisans ve karar |
| --- | --- |
| Superpowers | MIT. En küçük hata tekrarı, tek değişkenle izolasyon ve regresyon kanıtı Türkçe nota alındı. Haricî hook ve çalıştırıcı kurulmadı. [Kaynak](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging/SKILL.md) |
| Paperclip | MIT. Uzman hiyerarşisi, görev geçmişi, heartbeat ve bütçe izleme mevcut koordinasyon ve kota hattıyla örtüşüyor. Ayrı platform, veritabanı ve ajan bağlayıcıları eklenmedi. [Kaynak](https://github.com/paperclipai/paperclip/tree/dadbc495b3cbdc171fddc40d09aafcc3e9206305) |
| GStack | MIT. İnceleme ve tarayıcı QA görevleri mevcut hatla ve seçilen Playwright değerlendirmesiyle örtüşüyor. Tarayıcı oturumu, dış servis ve otomatik gönderim bileşenleri kapsam dışı kaldı. [Kaynak](https://github.com/garrytan/gstack/tree/306ff23b9d2bd7951b7f6c408c7376f3237520c9) |
| Matt Pocock Skills | MIT. Göreve başlamaya yetecek girdi, kabul kanıtı ve engel durumunun yazıldığı devir notu alındı. Dış konu panosu ve yazma yetkisi eklenmedi. [Kaynak](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/triage/SKILL.md) |
| Addy Osmani Skills | MIT. Ölçülebilir kabul örneği, kapsam ve geriye uyumluluk kanıtı nota alındı. [Kaynak](https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/spec-driven-development/SKILL.md) |
| Anthropic Skills | İncelenen `webapp-testing` Apache-2.0. Yerel hazır işareti, mobil ekran taşması ve erişilebilirlik kontrolü nota alındı. Paket genelinde beceriye göre değişen lisanslar var. [Kaynak](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/webapp-testing/SKILL.md) |
| OpenAI Skills | İncelenen `gh-fix-ci` Apache-2.0. PR commit'i, ilk hata ve yeni kontrol kanıtını eşleştiren not alındı. Dış betik kurulmadı. [Kaynak](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/gh-fix-ci/SKILL.md) |
| Pydantic AI | MIT. Yapılandırılmış çıktı ve doğrulayıcılar yararlı, mevcut Multi-LLM yönlendirme ve JSON kalite kapısıyla örtüşüyor. Üretimde yeni bağımlılık, sağlayıcı veya otomatik tekrar eklenmedi. [Kaynak](https://github.com/pydantic/pydantic-ai) |
| uv | MIT veya Apache-2.0. Yerel geliştirme için değerlendirildi. GitHub Actions'ın mevcut `pip`, `pip-audit` ve hash sabitleme adımları korunur. [Uyumluluk](https://docs.astral.sh/uv/pip/compatibility/) |
| Playwright CLI ve becerileri | Apache-2.0. İncelenen `@playwright/cli@0.1.25` Node 20+ ister ve Playwright alfa bağımlılıkları taşır. Üretim bağımlılığı yapılmadı. Mobil emülasyon başlık, taşma ve erişilebilirlik denetiminde, görüntü karşılaştırma ise ancak ayrı izinli QA adımında değerlendirilebilir. [CLI](https://github.com/microsoft/playwright-cli) · [Emülasyon](https://playwright.dev/docs/emulation) |

`uv 0.13.9` ve `pip 25.0.1`, CPython 3.12 Linux x86-64 koşucusunda aynı 13 wheel ile karşılaştırıldı. Aynı lock, üç tekrar, yeni hedef dizinler, ağ kapalı ve kurulum önbelleği kapalı kullanıldı. Medyan `pip` 1,091 sn, `uv` 0,137 sn. Her ikisi de değiştirilmiş bir SHA-256 ile sıfır dışı çıkış verdi. Bu kısa yerel deney, GitHub Actions indirme süresi veya kota ölçümü içermez. Tam [devir notu](HANDOFF.md#13b--geliştirme-araçlarını-devralma)

Playwright 1.65.1'in varsayılan tarayıcı indirmesi bu ortamda HTTP 403 döndü. Deney için ayrı kurulan Chromium 158.0.8127.0 ile ağsız Chromium/Pixel 7 emülasyonu tamamlandı. İki markanın mevcut HyperFrames kolajı 1080×1920 düzeninden 360×640 test çerçevesine ölçeklendi. 412 piksel genişliğinde iki başlık çerçeve içinde kaldı. Dış bağlantı ve tarayıcı hatası sayısı sıfırdı. Kontrol DOM yerleşimini ve GSAP zaman çizelgesinin hazır olmasını ölçtü. Ekran görüntüsü veya video dosyası üretilmedi. Deney bağımlılıkları proje kilidine ve Actions'a eklenmedi.

## 13C · Sahne tasarımı, animasyon ve ses incelemesi

27 Kasım 2026. Baz sürüm `4ade22e`. Registry 162 kayıt içerir. Önceki 154 kayıt ve 40 ana uzman korunur. Yedi bilgi kaydı silüet ve materyal ışığı, kolaj odağı, makro ürün beklemesi, sabit tohumlu eskiz, malzemeye bağlı foley ve duraklama incelemesini kapsar. Tek yeni yerel adaptör yalnız hazır kare aralıklarını sınıflandırır. Scene Director uygun kolaj, şehir, mekanizma, bilimsel şema, bariyer ve makro planlarına `craft_review` bilgi kimliklerini ekler. Mevcut kamera, ışık, kaynak, ses, ana motor ve alternatif seçimleri korunur. Yeni bilgi notları render veya ses üretme yetkisi vermez.

| Araç | Doğrulanan lisans, işlem ve seçim |
| --- | --- |
| Blender Skills | Beceri paketi MIT. Blender çalıştırma, render motoruna göre CPU veya GPU kullanır. Paketteki Blender MCP ve çalışma zamanı komutları kurulmadı. Sadeleştirme sonrası final silüeti ile materyal ve etiket ışığı notları mevcut Blender ve Three.js planlarına eklendi. [Sabit depo](https://github.com/arjun988/blender-skills/tree/904f095d8f36a6e72adaebb08d07f884a074743d) |
| Lemo-Opuscar | Güncel depo 99 stil listeliyor. Kod MIT, stil istemleri ve kılavuzlar CC BY-NC 4.0, hak sahibi katkısı olan demo filmleri ve görseller CC BY 4.0. Lisans, kendi filmlerini üretmek için ticari kullanımı ayrıca açıklar. Ses, üçüncü taraf varlık ve model koşulları ayrıdır. Özgün kart odağı notu MIT demo koduna dayanır. Stil metni ve varlık alınmadı. Mevcut CPU ağırlıklı HTML/GSAP hattı kullanılabilir. [Lisans](https://github.com/lemomo-ai/lemo-opuscar/blob/439b98af08b04400f8fd8a8dd19cd773c0c96532/LICENSE) |
| Earshot | Son yayın v1.0.0/`7a7f7c5`, projede sabitlenen sürümle aynı. MIT ve yerel ses sentezi CPU ile çalışır. Kolaj, mekanizma ve makro çekimler için malzeme, temas karesi ve foley kuyruğu notu eklendi. Dinleme modelleri ve uzak sağlayıcılar açılmadı. [Yayın](https://github.com/Leonxlnx/earshot/releases/tag/v1.0.0) |
| Auto-Editor | v31.10.0 sürümü ve depo Unlicense. Yerel ses seviye analizi CPU ile aday aralık sağlayabilir. Ses seviyesi eşiği kelimeleri, sessiz heceleri, ortamı ve maksatlı duraklamaları ayırt etmez. `levels` okuması veya düzenleme öncesi JSON zaman çizelgesi yalnız inceleme girdisi olabilir. CLI kurulmadı. [Sürüm](https://github.com/WyattBlue/auto-editor/releases/tag/31.10.0) · [Seviye denetimi](https://github.com/WyattBlue/auto-editor/blob/e1975ba3921ae67fa270ab9c15be2b1ff45d708d/docs/src/docs/subcommands/levels.md) |
| Video Shotcraft | Paket Apache-2.0, kaynak ses ve müzik ayrı lisanslı. Remotion tabanlı kartlar, tarayıcı yakalama ve Freesound ağı mevcut hattı tekrar ediyor. Makro çekimde açıklamayı taşıyan tek ayrıntı ve sabit okuma aralığı nota alındı. Dış ses ve görüntü aktarılmadı. [Kaynak](https://github.com/Vincentwei1021/video-shotcraft/tree/1152363da5c824b32dba6d8a2ef7f935b677e445) |
| Motion Graphics Director | İncelenen RazorNub paketi MIT. Storyboard ve tipografi mevcut becerilerle örtüşüyor. Yerel şablon değerlendirmesi CPU'da yapılabilir. Referans videodan üretim harici sağlayıcının erişimine ve fiyatına bağlı. Paket bağlanmadı. [Kaynak](https://github.com/RazorNub/motion-graphics-director-skill/tree/5500cb36e6a57d7a58c2b3ffa916f90b3aa89ee5) |
| Agent Video Editing | Adı benzer paketler arasından iamaanahmad deposu incelendi. MIT. FFmpeg, Remotion, MoviePy ve altyazı iş akışları mevcut kurgu hattını tekrar ediyor. CPU yeterliliği kullanılan codec'e, yerel GPU gereksinimi seçilen çözümleyiciye bağlı. Haricî kurulumu veya komutları eklenmedi. [Kaynak](https://github.com/iamaanahmad/agents-video-editing-skills/tree/981466bde5d5044d08cb5af391770bfd16f9c4e4) |
| Motion Canvas | MIT kod, TypeScript/Vite ve tarayıcı tabanlı 2B zaman çizgisi. Kısa geçiş ve easing bilgisi önceki Motion Canvas bilgi kayıtlarında var. Ayrı tarayıcı ve render motoru eklenmedi. [Kaynak](https://github.com/motion-canvas/motion-canvas) |
| Rough.js | MIT. Canvas/SVG eskiz biçimi için standart CPU tabanlı çizim kullanılabilir. Sabit tohum ve düz etiket katmanı fikri mevcut Remotion/SVG için not edildi. Paket kurulmadı. [Kaynak](https://github.com/rough-stuff/rough/tree/56a2762171b1294d643501e8d14f120db6b27bd7) |
| OpenAnimateMyMaps | MIT kod. MapLibre/Three.js için tarayıcı ve WebGL, dış baz haritalar için sağlayıcı koşulları. Natural Earth katmanları kamu malı, OpenStreetMap/Esri atfı ve yeniden kullanım şartları ayrı. Mevcut Atlas hattı korundu. [Kaynak](https://github.com/bouclem/OpenAnimateMyMaps/tree/a7e1c670d77733f183f72804f373674ee018952f) |
| MapCast | MIT kod. Node, Chromium, FFmpeg ve küre sahnesinde WebGL. Kamera boyunca gereken görüntü karoları dışarıdan alınabilir. Natural Earth sınırları tile lisansını kapsamaz. Dış tile erişimi, MCP ve render istemcisi eklenmedi. [Kaynak](https://github.com/21prnv/mapcast/tree/3bef8e84f2f26aedddf3d3d47b2436d85ab24abe) |
| GlobeStudio | MIT kod. Tarayıcı/3B çizim ortamı. Geo varlıklarında world-atlas/us-atlas ISC, world-countries ODbL ve Natural Earth kamu malı. Bugünkü sınır ve basit modern küre temsili tarihî sınırları doğrulamaz. Mevcut Three.js ve tarihî harita kaynak kaydı korundu. [Lisans ve veri](https://github.com/alevizio/globestudio/tree/9bea83ecd91191ee8e23db7198378dfc4810eb31) |
| VoiceStudio | AGPL-3.0 uygulama, motor ve ağırlık lisansları ayrı. Varsayılan OmniVoice ağırlığı CC BY-NC. Bazı yerel motorlar CPU, daha ağır görevler CUDA/MPS kullanabilir. Ses klonlama ve farklı anlatıcılar bağlanmadı. [Kaynak](https://github.com/debpalash/VoiceStudio) |
| MMAudio | MIT depo kodu, yayımlanan model ağırlıkları CC BY-NC 4.0. Yayıncı varsayılan 44 kHz büyük model için 16 bit çıkarımda yaklaşık 6 GB GPU belleği bildiriyor. Ticari yol için ağırlık veya ücretli GPU eklenmedi. [Kod](https://github.com/hkchengrex/MMAudio) · [Ağırlık lisansı](https://huggingface.co/hkchengrex/MMAudio) |

Registry notları metin olarak CPU'da ve API maliyeti olmadan seçilir. Duraklama adaptörü 30 fps ve 30–90 saniyelik kaynak kabul eder. Reels üretim hedefi 60–75 saniyedir. Anlatım ve altyazının aynı kaynağa hizalandığı inceleyen kişi tarafından belirtilir. İlk 90 kare, anlatım ve altyazı aralıklarının 6 kare çevresi ve 12 kareden kısa adaylar korunur. Diğer aralıklar elle inceleme adayıdır. Süre ve zaman kodları korunur. Üst proje kurucuları, model ağırlıkları, ağ erişimli harita ve ses kaynakları, ücretli API ve Instagram paylaşımı bu teslimde kullanılmadı. [Devir](HANDOFF.md#13c--medya-tasarımını-devralma)

## Merkezi viral analiz ve video kalite laboratuvarı

27 Kasım 2026. [Kalite laboratuvarı](config/VIDEO_QUALITY_LAB.md) iki marka için teknik ölçümleri, mevcut 85/100 editoryal değerlendirmeyi ve gerçek Instagram gözlemlerini ayrı raporlar. Ölçümü eksik olan kontrol açık durumla görünür. VMAF hizalanmış referans ve motor kanıtına bağlıdır. Siyah ve donmuş kare adayları insan incelemesine iletilir. Mevcut 162 kayıt korunarak ağsız yerel laboratuvar adaptörü eklendi, toplam 163 kayıt oldu. Tarih ve güzellik ekiplerinde 20'şer ana uzman korunuyor.

Sahneye bağlanan ölçüm ve kaynak sorunları Scene Director'ın önceki yerel kaydıyla yalnız ilgili sahneleri ve bitişik geçişleri yeniden incelemeye alır. On araç mevcut altyapıyla karşılaştırıldı. Bu aşamanın kanıtı ağsız metadata ve komut sözleşmesi testleridir. Gerçek MP4, VMAF ve Instagram performans ölçümü yapılmadı.

## Onaylı iki pilotun üretim doğrulaması

27 Kasım 2026. [Medya final QA Actions akışı](.github/workflows/media_final_qa.yml), sabit onaylı Charon/Sulafat kaynakları, önceki tam MP4'ler, Piri Reis arşiv ve atıf paketi, onaylı görsel ve altyazılarla çalışır. [Girdi kilidi](data/pilot_replay_lock.json) dosya özetlerini doğrular. Kaynak veya zaman çizelgesi eksikse render durur. Güncel Remotion, HyperFrames, Three.js, GSAP, Blender ve FFmpeg sürümleri çıktıdaki `TOOL_VERSIONS.json` dosyasına kaydedilir. Render ve konuşma analizi dış ağsız CPU koşucusunda, yayın ya da sağlayıcı erişimi olmadan çalışır.

Scene Director üretim kesmelerini ve kare aralığına denk gelen özgün altyazı parçalarını planlar. Skill Router'ın seçtiği bilgi notları ve Tool Router'ın çağırdığı açılış adaptörü, çalıştırılan motorlardan ayrı kaydedilir. OpenTimelineIO çekirdek çıktısı gerçek kurgu kesmeleriyle yazılıp geri okunur. İki markanın 40 uzmanı ve 163 Registry kaydı korunur. Yeni LLM, anlatıcı veya görsel API çağrısı yapılmaz.

Önce-sonra raporlarında yerel konuşma hizalaması, ses seviyesi, eldeki anlatıcı dalgasıyla tahmini ses/fon farkı, telefon boyutuna küçültülmüş gerçek altyazı piksel örnekleri, algısal dHash ve FFmpeg siyah/donma aralıkları bulunur. Piksel örneklemesi metin tanıma veya insan onayı değildir. Kesme önerileri ve insan kaynak incelemesi ayrı tutulur. Otomatik sahne onarımı yalnız ölçülen ve sınırlı siyah/donma kusurlarına tek deneme uygular. Yeni video doğrulamayı geçmezse ilk çıktı saklanır. Kabul edilen kurtarmada etkilenmeyen bütün sahnelerin çözümlenmiş kare özetleri eşit olmalıdır. Instagram paylaşımı kapalıdır.

[CPU medya çalıştırması 45988740750](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45988740750) iki markanın render ve ölçümleriyle başarılı. Ana render karşılaştırması aşağıdadır. 216 medyasız ve 15 medya testi toplam 231/231 geçti. JavaScript 2/2 ve Remotion tip kontrolü de geçti.

| Ölçüm | Piri Reis | Nemlendirici için doğru an |
| --- | ---: | ---: |
| H.264/AAC, 1080×1920, 30 fps süre | 67,60 sn | 71,80 sn |
| Ana render, önce → sonra | 285,00 → 261,83 sn | 133,75 → 141,29 sn |
| CPU, önce → sonra | 288,79 → 287,63 CPU-sn | 339,47 → 351,14 CPU-sn |
| Tepe süreç ağacı RSS, önce → sonra | 4.090 → 3.845 MiB | 1.805 → 2.546 MiB |
| Aynı analizde ortalama altyazı başlangıç farkı, önce → sonra | 64,0 → 107,2 ms | 17,9 → 17,9 ms |
| Son miks, LUFS / dBTP | −18,63 / −4,18 | −15,34 / −1,27 |

Tarih altyazı zamanlamasında eşik dışı iki sahne aralığı var. 25 mobil örneğin 22'sinde ölçülebilir altyazı pikseli bulundu. Güzellikte 47/47 altyazı senkronu ölçüldü. Mobil örneklerden biri güvenli alan denetiminde işaretlendi. İki videoda ilk görüntü ve algılanan ilk sözcük sıfırıncı karede. Siyah/donmuş kare, örneklenmiş görsel tekrar ve ses dengesi kontrolleri geçti. Zaman damgalı onaylı altyazılar korundu. Otomatik onarımı tetikleyecek sınırlı bir siyah/donmuş kare aralığı bulunmadı. İki çıktı insan incelemesinde.

- [Piri Reis MP4 ve rapor paketi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45988740750/artifacts/15193542324)
- [Güzellik MP4 ve rapor paketi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45988740750/artifacts/15192478473)

## 15A.1 · Onaylı pilotların altyazı onarımı

27 Kasım 2026. Çalışma `5d3b004` ve [15A #5 medya paketleri](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/45988740750) üzerinden yürütüldü. Altyazı ve mobil güvenli alan kusurları 15A kalite raporundan seçildi. Scene Director, ilgili kare aralıklarını ve bitişik geçişleri işaretledi. Tarihte Remotion mevcut arşiv görselleri, paralaks ve HyperFrames kolajıyla ilgili kareleri oluşturdu. Güzellikte FFmpeg mevcut açılış görüntüsüne aynı altyazıyı daha geniş yan boşlukla yerleştirdi.

| Ölçüm | Piri Reis | Nemlendirici için doğru an |
| --- | ---: | ---: |
| Onarım aralığı, bitiş hariç | 76–120 ve 1945–1950. kareler | 58–113. kareler |
| Kayıpsız onarımda değişen / aynı kalan kare | 49 / 1.979 | 55 / 2.099 |
| Ortalama altyazı başlangıç sapması, önce → sonra | 63,2 → 10,4 ms | 18,3 → 18,3 ms |
| En büyük altyazı sapması, önce → sonra | 1.320 → 60 ms | 340 → 340 ms |
| Mobil altyazı örnekleri | 25/25, ihlal 0 | 47/47, ihlal 0 |
| Görünür kesme adayı / kontrol edilen plan sınırı | 4 / 14 | 5 / 11 |
| En büyük kesme sapması / beklenmedik kesme | 0 kare / 0 | 4 kare / 0 |
| İlk sınırlı render / kayıpsız birleştirme | 34,06 / 49,66 sn | 8,60 / 30,45 sn |

Charon kaydında ilk işaretli cümle 2,52. saniyede başlıyor. Altyazı başlangıcı 3,84’ten 2,533’e alındı ve sapma 13 ms oldu. 15A’da son sahne için 857 ms p95 raporlanmıştı. Aynı AAC izinin bu oturumdaki yeniden ölçümünde son altyazı için 20 ms bulundu. Başlangıcı 64,833’e alındı, son ölçüm 7 ms. Güzellikte önceki piksel denetimi açık renkli arka planı işaretlemişti. Altyazının koyu zemin üzerindeki harfleri 360 piksel örnekte yatay 76–284’ten 86–273’e çekildi. Ölçülen kontrast 10,82’den 10,89’a çıktı. Altyazının eski kutu kenarı aynı 55 kare içindeki onarıma dahil edildi.

Kayıpsız birleştirmede kapsam dışındaki kareler ve iki AAC akışı özetleriyle doğrulandı. İndirme için hazırlanan 1080×1920, 30 fps H.264 High/AAC kopyalar ayrıca ölçüldü ve bütün teknik kapıları geçti. Görünür kesmeler PySceneDetect ile önceki MP4 ve kurgu sınırlarına göre doğrulandı. Sürekli kamera ve geçiş bölgelerinde orijinal üst görüntü katmanının kare özetleri kayıpsız kopyada eşleşti. Mobil denetim her altyazının orta karesini örnekler. İnsan yayın onayı gereklidir.

- `Piri_Reis_15A1.mp4` SHA-256 `d0337652842ba5259800f9565903cb70ec08377507af2e27d36548e3d82be0c9`
- `Nemlendirici_15A1.mp4` SHA-256 `dc408dda486437aa552f43f82ebc76faede8a545ea2aec9afcafbb7bcf186b77`
- Yerelde 234 Python testi tam çalıştırmada geçti. Sonradan eklenen hedef seçimi testi de geçti. İki JavaScript testi, Remotion tip kontrolü, iki OTIO sözleşmesi ve altı izin sözleşmesi geçti. 20 iş akışının izin denetiminde bulgu yok.
- 40 ana uzman ve 163 Registry kaydı doğrulandı. Ücretli API çağrısı 0, Instagram otomatik paylaşımı kapalı.

## 15B · Yeni konular ve günlük kapasite

27 Kasım 2026. Başlangıç `e7c8f5d`. Günlük işletim hedefi iki markada toplam **2 Reels ve 20 sessiz hikâye**. Sıralı kapasite iş yükü 3 tarih ve 2 güzellik Reels planı, tarih için 10 PNG ve güzellik için 10 PNG olarak kuruldu. Havuzdaki yeni kimlikler, başlıklar ve hikâye metinleri depo kataloglarıyla karşılaştırıldı. [Konu, iddia ve kaynak kayıtları](data/capacity_15b.json)

| İş | Ölçülen çıktı | Duvar saati | CPU süresi | Tepe süreç ağacı RSS |
| --- | --- | ---: | ---: | ---: |
| Gerçek sessiz hikâye | 20 farklı 1080×1920 PNG | 2,67 sn | 2,72 CPU-sn | 51,7 MiB |
| Editoryal ve kurgu planı | 5 plan, 50 sahne ve doğrulanmış 5 OTIO dosyası | 0,33 sn | 0,20 CPU-sn | 55,4 MiB |
| Görsel render simülasyonu | 5 sessiz 70 sn, 1080×1920, 30 fps MP4 | 103,57 sn | 286,71 CPU-sn | 586,4 MiB |
| Simülasyon ölçümü | 5/5 siyah ve donmuş kare denetimi | 20,96 sn | 49,46 CPU-sn | 129,1 MiB |
| Tek sıralı koşu | Planlar, hikâyeler, simülasyonlar ve denetimler | **127,61 sn** | **339,18 CPU-sn** | **586,4 MiB** |

CPU koşucusunda 9 erişilebilir mantıksal çekirdek ve 9.967 MiB RAM vardı. Kültepe ve fırça planları, simülasyonları ve ölçümleri ile 20 gerçek hikâyenin aşama toplamı **53,49 sn**. Bu, iki video için aynı koşudan alınan bir alt küme. Onaylı seslendirme, nihai görüntü montajı, tam medya QA ve insan incelemesi için günlük kapasite ölçülemedi.

- **Tarih** Kültepe’de gümüş borcunun kaydı, Lewis satranç taşlarının ait olduğu takımlar ve Ife’de kayıp mum dökümü. Kaynaklarda olasılık olarak verilen buluntu yeri, atölye ve kimlik sınırları anlatıda korundu. [The Met](https://www.metmuseum.org/art/collection/search/325857) · [National Museums Scotland](https://www.nms.ac.uk/discover-catalogue/the-story-of-the-lewis-chess-pieces) · [The Met · Ife](https://www.metmuseum.org/essays/ife-terracottas-1000-1400-a-d)
- **Güzellik** Makyaj fırçasının kurutulması ve göz makyajı aplikatörü hijyeni. İddialar tüketici rehberiyle sınırlı. Sağlık uyarıları sahneye bağlı ve son insan incelemesi gerekiyor. [AAD](https://www.aad.org/public/everyday-care/skin-care-secrets/routine/clean-your-makeup-brushes) · [FDA](https://www.fda.gov/cosmetics/cosmetic-products/eye-cosmetic-safety)
- **Tam Reels 0/5.** Onaylı Charon ve Sulafat kayıtları önceki pilot metinlerine bağlı. Yeni metinlerle eşleşen kayıt yok. Üç tarih konusu için tam belgesel görsel paketi de inceleme bekliyor. Hikâye ve simülasyonlarda proje içi özgün şemalar kullanıldı. Dış fotoğraf ve müzik aktarılmadı.
- Tarih ve güzellik kadrolarından plan başına 20 çevrimdışı uzman brifi hazırlandı. Skill Router bağlamı, Tool Router yerel öndenetimi ve ölçüm yorumunu, Scene Director sahne kararlarını ve OpenTimelineIO kare sırasını kaydetti. Viral Analiz beş editoryal plana 96–100 verdi. Eşik 85. Kalite Laboratuvarı simülasyonlarda yalnız ölçülen kontrolleri değerlendirdi. Gerçek Instagram performansı ve tam sesli video kapıları bekliyor.
- Mevcut 15A.1 sahne onarımı, 40 uzman, 163 Registry kaydı ve 235 Python testi korundu. İki kapsam regresyonuyla 237 Python testi birlikte geçti. İki JavaScript testi ve Remotion tip kontrolü başarılı. Üretimde ücretsiz ve ücretli sağlayıcı çağrısı 0. Instagram otomatik paylaşımı kapalı.

## 15C · Dijital insan ve konuşan fotoğraf

28 Kasım 2026. Devralınan taban `1f7e9b9`. [Aday ve lisans incelemesi](AVATAR_15C.md) GitHub, Skills.sh, Codex uyumlu beceriler ve ücretsiz bulut koşullarını kapsar. SadTalker CPU modunu belgeliyor, ancak gereken yüz şablonunun ticari izni doğrulanmadı. NSR Engine CPU’da kamera hareketini aktarıyor ve tek WAV dosyasından hareket çıkarmıyor. Açık ağırlıklı ve sesle hareket üretebilen Ditto için MediaPipe kullanan ağsız bir Linux CPU denemesi yapıldı.

Skill Registry 163, ana uzman sayısı 40 (tarih 20 ve güzellik 20). Üretim entegrasyonları, otomatik sahne onarımı ve kalite eşikleri korunuyor. Ücretli API çağrısı 0. Instagram otomatik paylaşımı kapalı.

Sokollu Mehmed Paşa minyatürü ve Charon'la gerçek 9 saniyelik konuşan fotoğraf örneği üretildi. Dört CPU'da 217,14 sn, 840,53 CPU-sn ve 1.426,66 MiB tepe RSS ölçüldü. Yüz ağı 75/75 karede bulundu. En iyi ses enerjisi/ağız açıklığı korelasyonu 0,0614. Ağız ile konuşma arasındaki eşleşme üretim için doğrulanamadı ve 8,33 fps örnek doğrulanmış son medya sözleşmesini karşılamıyor. Entegrasyon kararı kapalı. [Deneme, ölçüm ve dosya özeti](AVATAR_15C.md#gerçek-cpu-denemesi)

## 15D · Graphify, ECC ve bağlam ölçümü

28 Kasım 2026. `f77323bbd9a07bb20235795e37032a4283933209` kod tabanında Graphify 0.9.121'in çevrimdışı yapısal çıkarımı **122 dosya, 1.309 düğüm, 4.234 bağ** üretti (5,137 sn). Beş gezinme sorusunda sekiz dosya/satır hedefinin tamamı tam kaynak, hedefli arama ve Graphify ile bulundu. `tiktoken 0.14.0 / o200k_base` ile **22.124 tam-dosya tokeni → 2.747 Graphify tokeni (%87,6 azalma)** ölçüldü. Hedefli `git grep` 357 token verdi. Sorgu başına üç çalıştırmanın medyanları toplamında Graphify 1.198,75 ms, hedefli arama 18,11 ms. Ölçüm araç yanıtı metniyle sınırlı.

[Graphify ve ECC teknik kaydı](GRAPHIFY_15D.md) kaynakları, güvenlik koşullarını, Actions ve saklama biçimini açıklar. Mevcut uzman, Registry, üretim, sahne onarımı ve yayın ayarları korundu. Model/API çağrısı 0. Instagram otomatik paylaşımı kapalı.

### 15D · Kalıcı özel grafik arşivi

`turk-tarihi-icerik-graph` kişisel PRIVATE depo olarak oluşturuldu. İlk arşiv işi `c3ed478` grafiğini ve kaynak commit/SHA-256 kaydını yazdı. Oturum dışından depo sorgusu HTTP 404 döndürdü. Her yeni main commit'i GitHub Actions CPU işinde ayrı sürümlenir. Zincir kendiliğinden her gün taranır ve elle de tetiklenebilir. Üretim deposundan anahtar aktarılmaz. [Arşiv doğrulaması](GRAPHIFY_15D.md#kalıcı-özel-arşiv)

## 15E · Ücretsiz metin kapasitesi

28 Kasım 2026. [FreeLLMAPI ve sağlayıcı karşılaştırması](FREE_LLM_15E.md) sekiz adayın güncel kota ve lisans kayıtlarını kapsar. Cloudflare Gemma 4 iki Türkçe görevi geçti. OpenRouter Nemotron iki geçerli Türkçe JSON üretti ve tarih açılışı uzunluk ölçütünü kaçırdı. Gemini Free Tier proje onayı bu koşuda yoktu. GroqCloud GPT-OSS 20B öncelikli yeni aday, gerçek proje erişimi doğrulanamadı.

Dört canlı ücretsiz inference çağrısı ve iki salt okunur plan/kota isteği yapıldı. Ücretli API çağrısı 0. Yeni üretim sağlayıcısı eklenmedi. 40 uzman, 163 Registry kaydı, Multi-LLM sırası, medya ve yayın güvenlik eşikleri korundu. Instagram otomatik paylaşımı kapalı. [Actions ölçümü](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46079472737)

## 15F · OpenMontage ve profesyonel sahne incelemesi

28 Kasım 2026. [15F karşılaştırması](OPENMONTAGE_15F.md) OpenMontage'ın güncel `2e003e65` revizyonunu, 163 mevcut Registry kaydını ve ücretsiz gerçek stok/arşiv koşullarını kapsar. Önceki OpenMontage inceleme notları korunarak sinematik kamera, kanıt planı, hareket durakları, yüzey ışığı, grafik okuma sırası, arşiv kaydı, olay sesi ve referans çekim günlüğü için sekiz özgün not eklendi. 40 ana uzman, toplam 171 Registry kaydı.

Scene Director inceleme görevlerini sahneye taşır. Video Kalite Laboratuvarı ve Tool Router, yalnız sağlanan referans çekim günlüğünden süre, gözlem kapsamı ve insan incelemesi bekleyen sahne kayıtları üretir. Teknik ve editoryal eşikler, OTIO, sahne onarımı ve mevcut render rotaları korundu. Yeni video, ücretli API ve Instagram paylaşımı yok.

## 15G · Günlük içerik kapasitesi doğrulandı

28 Kasım 2026. **3 tarih Reels, 2 güzellik Reels ve 20 sessiz hikâye** hazır. Beş önceki sahne planı, beş gerçek anlatım ve Lewis çıktısı korundu. Hikâyelerde 10 tarih ve 10 güzellik PNG’si, 1080×1920, 20 ayrı SHA-256 ve 160 güvenli metin katmanı doğrulandı. Hikâye renderı önceki koşuda 2,665 sn, 2,671 CPU-sn ve 130,9 MiB tepe RSS ölçüldü.

| Konu | Anlatıcı | Süre (sn) | Editoryal | En büyük altyazı sapması | Mobil altyazı | Geçişler | Onarım |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Lewis · Satranç Taşları | Charon | 64,7 | 96/100 | 20 ms | 30/30 | 9/9 | 7 sahne, 523 kare ve ses izi korundu |
| Kültepe · Kil Borç Kaydı | Charon | 63,77 | 94/100 | 20 ms | 32/32 | 9/9 | 4 sahne, 1071 kare ve ses izi korundu |
| Ife · Kayıp Mum Dökümü | Charon | 60,30 | 94/100 | 20 ms | 28/28 | 9/9 | 1 sahne, 1611 kare ve ses izi korundu |
| Fırça Kurutma | Sulafat | 62,20 | 98/100 | 20 ms | 30/30 | 9/9 | Gerekmedi |
| Göz Makyajı Aplikatörü | Sulafat | 61,47 | 98/100 | 20 ms | 29/29 | 9/9 | 2 sahne, 1393 kare ve ses izi korundu |

Dört yeni MP4’ün dokuz teknik kontrolü geçti. 1080×1920 H.264/AAC, 30 fps ve SHA-256 dosyadan doğrulandı. Mobil güvenli alan ihlali 0. Lewis dahil her video için yayın öncesi insan onayı gereklidir. Teknik ölçümler, kaynak ve lisans makbuzları, önce/sonra onarım raporları ve OpenTimelineIO dosyaları Actions paketlerindedir. Göz aplikatörü ilk koşuda beşinci sahnenin kelime zamanını doğrulayamadı. Sabitlenmiş küçük Whisper modeli aynı Sulafat sesini hizaladı. Altıncı sahnedeki 240 ms tek sözcük önceki altyazıya eklendi. Onuncu sahnedeki 600 ms sapma gerçek ses başlangıcına göre düzeltildi. Son iş, ölçülmüş MP4’ü yeniden kullanarak yalnız bu iki sahneyi onardı. [İlk render](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46147715090) · [Göz aplikatörü](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46149497174)

| Konu | Remotion duvar süresi (sn) | Ölçülen adımlar toplamı (sn) | CPU-sn | Tepe süreç ağacı RSS (MiB) |
| --- | ---: | ---: | ---: | ---: |
| Kültepe · Kil Borç Kaydı | 87.20 | 274.85 | 492.29 | 4441.2 |
| Ife · Kayıp Mum Dökümü | 103.29 | 317.64 | 639.69 | 4138.8 |
| Fırça Kurutma | 94.78 | 178.99 | 300.94 | 5580.9 |
| Göz Makyajı Aplikatörü | 94.98 | 317.71 | 589.32 | 5160.9 |

Render ve kalite adımları dört çekirdekli standart GitHub CPU işleri içinde ağsız çalıştı. Önceki ücretsiz Gemini koşusu, anahtarın kendisini loglamadan Free Tier eşleşmesini doğruladı. Önceki 7 istek 1.975 giriş ve 10.684 çıkış tokeni bildirdi. Bu renderlarda yeni seslendirme, sağlayıcı isteği veya token tüketimi yok. Ücretli API çağrısı ve maliyeti 0. [Ücretsiz ses makbuzları](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46111381101)

Graphify 0.9.121 `4056667672d4eb132726fb2abae7009d3e81ccba` üzerinde 125 dosya, 1.335 düğüm ve 4.348 kenarı doğruladı. Beş mimari sorguda tam kaynak 23.134, Graphify 2.769 ve hedefli Git Grep 365 `o200k_base` tokeni üretti. Beş bilinen üretim simgesi kaynak satırından kontrol edildi. Render ve onarımda Remotion, FFmpeg, faster-whisper, Scene Director, OpenTimelineIO ve Video Kalite Laboratuvarının mevcut yolları kullanıldı. Önceki test envanteri, 40 uzman, 171 Registry kaydı ve kalite eşikleri korundu. Instagram otomatik paylaşımı kapalı. [Graphify kıyaslaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46146347869)

## 15H · Video Shotcraft ve çekim incelemesi

28 Kasım 2026. [Video Shotcraft incelemesi](SHOTCRAFT_15H.md) Apache-2.0 lisanslı `457f3a1` aynasını ve 152 çekim kartının kategorilerini kapsar. Masaüstü yeniden kadraj, okunur üçlü ayrıntı, kareye bağlı SVG çizimi ve kesme ile ses olayı farkı için dört yerel beceri eklendi. Önceki 171 kayıt birebir korunarak toplam 175’e ulaşıldı. 40 ana uzman ve mevcut medya entegrasyonları korundu.

Skill Router seçimleri Scene Director ve Video Kalite Laboratuvarına bağlandı. Sağlanan kare gözlemlerinden kesme/plan, kesme/ses ve ızgara/ses farkları ayrı raporlanır. Teknik eşikler ve sahne süreleri mevcut hatla belirlenir. Üst deponun şablonu ve medya varlıkları eklenmedi. Önceki beş Reels ve 20 hikâye yeniden üretilmedi. Yerel 243 Python testi geçti. Ücretli API çağrısı 0. Instagram otomatik paylaşımı kapalı.

## 15I.1 · Sinematik üretim temeli

28 Kasım 2026. `stage-15i-cinematic` dalındaki yeni 15G tarzı taslaklar 1080×1920 tam tuvali kullanır. Görsel çerçevesi, sunum kartı ve `contain` yerleşimi yeni üretim yolundan kaldırıldı. Sahne başına odak noktası ve kamera hareketi, markaya göre palet, altyazı ve kaynak etiketi kullanılır. Çerçeveli eski kompozisyon, SHA-256 ile eşleşen 15G onarım dosyalarını kendi düzeninde korumak için ayrı girişte durur.

Genel Yayın Yönetmeni görsel yöntemi yerelde önerir. Scene Director seçimi, Tool Router onaylı çalıştırılabilir bağlantıyı ve mevcut ortamı denetler. Görsel sahnelerde Remotion ve GSAP, lisansı kayıtlı stok sahnelerde FFmpeg yeniden kadrajı kullanılır. `CINEMATIC_EXECUTION.json` talep edilen ve seçilen motoru, varsa geri dönüş gerekçesini ve ilk görsel yürütmenin çıktı özetini ayrı kaydeder. Blender, Three.js ve HyperFrames mevcut bağımsız girişlerinde korunur. Günlük sahne adaptörü eksik motorlar bu akışta Remotion'a döner ve raporda çalışmış sayılmaz. Shotcraft ve OpenMontage uzman notu olarak kalır.

Marka görünümü ve dikey platform güvenli alanı, görsel katmandan ayrı girişlerdir. Uzman veya platform ekleme yetkilendirmesi bu aşamaya dahil değildir. Günlük görsel yönlendirme yerel çalışır. Codex, Work veya OpenAI API üretim bağımlılığı eklenmedi. 40 ana uzman, dört mevcut tarih destek görevi ve 175 Registry kaydı doğrulandı. Otomatik Instagram paylaşımı kapalıdır.

Grafik başlangıçta tam dal commit'i `de1ddc6` ile eşleşti. Kod commit'i `d0b71f8` için Graphify 0.9.121 code-only ile yeniden çıkarılıp doğrulandı. 130 dosya, 1.413 düğüm ve 4.580 kenar içerir. Grafik SHA-256 özeti `65886c40f6f7778aca1f215773ac89b9f42c7e2c3b7cec925e1d5d87c592c3a1`. Mimari sorgu Graphify, bilinen simgeler Git Grep ile kontrol edildi. Grafik model isteği 0.

247 Python testi, 2 JavaScript testi ve TypeScript kontrolü geçti. Medyasız kapı 231 testi çalıştırır, 16 medya testini tam pakete bırakır. Yerel Remotion testi sentetik yatay kaynağın 1080×1920 tek karede sağ ve sol kenarı doldurduğunu, FFmpeg testi de aynı boyutta altı kareyi ve çıktı özetini doğruladı. Toplu render, yeni gerçek Reel veya ücretli API çağrısı yapılmadı. Gerçek konu üzerinde sinematik estetik değerlendirmesi ayrı aşamadır.

## 15I.2 · Sahne bazında gerçek animasyon motorları

28 Kasım 2026. Çalışma `cb1e004` üzerinden sürdü. Genel Yayın Yönetmeni, onaylı stok görüntüyü ve arşiv fotoğrafını korur. Görsel kaynak verilmeyen sahnelerde konu ve Scene Plan aynı yöntemi destekliyorsa HyperFrames kolajını, Blender cilt kesitini ya da Three.js katman, harita, şehir veya mekanizma tarifini seçebilir. Scene Director süre ve 3B sahne sınırını, Tool Router mevcut envanterdeki rol, lisans, güvenlik ve ücretsiz kullanım şartlarını denetler.

| Motor | Kısa yerel medya kanıtı |
| --- | --- |
| Blender 4.3.2 | Temsilî cilt kesiti, 6 kare, 2,578 sn. |
| Three.js | Bakım katmanı 5,115 sn ve tarih mekanizması 4,572 sn. İkisinde de 6 kare. |
| HyperFrames 0.9.90 | Kart kullanmayan tam ekran kolaj, 6 kare, 3,055 sn. |
| Depth Anything V2 Small | SHA-256 ile sabitlenmiş Apache-2.0 ONNX. CPU derinlik haritası ve iki RGBA katmanı, 1,242 sn. |
| Remotion ve GSAP | Derinlik katmanları ve yerel satır açılışı, 6 kare, paylaşılan toplam 5,764 sn. |
| FFmpeg | Stok katmanını yeniden kadrajlama, 6 kare, 0,226 sn. |

Her MP4 1080×1920, 30 fps ve altı farklı çözümlenmiş kare içerir. Süreler aynı koşucuda sahne kapısının ve yerel çıktı dönüştürmesinin duvar saatidir. [Test makbuzları](CINEMATIC_15I2_TESTS.json) dosya adlarını, süreleri, SHA-256 değerlerini ve tekrar doğrulamasında hangi ara çıktının yeniden kullanıldığını kaydeder. Manim MIT lisanslı mevcut girişte denendi. Koşucuda Manim çalıştırılabilir dosyası bulunmadı ve günlük etkinleştirme yapılmadı. AnimeFX paketinin Registry kaydı referans olarak kaldı. Yerel `lines-reveal` uyarlaması Remotion içinde gerçek karelerde sınandı.

Günlük yol `CINEMATIC_EXECUTION.json` raporunu hazırlar. Çıktı ve makbuzları `CINEMATIC_SCENES` altında tutar. Sahne tarifi, kaynak özeti ve çıktı özeti aynıysa başarılı katman yeniden kullanılır. Eksik, değiştirilmiş veya başarısız bir katman yalnız kendi sahnesini yeniden üretir. Onarım geçerliyse etkilenen dışındaki bütün görüntü kareleri ve ses özeti korunur. Seçilemeyen veya başarısız özel sahne, tam ekran Remotion katmanına döner.

Yerel üretimde palet, dil ve platform güvenli alanı birbirinden bağımsız girişlerdir. Yeni uzman ya da sosyal medya yayını kurulmasına gerek kalmadan tasarım profili tanımlanabilir. Mevcut 40 uzman, dört tarih destek görevi ve 175 Registry kaydı değişmedi. 249 Python, 233 medyasız Python, 2 JavaScript testi ve TypeScript kontrolü geçti. Tam Reels ve toplu üretim çalıştırılmadı. Ücretli API çağrısı 0. Codex, Work veya OpenAI API günlük görsel üretim bağımlılığı değildir. Instagram otomatik paylaşımı kapalıdır.

## 15I.3 · Gerçek sinematik önizlemeler

28 Kasım 2026. `stage-15i-cinematic` dalında doğrulanmış `382ca40` ve onunla eşleşen Graphify 0.9.121 code-only grafiği kullanıldı. Geniş ilişkiler grafikten, bilinen girişler Git Grep ile doğrulandı. İki gerçek 20 saniye, 1080×1920 ve 30 FPS önizleme hazırlandı. Eski 15G sürümleriyle aynı kaynak zaman aralıkları 40 saniyelik önce–sonra MP4'lerde art arda izlenebilir.

| Önizleme | Onaylı ses | 15G kaynak aralığı | Teknik sonuç |
| --- | --- | --- | --- |
| Kültepe kil tableti | Charon | 02,30–22,30 sn | 600 kare, 9/9 mobil altyazı, en düşük 16,6:1 kontrast, -16,53 LUFS |
| Göz makyajı aplikatörü | Sulafat | 00,00–20,00 sn | 600 kare, 10/10 mobil altyazı, en düşük 17,63:1 kontrast, -17,04 LUFS |

[Ölçüm, kare ve motor makbuzları](CINEMATIC_15I3_EVIDENCE.json) son dosyaların sayısal değerlerini, süreleri, SHA-256 özetlerini ve kaynak aralıklarını tutar. WAV ve altyazı mevcut onaylı 15G paketlerinden alındı. Arşivlenmiş konuşma çapalarına göre zaman ekseni korundu. Kültepe fotoğrafının The Met tarafından sunulan aynı katalog ve boyuttaki JPEG varyantı makbuzda ayrıca işaretlendi. Stok görüntünün dosya özeti 15G ile eşleşir. Müzik ve kesme sesleri yerelde üretildi ve konuşma duyulduğunda arka plan kısıldı.

Genel Yayın Yönetmeni iki konuyu da yerel kurallarla inceledi ve 175 Registry kaydıyla 40 ana rolün eşleşmesini raporladı. Mevcut editoryal senaryo indeksi Kültepe için 94, güzellik için 98. Teknik ve estetik değerlendirme ayrıdır. Tarihte Depth Anything V2 Small, HyperFrames, Three.js, Remotion ve GSAP; güzellikte Blender, FFmpeg, Remotion ve GSAP konuya uygun sahnelerde çalıştı. İki ses miksini ve MP4 karşılaştırmasını FFmpeg tamamladı. Cilt modeli yerine markasız aplikatör canlandırması yapıldı. Genel kil zarf şeması gerçek arşiv fotoğrafı olarak sunulmadı.

Gerçek kare incelemesi Kültepe'de boş kalan bağlam sahnesini ve fazla düzgün kil yüzeyini tespit etti. Yalnız `s02` ve `s04` yeniden işlendi. Kayıpsız montajda dışarıdaki 334 karenin çözülmüş özeti ve AAC ses verisi aynen eşleşti. Dağıtım MP4'ü bu montajdan kodlandı. Güzellikte aynı izinli stok çekimin iki farklı zaman penceresi kullanıldığı estetik raporda belirtilir. Teknik kapılar geçildi. İçerik ve estetik onay kullanıcıda.

Manim 0.22.1 için izole wheel ön kontrolü yapıldı. Uyumlu ManimPango wheel'i ve yerel Cairo/Pango geliştirme ortamı bulunmadığından test ertelendi. 252 Python testi, 236 medyasız test, 2 JavaScript testi ve TypeScript kontrolü tamamlandı. 40 ana uzman, dört tarih destek görevi ve 175 Registry kaydı korundu. Model ve ücretli API çağrısı 0. Tam Reels ya da toplu üretim çalıştırılmadı. `main` birleşimi ve Instagram otomatik paylaşımı açılmadı.

## 15J · REA-Video ve görsel öğrenme laboratuvarı

28 Kasım 2026. `c2ae130` ile eşleşen Graphify code-only grafiği ve Git Grep kullanıldı. Kullanıcı değerlendirmesi Kültepe 5,5/10, göz makyajı aplikatörü 6/10. Teknik önizlemeler geçerli, estetik onay bekliyor. [REA-Video incelemesi](REA_VIDEO_15J.md) ve [gerçek ölçüm kaydı](VISUAL_LEARNING_15J_EVIDENCE.json) güncel.

Apache-2.0 REA-Video'nun sabit `70a0d5e` revizyonundan seçili yerel CPU modülleri ağ soketleri kapalı ve anahtarsız ortamda çalıştı. Kültepe 8,422 sn, güzellik 7,889 sn sürdü. Her 600 karelik önizlemede dört plan bulundu. Kültepe'de aynı kil tablet 14,133 sn, güzellikte aynı stok kaynak iki planda 12,100 sn kullanıldı. Cümle denetimi Kültepe'de 2 desteklenen, 2 kısmi ve 1 eksik. Güzellikte 2 desteklenen, 1 kısmi ve 2 eksik. Ölçüm, kullanıcı estetik puanının yerine geçmez.

Normalleştirilmiş JSON; Skill Router, Scene Director, Genel Yayın Yönetmeni ve Video Kalite Laboratuvarına danışma kanıtı verir. 175 Registry kaydı, 40 uzman ve eski yayın kapıları korundu. Bu turda üçüncü tarafa ait profesyonel referans denenmedi. Yeni video, dış görsel model veya ücretli API çalıştırılmadı. Günlük üretimde Codex ve Work bağımlılığı yok.

## 15J.1 · Yerel REA-Video ve VIDEO.md

29 Kasım 2026. `stage-15i-cinematic` üzerinde `9d5c9ca` ile eşleşen Graphify code-only grafiği ve Git Grep kullanıldı. REA-Video'nun kendi CLI'ı ağsız CPU ortamında aynı iki onaylı 15I.3 MP4'ünden VIDEO.md v1 paketlerini üretti. Kültepe 20,471 sn, güzellik 22,635 sn sürdü. İki paket de biçim doğrulamasını geçti ve önceki dört plan sınırını kare düzeyinde yeniden buldu. Eksik zaman çizelgesi ve geçersiz sürüm reddedildi. Hatalı içerik iddiası biçimden geçebildi ve güzellikte stok/Blender üretim etiketleri makbuzlarla çelişti. [15J.1 raporu](REA_VIDEOMD_15J1.md) · [Ölçüm ve doğrulama kanıtı](REA_VIDEOMD_15J1_EVIDENCE.json)

258 Python testi geçti. 40 uzman, 175 Registry kaydı ve mevcut entegrasyonlar korundu. Yeni video ve ücretli API çağrısı yok. Günlük üretime Codex veya Work bağımlılığı eklenmedi. Instagram otomatik paylaşımı kapalı.

## 15J.2 · Profesyonel referans analizi

NASA Apollo 11 belgeseli, CC BY Radfar güzellik tanıtımı ve Pexels ürün çekimi yerel CPU'da incelendi. Üretim makbuzu ile kaynak tekrar denetimi ve cümlede geç gelen görsel destek tanısı mevcut görsel öğrenme rotasına bağlandı. 34 hedefli test geçti. Yeni video render edilmedi. [Rapor](PRO_REFERENCE_15J2.md) · [Ölçümler](PRO_REFERENCE_15J2.json)

## 15K · Geliştirme için REA yazılım analizi

REA 6.10.1, MIT lisanslı FFmpeg Concat kaynağını ağsız olarak inceledi. 16 dosya, 15 JS ayrıştırması, 121 bulgu ve 156 grafik ilişkisi kaydedildi. Yerel geliştirme komutu gerçek kaynak ve simge bağlantısı kapısıyla test edildi. Günlük üretim ve MCP ayarları değişmedi. [15K raporu](REA_SOFTWARE_15K.md)

## 15L · Yerel Türkçe TTS karşılaştırması

Pocket TTS Turkish, Ahenk Cep ve Okur ile beş gerçek CPU okuması üretildi. SHA-256 doğrulanan mevcut Charon ve Sulafat kayıtları aynı metinden dinleme karşılaştırmalarına alındı. Ahenk Cep güzellik örneğinde 16/16 kelime eşleşmesi verdi. Tarih adayları özel ad ve akıcılık incelemesi gerektiriyor. Açıkça izinli yerel yedek güzellik testinde gerçek WAV üretti. 21 hedefli test geçti. Günlük anlatıcılar ve Instagram ayarı değişmedi. [Rapor](LOCAL_TTS_15L.md) · [Ölçümler](LOCAL_TTS_15L_EVIDENCE.json)

## 15M · Ücretsiz yapay zekâ video motoru

Hugging Face'in herkese açık Wan2.2 I2V-A14B Lightning demosunda iki gerçek 3,3125 sn örnek üretildi. Efes ve kozmetik kliplerinin doğal kare hızı, siyah/donmuş kare sinyalleri ve REA hareket çıktıları yerelde ölçüldü. LTX metinden video denemesi 120 sn isteğe karşı 56 sn kota nedeniyle çıktı oluşturmadı. [Motorlar, lisans ve GPU erişim raporu](AI_VIDEO_15M.md) · [Ölçüm ve kaynak makbuzları](AI_VIDEO_15M_EVIDENCE.json)

AI Video Router, Scene Director ve Tool Router'a ücretli çağrı içermeyen isteğe bağlı laboratuvar kararı ve yerel kalite incelemesi ekler. Girdi hash'i, dönüştürme izni ve ücret/kota doğrulaması ayrı kapılardır. Yeni günlük üretim rotası, tam Reels, ücretli hizmet veya otomatik yayın açılmadı. Mevcut motorlar, 40 uzman, 175 Registry girdisi, Charon ve Sulafat korundu.

## 15N · Bağımsız medya üretimi ve maliyet denemesi

29 Kasım 2026. Açık lisanslı Reşit Taşı fotoğrafları ve özgün şemalarla 64,63 saniyelik Charon Reels'i, FDA etiket bilgisiyle 69,53 saniyelik Sulafat Reels'i ve 20 sessiz hikâye GitHub Actions üzerinde gerçek olarak üretildi. Hikâyelerin 13'ü bayt düzeyinde korundu, 7 tarih illüstrasyonu yerinde düzeltildi. [Maliyet ve kalite raporu](DAILY_MEDIA_15N.md) · [Makine okunur kanıt](DAILY_MEDIA_15N_EVIDENCE.json)

Ücretsiz Gemini projesinden iki gerçek TTS yanıtı alındı. 3.929 token, 0 ücretli çağrı, 0 GPU süresi. Cloudflare ücretsiz planı ve OpenRouter'ın sorgu anındaki 50 ücretsiz isteği üstveriyle doğrulandı. Sesler hash ile tekrar kullanıldı. CPU renderı ve teknik tarama anahtarsız ağ sınırında çalıştı. 40 uzman ve 175 Registry kaydı korundu.

Son Actions koşusu 46226264557'de her değiştirilen kare kendi aralığıyla eşleşti. Kapsam dışındaki kareler ve AAC sesi birebir korundu. Her iki videonun 9/9 kesmesi doğrulandı. Altyazılar tarih 33/33, güzellik 32/32 ölçüldü ve en büyük sapma iki videoda 80 ms. Tarihte görsel benzerlik, güzellikte görsel benzerlik ve iki donma adayı nedeniyle iki MP4 teknik kalite kapısını geçemedi. İnceleme kopyaları estetik onay bekliyor. Main dalına birleştirme, üretim takvimi ve otomatik paylaşım yapılmadı.

**15N son kontrolü.** Tarihte bir, güzellikte dört sahnenin görüntü alanı düzeltildi. Kayıpsız ana dosyalar ve telefon inceleme kopyaları teknik denetimden geçti. İki anlatım kaydı ve 20 hikâye korundu. Kullanıcı onayı bekleniyor ve 16A beklemede. [Son ölçümler](DAILY_MEDIA_15N.md#son-kontrol--sınırlı-görsel-onarım) · [Dosya kanıtı](DAILY_MEDIA_15N_EVIDENCE.json)


## 15N.1 · Sinematik önizlemeler

29 Kasım 2026. `c4620fb` tabanından Reşit Taşı ve Güneş Koruyucu Etiketi için ayrı 20 saniyelik inceleme kopyaları üretildi. İkisi de 1080×1920, 30 FPS ve 600 kare. Mevcut Charon ve Sulafat ses paketleri, ilk 20 saniyedeki altyazılar ve seçilen önceki çekimler doğrulandı. 15N tam Reels ve hikâye dosyaları korundu. 15N.1 dosyaları görsel ve ses onayı bekliyor. 16A beklemede. [Önizleme raporu](CINEMATIC_15N1.md) · [Makine okunur kanıt](CINEMATIC_15N1_EVIDENCE.json)


## 15N.2 · Tam sinematik inceleme kopyaları

29 Kasım 2026. İki tam Reels 64,63 ve 69,53 saniye olarak ayrı incelemeye sunuldu. Charon ve Sulafat AAC zaman damgaları ile önceki başarılı sahneler doğrulandı. 20 hikâye, 40 uzman ve 175 Registry kaydı korundu. Genel Yayın Yönetmeni üçer açılış arasından seçim yaptı. Markaya bağlı öğrenme kayıtları, Scene Director, Skill Router ve Video Kalite Laboratuvarı gelecek üretimlerde aynı değerlendirmeyi alır. Merak hedefi kullanıcı onayı için ayrıca açık. 16A beklemede. [Kalite ve karşılaştırma](CINEMATIC_15N2.md) · [Kanıt](CINEMATIC_15N2_EVIDENCE.json)



## 16A · Instagram marka kimlikleri

29 Kasım 2026. 15N.2 iki Reels teknik olarak kullanıcı tarafından kabul edildi. Görsel kalite, merak ve tutma hipotezleri ileride gerçek yayın gözlemleriyle değerlendirilecek. [15N.2 medya ve kalite](CINEMATIC_15N2.md)

- Tarihin Bilinmeyen Gerçekleri adı ve Charon korundu. Güzellik için 10 ad ve 30 kullanıcı adı adayı hazırlandı, aday seçilmedi. Sulafat korundu. Kapak ve hikâye görselleri kullanıcı onayına kadar geçici Bakım Rehberi etiketini kullanır. [Adaylar](data/instagram_16a/profil_adaylari.json)
- İki marka için ayrı profil, tipografi, renk, iki logo, iki profil fotoğrafı, iki Reels kapağı, iki hikâye örneği ve dört öne çıkan kapağı hazır. Kaynak ve hak bilgileri görsel paketle birlikte sunuldu. [Kimlik ve strateji](INSTAGRAM_16A.md)
- İlk 30 gün her marka için 30 Reels konusu, 300 sessiz hikâye brifi ve başlangıç ölçüm planı içeriyor. Belgeler konu önerisidir, otomatik üretim kataloğundan ayrıdır. [Takvim kaynakları](data/instagram_16a/)
- Genel Yayın Yönetmeni ve 18 uzman görevi marka kurallarına bağlandı. Tarih ve güzellik normal taslak girişlerinde kapak ve hikâye kimliği yerel olarak uygulanır. 40 ana uzman ve 175 Registry kaydı korundu. Marka ve dil katmanları ayrı, yalnız Türkçe Instagram taslak adaptörü açık. [Marka sözleşmesi](config/instagram_brands.json) · [Testler](tests/test_instagram_brand.py)
- Tam yerel koşuda 279 Python testi geçti. Ayrı medyasız paket 262 test çalıştırır ve 17 medya testini tam pakete bırakır. Gerçek tasarım JPG ve PNG dosyaları üretildi. Ücretli API, GPU, Piper veya yeni model çağrısı yok. Onaylı videolar ve mevcut 20 hikâye yeniden üretilmedi. Instagram hesabı ve otomatik yayın kapalı. Sıradaki karar iki görsel yön ve güzellik adı için insan onayıdır. 16B beklemede.


## 16B · Instagram hesap bağlantısı ve yayın altyapısı

30 Kasım 2026. Tarih için Arşiv Kapısı, güzellik için Bakım Akışı ve Bir Damla Merak adı onaylandı. Tarih için **Tarihin Bilinmeyen Gerçekleri** Facebook Sayfası oluşturuldu ve kullanıcının açtığı yeni Instagram hesabıyla bağlantı, Facebook'un Bağlı Hesaplar ekranında görüldü. Kullanıcı, tarih profilini tamamladığını ve kullanıcı adını `@tarihinbilinmeyen_gercekleri` yaptığını bildirdi. [Kurulum ve yayın adımları](INSTAGRAM_16B.md)

- `instagram-tarih` ortamı `stage-15i-cinematic` dalına sınırlı. Facebook Sayfası üzerinden `@tarihinbilinmeyen_gercekleri` için `verify` geçti. Hesap ve kullanıcı adı eşleşti, 100 API yayın hakkı bulundu. [GitHub Actions doğrulaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46353331315)
- Reels ve JPEG/MP4 hikâyeler için marka bazlı hesap kontrolü ve insan onaylı paket işleme eklendi. Salt okunur verify, yayınlanmamış prepare ve ayrıca izin verilen publish aşamaları ayrıdır. Yeniden denemede aynı Meta kapsayıcısı ve yayın durumu kullanılır.
- Meta, tarih Sayfa anahtarı için bitiş tarihi göstermiyor. Veri erişim bitişi ayrı olarak 28 Şubat 2027, 07.24 (Türkiye) görünüyor. Hikâyeler için işletme türü ve medya sunucusu ayrıca doğrulanacak. Otomatik takvim ve gerçek yayın kapalı. [İş akışı](.github/workflows/instagram_publish_manual.yml)

- Bir Damla Merak Facebook Sayfası ve `@birdamlamerak.tr` eşleşmesi Graph API Explorer ve GitHub Actions `verify` ile doğrulandı. Ayrı Meta uygulamasında yalnız seçili Bir Damla Merak varlıkları için `pages_show_list`, `pages_read_engagement` ve `instagram_basic` yetkileri kullanıldı. Anahtar ve hesap kimlikleri GitHub'ın `instagram-bakim` ortamında saklanıyor. Meta, kota okuması için `instagram_content_publish` istiyor. Doğrulama raporunda kota `null`, durum `permission_required`. [GitHub Actions doğrulaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46461006258)

- 30 Kasım 2026 tarihli ilk Meta testinde `instagram_content_publish` ve `ads_read` izinleri `granted` görünürken kullanıcı anahtarıyla kota sorgusu `OAuthException` kod 10 döndürdü. 1 Aralık 2026’da Sayfa sahibi oturumu doğrulandı ve yalnız Bir Damla Merak Facebook Sayfasının **İçerik** görevi mevcut İstatistikler erişimine eklendi. Meta, bağlı Instagram varlığında İçerik erişimini otomatik olarak gösterdi.

- 1 Aralık 2026 tarihli canlı Graph API Explorer v27.0 `GET` sorgusu, `@birdamlamerak.tr` için 24 saatte 0 kullanım ve 100 kullanılabilir API yayın hakkı döndürdü. `GET /me/accounts?fields=id,tasks` boş kaldığı için görev kodu bu uç noktadan doğrulanamadı. Mevcut korumalı anahtarla GitHub `verify` koşusu `RuntimeError` ile sonuçlandı ve günlüğe Meta hata kodu yazılmadı. Canlı kota sonucu Explorer’da doğrulandı. [16B uygulama kaydı](INSTAGRAM_16B.md#bir-damla-merak--canlı-yayın-kotası) · [GitHub Actions doğrulaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46515282122)

### 16B · Facebook Sayfası gerektirmeyen yol

Unified Login, profesyonel hesapları Meta işletme portföyü üzerinden bağlayan diğer seçenektir. Salt okunur doğrulama doğru portföyü, atanmış hesap kimliğini, kullanıcı adını ve yayın kotasını kontrol eder. Tarih için eldeki Facebook Sayfası bağlantısı varsayılan doğrulama yoludur. Gerçek yayın kapalı. [Kurulum](INSTAGRAM_16B.md#facebook-sayfası-olmadan-bağlantı)

## 16B.1 · İlk yayın incelemesi ve canlı doğrulama

1 Aralık 2026. Tarih için GitHub Actions `verify`, mevcut korumalı bağlantıyla hedef kullanıcı adını ve Instagram hesap kimliğinin yapılandırmadaki değerle eşleştiğini doğruladı. Kota 24 saatte 0/100 kullanımdır. [Tarih doğrulaması](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46520765841)

Bir Damla Merak'ta ilk Sayfa bağlantısı GET isteği HTTP 401, Meta kodu 190 ve alt kodu 467 döndürdü. Mevcut Sayfa anahtarı artık geçersiz. Önceki Graph API Explorer kullanıcı anahtarıyla canlı kota 0/100 dönmüştü. Kullanıcı anahtarını ayrı korumalı ortam sırrından kullanma yolu eklendi. Yeni anahtarın eklenmesi, kesin bitiş süresi ve GitHub üzerinden başarılı güzellik kotası doğrulaması bekliyor. [Bakım teşhisi](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46520741209) · [Meta hata kodları](https://developers.facebook.com/docs/graph-api/guides/error-handling)

2 onaylı 15N.2 Reels baytları ve 20 özgün hikâye PNG'si kendi SHA-256 kayıtlarıyla eşleşti. JPEG hikâye kopyaları, kapak kareleri, açıklamalar, atıflar ve ilk uygun günün önerilen saatleri kullanıcı incelemesi için hazırlandı. Yerel TLS testinde 22 yayın dosyasının MIME türü ve SHA-256'sı doğrulandı. GitHub ortamlarında `IG_MEDIA_HOST` ve `IG_ACCOUNT_TYPE` eksik olduğundan gerçek aktarım sunucusu ve Stories için İşletme türü henüz doğrulanmadı. Gerçek yayın ve otomatik yayın kapalı. [16B.1 iş akışı ve medya](INSTAGRAM_16B.md#16b1--ilk-yayın-paketinin-incelemesi)

## 16B Final · Ortak Instagram ve Facebook yayın kuyruğu

1 Aralık 2026. Günlük hedef 4 özgün Reels ve 20 özgün hikâye. Aynı 24 medya iki platforma bağlanır. İstanbul saatleriyle günlük 48 yayın konumu tanımlandı. Dört hedef için ayrı hesap ve medya makbuzu, SHA-256 eşlemesi ve kapalı başlayan pilot/otomatik kontroller hazır. Mevcut manuel Instagram akışı korundu. [Takvim ve çalışma durumu](MEDIA_STUDIO_16B_FINAL.md)

Başlangıç `2bc2916` üzerinde Graphify 0.9.121 code-only 159 dosya, 1.775 düğüm ve 5.727 bağ doğruladı. Beş soruda `tiktoken 0.14.0 / o200k_base` ile tam dosyalar 25.691 token, Graphify 2.754 token ve hedefli Git Grep 414 token döndürdü. Graphify tam okumaya göre %89,3 daha az çıktı ile 8 kaynağın 7'sini buldu. Kalan konum Git Grep ile doğrulandı. Çıkarım 5,04 saniye, model/API çağrısı 0.

Bir Damla Merak için Meta Graph Explorer kotası ve GitHub 190/467 teşhisi önceki canlı kanıttan devralındı. Yeni Meta anahtarı, Facebook Sayfa izinleri, gerçek medya adresi, platform pilotları ve kalıcı zamanlayıcı bekliyor. 15N.2 paketinin 22 medya dosyası ile iki kapağı yeniden render edilmeden SHA-256 adlarıyla hazırlandı. Gerçek yayın ve yeni üretim koşusu yok.

### 16B Final · Güncel bağlantı ve medya işletimi

Bir Damla Merak Instagram bağlantısı [GitHub Actions ikinci denemesinde](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46586634448/attempts/2) 0/100 kota ile doğrulandı. Son token ve veri erişimi tarihleri için 30/15/7/1 gün uyarısı, iki marka için ayrı takip ve onaylı 15N.2 dosyalarını doğrulayan GitHub Pages ön kontrolü eklendi. Facebook yayın kimlik bilgileri, Instagram Business alt türü, gerçek Meta pilotları ve günlük kapasite koşuları ayrıdır. [Güncel 16B kaydı](MEDIA_STUDIO_16B_FINAL.md#token-takibi-ve-https-pilotu)

### 16B Final · İlk canlı pilot

1 Aralık 2026. 15N.2 medya kimlikleri dört hedefte hazırlanmış canlı kanıt ile devralındı. Facebook Reels ilk yayın yolu ve Instagram Stories ilk yayın yolu farklı dosyalarla tek seferlik çalıştırıldı. [Güncel yayın makbuzları ve bekleyen hedefler](MEDIA_STUDIO_16B_FINAL.md#16b-final--1-aralık-canlı-pilotu). Her iki Instagram İşletme hesabı ve her iki bağlı Facebook Sayfa kimliği doğrulanmış durumda. Günlük 4+20 kapasitesi ve otomatik günlük yayın henüz doğrulanmadı.

`edcffbd` kaynak sürümü için code-only bilgi grafiği Graphify 0.9.121 ile doğrulandı. 170 dosya, 1.895 düğüm, 6.172 bağ ve 0 model/API çağrısı. Beş gezinme sorusunda tam dosya okuması 25.691 token, grafik çıktısı 2.754 token ve hedefli Git Grep 366 token. Grafik tam okumadan %89,3 daha az çıktı ile sekiz kaynak konumunun yedisini verdi. Git Grep sekizini de buldu. Yerel kalite testleri 289/289 geçti.

### 16B Final · Otonom devreye alma kontrolü

1 Aralık 2026. İki markada Meta API erişim kesintisi gözlendi. Tarih Instagram hikâyesi Facebook Sayfa bağlantısı GET sorgusunda durdu. Facebook hikâyesi önceki aşamanın yayın makbuzu olmadığı için gönderilmedi. 20 hikâye dosyası ve 48 slotlu kalıcı SQLite kuyruk testi yerelde doğrulandı. Tam 4+20 günlük kalite ve üretim kapasitesi, ilk otonom üretim ve canlı yayın henüz doğrulanmadı. [Kalan kapılar ve canlı kanıtlar](MEDIA_STUDIO_16B_FINAL.md#16b-final--1-aralık-otonom-devreye-alma)
