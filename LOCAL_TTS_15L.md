# 15L · Ücretsiz yerel Türkçe seslendirme

Üç aday, hazır ve izin bilgisi yayımlanmış sesleriyle CPU'da denendi. Tarih metni Kültepe kil yazıtındaki borç kaydını, güzellik metni mevcut aplikatör içeriğini kapsar. Referanslar [15G'nin onaylı kuru Charon/Sulafat kayıtlarından](https://github.com/blgnmstf32-ship-it/turk-tarihi-icerik/actions/runs/46111381101) hash eşleşmesiyle kesildi. Bu kayıtlar yalnız karşılaştırmada kullanıldı. [Ölçüm, ağırlık ve karşılaştırma dosyası özetleri](LOCAL_TTS_15L_EVIDENCE.json)

| Aday | Kod / ağırlık | Türkçe ve bu testteki karar |
| --- | --- | --- |
| [Pocket TTS Turkish](https://github.com/witetech/pocket-tts-turkish) · [ağırlıklar](https://huggingface.co/wite-tech/pocket-tts-turkish) | Apache-2.0 / CC BY 4.0 | 438,0 MB. Altı tasarlanmış sesten hazır `male_1` ve `female_2` kullanıldı. Tarih özel adı ve güzellik açılış sorusu güvenilir çıkmadı. |
| [Ahenk Cep](https://github.com/ozguradmin/ahenk-turkish-tts) · [ağırlıklar](https://huggingface.co/ozgurguler/ahenk-cep-tr) | Apache-2.0 / CC BY 4.0 | 34,5 MB FP32 ONNX. Tasarlanmış kadın sesi f022 ile güzellik metni denendi. Ağır 2B VoxCPM2 sürümü CPU deneyine alınmadı. |
| [Okur](https://github.com/ahmethakanbesel/okur-tts) · [ağırlıklar](https://huggingface.co/ahakan/okur-tts) | Apache-2.0 / CC BY 4.0 | 23,2 MB ONNX. Anonim, CC0 kayıt sunan tek bir katılımcının sesi. Her iki metinde denendi. Tarih özel adı ve durakları inceleme gerektiriyor. |
| [Chatterbox Multilingual](https://github.com/resemble-ai/chatterbox) · [ağırlıklar](https://huggingface.co/ResembleAI/chatterbox) | MIT / MIT | Türkçe destekli. Çok dilli T3 ve ses üretim ağırlıkları toplamda yaklaşık 3,2 GB. PerTh filigranı korunur. Bu kısa CPU deneyinde kurulmadı. |
| [FreyaTTS-small](https://huggingface.co/freyavoice/Freya-TTS) | Apache-2.0 / Apache-2.0 | Türkçe, tek ses ve yaklaşık 733 MB ana dosya. Yayımcı CPU süresini Apple M3'te bildiriyor. Linux CPU ve telaffuz yerelde ölçülmedi. |
| [Zerre](https://github.com/erkinemreta1/zerre-tts) · [ağırlıklar](https://huggingface.co/erkint/zerre-tts) | Apache-2.0 / Apache-2.0 | Türkçe, 8,5 MB int8 ONNX. Eğitimdeki sesli kitap kayıtlarının telif ve kişilik hakları bağımsız doğrulanmamış. Ticari aday olarak ses üretimine alınmadı. |

Apache-2.0 ve MIT şartları korunur. CC BY 4.0 için atıf kaydı tutuldu. Örnekler sentetik ses olarak etiketlenir. Piper, ses klonlama, ücretli GPU ve model API çağrısı kullanılmadı.

## Gerçek CPU ve kısa okuma deneyi

| Metin · Ses | Ses | Sentez | İlk yükleme | Tepe RAM | Whisper kelime farkı |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tarih · Charon | 6,41 sn | Arşiv | — | — | 2/14 |
| Tarih · Pocket erkek | 6,08 sn | 3,236 sn | 2,984 sn | 1.195 MiB | 6/14 |
| Tarih · Okur | 7,56 sn | 0,497 sn | 1,631 sn | 395 MiB | 3/14 |
| Güzellik · Sulafat | 7,53 sn | Arşiv | — | — | 0/16 |
| Güzellik · Ahenk Cep | 7,16 sn | 0,927 sn | 0,327 sn | 163 MiB | 0/16 |
| Güzellik · Pocket kadın | 7,11 sn | 3,025 sn | 2,984 sn | 1.195 MiB | 3/16 |
| Güzellik · Okur | 8,40 sn | 0,483 sn | 1,631 sn | 402 MiB | 0/16 |

Süreler iki CPU iş parçacığı içindir. Aynı motorun ikinci örneği yüklenen modeli yeniden kullandı. Çevrimdışı Whisper Small, Türkçe kelime eşleşmesi için kısa bir gösterge sağlar. Arşiv Charon'da da Aşur-taklaku adını iki parçaya ayırdı. Pocket'ın tarih okumasında özel ada ek olarak sıradan kelimeler, güzellik okumasında soru ifadesi karıştı.

Akıcılık ve vurgu incelemesinde süre, sessiz aralıklar, temel frekans ve kelime eşleşmesi ölçüldü. Ahenk Cep'in güzellik okuması Sulafat'a yakın süre ve temel frekans aralığı verdi. Okur güzellik metninde kelimeleri korudu, ancak örnek ciddi biçimde daha uzun ve tonal aralığı daha dar. Tarihte her iki yerel adayın temel frekans aralığı Charon'dan dar. Duygu, vurgu ve doğallık için dinleyici onayı alınmadı. Güzellikte Ahenk Cep ilk dinleme adayı. Tarihte Charon korunur.

## Dinleme sırası ve yönlendirme

- `15L_Tarih_Ses_Karsilastirmasi.wav` sırası Charon (0,00), Pocket erkek (7,11), Okur (13,89).
- `15L_Guzellik_Ses_Karsilastirmasi.wav` sırası Sulafat (0,00), Ahenk Cep (8,23), Pocket kadın (16,09), Okur (23,90).
- Karşılaştırma dosyaları yaklaşık −22,6 LUFS. Yalnız sabit kazanç ve ortak örnekleme hızı kullanıldı. Sesler arasında 0,7 sn boşluk var.

`scripts.tts_router` yalnız incelenmiş yerel adaylara izin verir. Karşılaştırma komutunda Pocket kurulu olmadığında, açıkça belirtilen Ahenk yedeği 2,48 sn gerçek WAV üretti. Tanımsız, yetkisiz veya bozuk rota üretime geçmez. `python -m tools.local_tts_audition` yalnız yerel deneme içindir. Mevcut Gemini Charon/Sulafat seçimi ve Free Tier doğrulama yolu korunur. 21 hedefli Python testi geçti. Instagram otomatik paylaşımı kapalı.
