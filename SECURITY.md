# Güvenlik Politikası

`tubitak-2209a-kit`, yerel makinenizde çalışan açık kaynaklı bir akademik çalışma kitidir. Başvuru metinleriniz, proje verileriniz ve kişisel bilgileriniz yalnızca yerel çalışma klasörünüzde tutulur.

## Desteklenen Sürümler

| Sürüm | Destek | Notlar |
|---|---|---|
| `0.1.x` (`main`, `v0.1-tubitak-2026`) | Evet | Güncel 2026 LTS sürümü |

## Güvenlik Açığı Bildirimi

Bir güvenlik açığı (ör. dosya yolu kaçışı, XML/DOCX/XLSX ayrıştırma zafiyeti, PowerShell/Word COM enjeksiyonu veya istem dışı veri sızıntısı) fark ederseniz **herkese açık issue açmayın**; lütfen GitHub üzerinden özel bildirim gönderin:

- **Özel Güvenlik Bildirimi:** <https://github.com/UzimeStudio/tubitak-2209a-kit/security/advisories/new>

Bildiriminizde etkilenen aracı/dosyayı, yeniden üretim adımlarını ve işletim sisteminizi paylaşın; **kişisel başvuru dosyalarınızı veya hassas verilerinizi eklemeyin.**

## Kullanıcı Veri ve Gizlilik Sınırları

- `project.json`, gerçek başvuru metinleri ve kişisel bilgiler `.gitignore` kapsamında tutulmalıdır; herkese açık depolara gönderilmemelidir.
- Araçlar yalnızca kullanıcı açıkça çağırdığında halka açık akademik API'lere (Crossref, OpenAlex, Semantic Scholar, doi.org) veya resmî `tubitak.gov.tr` sayfalarına salt-okunur istek yapar; arka planda telemetri veya veri toplama yoktur.
