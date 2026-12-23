<p align="center">
  <img src="assets/banner.svg" alt="TÜBİTAK 2209-A Kit (Uzime Studio): Claude Code ve Codex için yapılandırılmış Türkçe 2209-A başvuru ve sonuç raporu çalışma kiti" width="100%">
</p>

<p align="center">
  <a href="https://github.com/UzimeStudio/tubitak-2209a-kit/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/UzimeStudio/tubitak-2209a-kit/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="Lisans: MIT" src="https://img.shields.io/badge/license-MIT-2f6bff">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776ab">
  <img alt="Claude Code ve Codex" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex-ff5a36">
  <img alt="Windows, macOS ve Linux" src="https://img.shields.io/badge/platforms-Windows%20%C2%B7%20macOS%20%C2%B7%20Linux-555">
  <img alt="Sürüm: v0.1.1" src="https://img.shields.io/badge/release-v0.1.1-f6c448">
</p>

<p align="center">
  <a href="#neden-bu-kit"><b>Neden bu kit</b></a> ·
  <a href="#nas%C4%B1l-%C3%A7al%C4%B1%C5%9F%C4%B1r"><b>Nasıl çalışır</b></a> ·
  <a href="#%C3%BC%C3%A7-ad%C4%B1mda-ba%C5%9Fla"><b>Üç adımda başla</b></a> ·
  <a href="#%C3%A7al%C4%B1%C5%9Fma-ak%C4%B1%C5%9F%C4%B1"><b>Çalışma akışı</b></a> ·
  <a href="#klas%C3%B6rler"><b>Klasörler</b></a> ·
  <a href="#katk%C4%B1-ve-do%C4%9Frulama"><b>Katkı</b></a>
</p>

**TÜBİTAK 2209-A Kit**, Üniversite Öğrencileri Araştırma Projeleri Destekleme Programı başvuruları için **Claude Code** ve **Codex** üzerinde çalışan yerel, denetlenebilir Türkçe çalışma kitidir. Fikri netleştirmekten kaynak doğrulamaya, öneri metninden TYBS biçim denetimine ve (proje desteklenirse) resmî T07 sonuç raporuna kadar adım adım ilerler.

> **Önce bunu okuyun.** Bu kiti kendi başvurum için hazırladım; işe yaradığı için olduğu gibi paylaşıyorum. TÜBİTAK ile bir bağı yoktur. Kurallar her yıl değişebilir: çağrı belgelerini kendiniz okuyun, başvurunun son hâlini kendiniz kontrol edin. Kitin çıktılarından doğacak sonuçlar için sorumluluk kabul etmiyorum. Yapay zekâ taslak üretir; metin, kaynaklar ve kararlar sizindir.

## Neden bu kit

| Kitsiz | TÜBİTAK 2209-A Kit ile |
|---|---|
| Yapay zekâ var olmayan makaleler, yanlış DOI'ler veya kırık künyeler üretebilir | `source-verification` ve doğrulama araçları her kaynağı Crossref, OpenAlex, Semantic Scholar ve `doi.org` üzerinden kontrol edip `sources/references.json`'a işler |
| TYBS kelime/karakter sınırları, iş paketi %100 toplamı ve bütçe tavanı son gün elde kontrol edilir | Çağrı kuralları `rules/2209a-2026.json` dosyasında resmî belgelere bağlı tutulur; biçim, yazım ve tutarlılık denetimleri otomatik çalışır |
| Başvuru metni, tablolar, şekiller ve kaynakça ayrı dosyalarda dağılır, çelişki oluşur | Tek çalışma alanında `proposal.md`, `tybs-application.md`, `literature-matrix.xlsx`, `library.bib` ve denetim günlükleri birbirine bağlı yürür |
| Destek sonrası resmî sonuç raporu T07 şablonuna aktarılırken biçim bozulur | `docx-engineering` ve `tools/docx_to_pdf.ps1` resmî `official-report-template.docx` şablonunu bozmadan doldurur ve PDF üretir |
| Claude Code ve Codex için ayrı ayrı talimat yazmak gerekir | 25 skill `.claude/skills/` ve `.agents/skills/` altında birebir eşitlenir (`tools/sync_skills.py --check`) |

## Nasıl çalışır

<p align="center">
  <img src="assets/workflow.svg" alt="TÜBİTAK 2209-A Kit çalışma akışı: Kurulum ve Fikir, Literatür ve DOI Doğrulama, Yöntem ve Öneri Yazımı, Denetim ve Resmî T07 Raporu" width="100%">
</p>

| Sütun | Garanti |
|---|---|
| **25 uzman skill** | Ajan her aşamada ne yapacağını ve kalite çıtasını buradan okur. Claude Code `.claude/skills/`, Codex `.agents/skills/` klasörünü kendiliğinden bulur (`tools/sync_skills.py`). |
| **21 yerel araç (`tools/`)** | 17 komut satırı aracı, 3 ortak kütüphane (`docxkit`, `stats`, `figstyle`; ek olarak `config`, `bibkit`) ve 1 Windows Word COM yardımcısı (`docx_to_pdf.ps1`) ile kurulum, doğrulama, istatistik, grafik ve DOCX/PDF üretimi. |
| **Ayrılmış çağrı kuralları** | Kelime sınırı, bütçe üst sınırı ve tarihler `rules/2209a-2026.json` içindedir; her değer resmî belgeye bağlıdır. Yeni çağrı yılında yalnız kural dosyası yenilenir (`tools/call_watch.py`). |
| **Yazım & hakem çıtası** | `project/writing-guide.md` bölüm bölüm hakemin aradığı noktaları ve zayıf → güçlü örnekleri sunar; `tools/check_writing.py` abartı ve belirsizlik kalıplarını metinde otomatik yakalar. |

