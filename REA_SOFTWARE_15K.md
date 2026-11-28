# 15K · REA yazılım analiz laboratuvarı

MIT lisanslı REA upstream `295bdfaf73d4102928bd9043dc5f44d03fda9a86` ve yayımlanan `rea-agents@6.10.1` incelendi. Paket, sabit sürüm ve npm bütünlük kaydıyla ayrı dizine, kurulum betikleri ve isteğe bağlı paketler kapalı olarak alındı. Node 24.22.3 kullanıldı. Paket; AST için Babel, veri doğrulama için Zod/AJV ve farklı CLI/MCP yolları için ayrı bağımlılıklar bildirir. Frida isteğe bağlıdır. REA MIT lisansı üçüncü taraf ticari hata ayıklama araçlarına hak sağlamaz. [REA kaynakları](https://github.com/morluto/rea/tree/295bdfaf73d4102928bd9043dc5f44d03fda9a86) · [CLI](https://github.com/morluto/rea/blob/295bdfaf73d4102928bd9043dc5f44d03fda9a86/docs/getting-started/cli.md)

Codex bildirimi ve MCP başlatıcı tanımı kaynakta var. MCP kurulumu, çalışma zamanı sağlayıcıları, uygulamaya bağlanma ve ticari araçlar kapsam dışı. Geliştirme aracı yalnız statik JavaScript analiz komutunu, anahtarsız geçici HOME ve ağ soketleri engelli olarak çağırır. Yardımcı PATH yalnız `ps` içerir. Aracın ilk denemesi Node izin kipinde işçi başlatma hatası verdi. Başarılı koşu Linux ağ filtresini kullandı. Dosya sistemi için işletim sistemi düzeyinde yalıtım uygulanmadığından güvenli kullanım sınırı incelenmiş REA paketi ve yetkili kaynak çıktısıdır. [Codex bildirimi](https://github.com/morluto/rea/blob/295bdfaf73d4102928bd9043dc5f44d03fda9a86/.codex-plugin/plugin.json) · [Güvenlik esasları](https://github.com/morluto/rea/blob/295bdfaf73d4102928bd9043dc5f44d03fda9a86/SECURITY.md)

## Gerçek test

MIT lisanslı FFmpeg Concat'in `e52fd02f9faae86da0ef638319460692b720e0ec` kaynak sürümünden yalnız `package.json`, `index.js` ve `lib/` dışa aktarıldı. Analiz girdisinin REA özet değeri `6e699c6b1c677aa4a3c6ed515f0ac8e649143ecf6d89543b4807f070de516d02`. Depo veya medya uygulaması çalıştırılmadı. [Test edilen açık kaynak](https://github.com/transitive-bullshit/ffmpeg-concat/tree/e52fd02f9faae86da0ef638319460692b720e0ec)

| Yerel analiz ölçümü | Sonuç |
| --- | ---: |
| Başarılı ilk koşu / proje komutu | 3,482 sn / 3,942 sn |
| İlk koşuda tepe alt süreç RAM'i | 280,96 MiB |
| İncelenen dosya / ayrıştırılan JS | 16 / 15 |
| AST bulgusu / ayrıştırma hatası | 121 / 0 |
| Uygulama grafiği düğüm / kenar | 126 / 156 |
| İçe aktarma ilişkisi | 106 |

Yazılımın görüntü geçişi ile ses montajını ayrı modüllerde tutması kaynakla doğrulandı. Taşınabilir tasarım kararları arasında geçiş örtüşmesini kare bütçesinden düşmek, animasyon giriş medyasının FPS ve boyutunu doğrulamak ve ses değişimlerini görüntü kurgusundan ayrı ölçmek var. TTS geliştirmesi için aynı ayrım sentez, hizalama, miks ve yeniden deneme makbuzlarında uygulanabilir. Bu öneri, hedef yazılımın bir TTS özelliği olduğu veya üretim kalitesinin test edildiği anlamına gelmez. Statik analiz çalışma zamanı, performans ve telif sonucu üretmez. [Kurgu kaynakları](https://github.com/transitive-bullshit/ffmpeg-concat/tree/e52fd02f9faae86da0ef638319460692b720e0ec/lib)

Geliştirme komutu `python -m tools.rea_software_probe --target KAYNAK_DIZINI --rea-package ONAYLI_PAKET_DIZINI --out YENI_ANALIZ.json`. Dizin/simge bağlantısı kapısı ve gerçek CLI çıkışı doğrulandı. Ham raporu çalışma alanında tut. Günlük üretime bağımlılık veya çalıştırılabilir REA adaptörü eklenmedi. 40 uzman, 175 Registry kaydı ve kapalı Instagram ayarı korundu.