## Üç adımda başla

**Python 3.11+**, **Git** ve [`uv`](https://docs.astral.sh/uv/) gerekir. Kurulum ayrıntıları için [SETUP.md](SETUP.md) dosyasına bakın.

**1. Depoyu klonlayın ve bağımlılıkları kurun:**

```bash
git clone https://github.com/UzimeStudio/tubitak-2209a-kit.git my-2209a && cd my-2209a
uv sync
```

**2. Proje profilini oluşturun ve durumu kontrol edin:**

```bash
uv run python tools/init_project.py     # project.json'u sorularla kurar
uv run python tools/status.py           # durum ve sıradaki adım
```

**3. Klasörü Claude Code veya Codex ile açıp ilk promptu yapıştırın:**

[prompts/01-onboarding.md](prompts/01-onboarding.md) içeriğini yapıştırarak adım adım ilerleyin (elinizde hazır bir taslak varsa 1. adımdan sonra [prompts/09-existing-draft.md](prompts/09-existing-draft.md) ile devam edebilirsiniz).

## Çalışma akışı

| Adım | Prompt | Skill'ler | Çıktı |
| --- | --- | --- | --- |
| 1. Başlangıç | `01-onboarding.md` | `onboarding` | `project.json` |
| Hazır taslak varsa | `09-existing-draft.md` | `draft-revision` | `logs/revision-plan.md` (1. adımdan sonra 2–5 yerine) |
| 2. Fikir | `02-idea-refinement.md` | `idea-refinement` | `project/project-brief.md` |
| 3. Literatür | `03-literature.md` | `academic-research`, `source-verification`, `literature-review`, `literature-synthesis` | `sources/references.json`, matris |
| 4. Yöntem, bütçe, takvim | `04-method-budget-timeline.md` | `methodology-review`, `budget-timeline` | iş paketleri, bütçe gerekçesi |
| 5. Öneri yazımı | `05-proposal-writing.md` | `proposal-writing`, `academic-turkish`, `citation-management` | `report/drafts/proposal.md`, `report/tybs/tybs-application.md` |
| 6. Denetim | `06-review.md` | `consistency-hunt`, `reviewer-simulation` | bulgu tablosu |
| 7. Danışmana teslim | `07-advisor-handoff.md` | `academic-audit`, `tybs-application-check`, `ai-research-compliance` | temiz denetim, ÜYZ beyanı |
| 8. Sonuç raporu | `08-final-report.md` | `final-report`, `docx-engineering`, `report-consistency` | resmî şablonla DOCX/PDF |

## Klasörler

| Klasör | İçerik |
| --- | --- |
| `project/` | Resmî sonuç raporu şablonu, TÜBİTAK kaynak kaydı, gereksinim listesi, TYBS ekran rehberi, yazım rehberi |
| `rules/` | Çağrı yılına göre resmî kural dosyaları (`2209a-2026.json`) |
| `sources/` | `references.json`, `library.bib`, literatür matrisi, doğrulama kayıtları |
| `data/`, `analysis/` | Ham/işlenmiş veri, analiz betikleri ve çıktıları |
| `figures/`, `tables/` | Şekil ve tablolar |
| `report/` | Taslaklar, TYBS metni, son rapor |
| `logs/` | Kararlar, açık sorular, kalite denetimi, ÜYZ kaydı |
| `templates/`, `prompts/` | Şablonlar ve sırayla kullanılan hazır promptlar |
| `tools/`, `tests/` | Komut satırı araçları, kütüphaneler ve çevrimdışı test paketi |

## Yeni çağrı yılı

`call-update` skill'ini çalıştırın. `tools/call_watch.py` resmî TÜBİTAK belgelerini indirip değişeni bulur; değişiklikler yeni bir `rules/2209a-<yıl>.json` dosyasına kaynak kimliğiyle işlenir.

## Katkı ve doğrulama

Hata veya eskimiş kural görürseniz issue açın; kural değişikliği önerirken resmî belgenin bağlantısını ve madde numarasını yazın. Ayrıntılar için [CONTRIBUTING.md](CONTRIBUTING.md), güvenlik bildirimleri için [SECURITY.md](SECURITY.md) ve sürüm notları için [CHANGELOG.md](CHANGELOG.md) dosyalarına bakın.

Değişiklik yaparken:

```bash
uv run --group dev ruff check .
uv run python tools/sync_skills.py --check   # skill değiştiyse önce --check olmadan çalıştırın
uv run --group dev pytest -q
```

GitHub Actions bu üç denetimi Windows, macOS ve Linux üzerinde çalıştırır; Linux'ta LibreOffice ile PDF dönüşümü de sınanır.

---

<p align="center">
  <sub><a href="SETUP.md">Kurulum</a> · <a href="CHANGELOG.md">Değişiklik Günlüğü</a> · <a href="CONTRIBUTING.md">Katkı</a> · <a href="SECURITY.md">Güvenlik</a> · <a href="LICENSE">MIT Lisansı</a> · <a href="https://github.com/UzimeStudio">Uzime Studio</a></sub>
</p>
