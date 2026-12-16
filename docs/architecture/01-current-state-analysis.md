# 01 — Mevcut Durum Teknik Analizi (`tubitak-2209a-kit`)

> **Belge Kimliği:** Deliverable 1 · **Mimari Sözleşme:** v2.0 · **İncelenen Depo:** `c:\Users\bilal\projects\tubitak-2209a-kit` · **Dal / Commit:** `main` (`034a7a7`, 150 Git izlenen dosya) · **Denetim Tarihi:** 2026-12-15  
> **Makine-Okunur Eşlenik:** [`json/current-state-audit.json`](json/current-state-audit.json)  
> **Doğrulama Durumu:** Bu belgedeki 15 depo olgusu bağımsız denetçi (`verifier`) tarafından kaynak kod ve komut çalıştırmalarıyla **15/15 `CONFIRMED`** edilmiştir; `BUG-01`, `BUG-02` ve `BUG-07` için tespit edilen 3 ağırlaştırıcı bulgu entegre edilmiştir.  
> **Epistemik Ayrım:** Doğrudan dosya/satır okuması ve salt-okunur araç çalıştırmalarıyla kanıtlanan gerçekler **`[DOĞRULANMIŞ BULGU]`**, teknik yorum ve mimari yargılar **`[DEĞERLENDİRME]`** etiketiyle ayrılmıştır.

---

## 1. Yönetici Özeti ve Doğrulanmış Temel Metrikler

### `[DOĞRULANMIŞ BULGU]` Sayısal Durum Tablosu

| Ölçüt | Doğrulanmış Değer | Birincil Kanıt |
| :--- | :--- | :--- |
| Git izlenen dosya / geçmiş | **150 dosya**, **4 commit** (2026-11-03 → 2026-11-04), dallar: `main`, `initial-release` | `git ls-files`, `git log --oneline` |
| `tools/` envanteri | **21 dosya** (**20 `.py` + 1 `.ps1`**), **4.904 satır** (17 CLI `.py` + 3 saf kütüphane + 1 `.ps1`) | `tools/*`, `tests/test_cli_help.py:12-30` |
| Skill envanteri | **25 skill** (`.claude/skills/` = **1.668 satır**, 0 yardımcı dosya; `.agents/skills/` ile **%100 bayt özdeş**) | `tools/sync_skills.py --check` (çıkış 0) |
| Test paketi | **21 dosya** (`conftest.py` + 20 `test_*.py`), **2.968 satır**, 175 `def test_*`, **194 pytest öğesi** | `tests/*` |
| Pytest çalıştırma sonucu | **193 passed, 1 skipped, 0 failed** (30,65 sn; Python 3.14.7, pytest 9.2.0) | `.venv\Scripts\python.exe -B -m pytest -p no:cacheprovider -v` |
| Lint (`ruff`) sonucu | **0 hata** (`All checks passed!`, ruff 0.17.3) | `.venv\Scripts\ruff.exe check --no-cache .` |
| Doğrulanmış kod/tasarım kusurları | **12 bug** (**3 yüksek**, **4 orta**, **5 düşük**) + 5 kod tekrarı kümesi + 3 yönlü bölüm kayması | Bölüm 4.2, 4.3, 3.2 |
| Varlık sınıflandırması (66 birim) | `KEEP_AS_IS`: **5** · `REFACTOR_TO_CORE`: **37** · `MOVE_TO_TUBITAK_PACK`: **18** · `REPLACE`: **4** · `RETIRE`: **2** | Bölüm 7 |

### `[DEĞERLENDİRME]` Güçlü Temeller vs. Yapısal Sınırlar

`tubitak-2209a-kit`, tek bir TÜBİTAK 2209-A lisans araştırma başvurusu için güçlü bir epistemik disiplin üzerine kurulmuştur: kural-veri ayrımı (`rules/2209a-2026.json`), iki bağımsız bibliyografik kaynak + `doi.org` doğrulaması, sentetik verinin `mock-data.json` ve `synthetic=True` ile izole edilmesi, `figstyle.py`'nin 4'lü (PNG+SVG+CSV+JSON) üretim standardı ve 194 testlik ağsız regresyon ağı dikkat çekici olgunluktadır.

Buna karşın mevcut sistemin çok-alanlı, üç platformda (**Claude Code**, **OpenAI Codex**, **Google Antigravity**) taşınabilir bir **Research Intelligence İşletim Sistemi**ne (yeni bağımsız `research-intel` deposu, `src/research_intel/`, CLI `ri`) dönüşmesinin önünde altı somut yapısal engel bulunmaktadır:
1. **Repo = Tek Çalışma Alanı ve `package = false` Kilidi (`pyproject.toml:23`, `tools/config.py:22`):** Kit kaynak kodu, skill kopyaları ve tek bir öğrencinin proje verisi aynı Git deposunda iç içedir (`ADR-002`).
2. **Üç Yüksek Öncelikli Doğrulanmış Bug (`BUG-01`, `BUG-02`, `BUG-07`):** Eksik DOI kontrolü hem TÜBİTAK hem APA biçiminde %100 ölü koddur; `OPENALEX_API_KEY` hem disk önbelleğine hem `stderr`'e düz metin sızar ve anahtar rotasyonu önbelleği kırar; `check_consistency.py` sondaki nokta farkı yüzünden `1.1`/`1.2`'yi atlar ve 4 çift alakasız bölümü çapraz karşılaştırarak yanlış-pozitif üretir (`ADR-014`).
3. **Çekirdek Araştırma Altyapısı Eksiklikleri:** Literatür keşif/snowballing CLI'si yok (`academic-research/SKILL.md:32` Windows PowerShell 5.1'de kırılan ve Şubat 2026 OpenAlex anahtar politikasıyla çakışan ham `curl` öneriyor), yapılandırılmış PDF çıkarıcı yok (`pypdf` one-liner), Retraction Watch / preprint→VoR denetimi, katmanlı kanıt modeli (`L1`/`L2`/`L3`) ve Claim → Evidence Span → Source provenance defteri yok (`ADR-008`, `ADR-009`, `ADR-010`, `ADR-011`).
4. **Kanonik İkili Excel Darboğazı (`tools/matrix.py`):** `sources/literature-matrix.xlsx` dosyasının kanonik depo olarak tutulması Git diff/merge, paralel ajan yazımı ve span düzeyinde kanıt çıpalamasını engeller (`ADR-008`).
5. **Beşli Kod Tekrarı, Dil Kilidi ve Şemasızlık:** Türkçe katlama, Markdown bölümleme, pipe-tablo ayrıştırma ve yazar-yıl atıf çıkarımı 3–4 araçta çatallanmıştır; dil parametrizasyonu (`locale: "tr" | "en"`) ve Pydantic v2 / JSON Schema sözleşmeleri yoktur (`ADR-003`).
6. **Ters Skill Senkronizasyon Yönü ve Çapraz-Host Boşlukları:** Mevcut `tools/sync_skills.py` `.claude/skills/` → `.agents/skills/` yönünde çalışır ve her kullanıcı reposuna 25 skill kopyalar; oysa hedef v2.0 mimarisinde motor reposunda `.agents/skills/` kanonik → `.claude/skills/` fiziksel ayna (`CI-G1`..`CI-G8`), kullanıcı çalışma alanlarında ise varsayılan küresel kurulum (`ri install-skills --global`) benimsenir (`ADR-004`, `ADR-005`). Ayrıca Antigravity'ye dair hiçbir dokümantasyon/taşınabilirlik kapısı/3-host test paritesi yoktur (`ADR-007`, `ADR-013`).

---

## 2. Depo Yapısı, Git Geçmişi, Paketleme ve CI/CD

### `[DOĞRULANMIŞ BULGU]` Git Evrimi (4 Commit)

| Commit | Tarih | Özet ve Değişiklik Hacmi |
| :--- | :---: | :--- |
| `5b46ce0` | 2026-11-03 | İlk sürüm: 146 dosya, +13.206 satır (çekirdek araçlar, 25 skill, 20 test dosyası, T07 şablonu, 2026 kuralları). |
| `d74b595` | 2026-11-04 | Kişisel proje kalıntılarının temizliği + `project/writing-guide.md`, `rules/writing-lint.json`, `tools/check_writing.py` ve `tests/test_check_writing.py` (+1.484/-66 satır, 50 dosya). |
| `d3d4ec2` | 2026-11-04 | `.github/workflows/ci.yml`: tüm dallarda (`push`) ve elle (`workflow_dispatch`) tetikleme. |
| `034a7a7` | 2026-11-04 | Kullanılabilirlik düzeltmeleri: `init_project.py --merge`, `status.py` ilk açılışta çıkış 0, `check_consistency.py` boş şablon koruması, resmî kural güncellemeleri (16 dosya, +174/-33). |

### `[DOĞRULANMIŞ BULGU]` Paketleme (`pyproject.toml:1-31`) ve Çalışma Ortamı

- **Kimlik ve Lisans:** `name = "tubitak-2209a-kit"`, `version = "0.1.0"`, `license = "MIT"`, `requires-python = ">=3.11"`.
- **Paketleme Modu:** `[tool.uv] package = false` (`pyproject.toml:22-23`), **`[project.scripts]` giriş noktası yok**.
- **Bağımlılıklar (9 runtime + 2 dev):** `pandas>=2.2`, `numpy>=1.26`, `scipy>=1.13`, `statsmodels>=0.14`, `matplotlib>=3.9`, `python-docx>=1.1`, `openpyxl>=3.1`, `pypdf>=4.3`, `pypdfium2>=4.30`; `dev = ["pytest>=8.3", "ruff>=0.6"]`. Kilit dosyası: `uv.lock` (368.180 bayt).
- **Eksik Modern Altyapı Bağımlılıkları:** `pydantic`, `httpx`, `respx`/`vcrpy` yok; tüm HTTP istekleri stdlib `urllib.request` ile elle yönetiliyor.
- **Yerel Çalışma Zamanı Gözlemi:** Mevcut `.venv` **Python 3.14.7** ile kurulmuştur. Hedef v2.0 mimarisinde çekirdek paket **`requires-python = ">=3.11"`** olarak **Python 3.14 tam uyumlu** tutulur (Faz 1 ayrıştırma hattı JATS XML + `pypdfium2` + `pdfplumber`); `docling[onnxruntime]` kaynaklı `<3.14` Windows wheel kısıtı yalnızca Faz 2 opsiyonel `--extra parse` eklentisine daraltılır (`ADR-011`). Ayrıca `uv 0.12.16` WinGet paket klasöründe kurulu olmasına rağmen varsayılan PowerShell `PATH`'inde bulunmamıştır; `uv run python tools/...` kalıbına kör bağımlılık araç çalıştırmasını kırabilmektedir.

### `[DOĞRULANMIŞ BULGU]` CI/CD (`.github/workflows/ci.yml:1-40`) ve Satır Sonu (EOL) Uyumsuzluğu

- **CI Matrisi:** `ubuntu-latest`, `macos-latest`, `windows-latest` (`fail-fast: false`), `permissions: { contents: read }`. Linux koşucusunda `libreoffice-writer` kurulur. 3 kapı: `ruff check .`, `tools/sync_skills.py --check`, `pytest -q`.
- **`.gitattributes` vs. Gerçek EOL Sapması:** `.gitattributes:2` `* text=auto eol=lf` ve `.gitattributes:5` `*.ps1 text eol=crlf` derken, çalışma ağacında:
  - `tools/docx_to_pdf.ps1`: **0 CRLF / 52 LF** (kuralın tam tersi).
  - `tools/` altında **12 `.py` dosyası** CRLF veya karışık EOL içerir (`check_application.py`: 445 CRLF + 2 LF; `check_consistency.py`: 217 CRLF + 30 LF; `init_project.py`: 354 CRLF + 12 LF; `status.py`: 155 CRLF + 31 LF).
  - `.claude/skills/` altında **10 skill** CRLF veya karışık EOL içerir (`tybs-application-check/SKILL.md`: 56 CRLF + 2 LF).
- **Resmî Şablon Doğrulaması:** `project/official-report-template.docx` SHA-256 ilk 16 karakteri `8401F2AE6E0E8D08` olup `rules/2209a-2026.json:192` (`T07`) ile birebir eşleşir.

---

## 3. Mimari ve Talimat Dosyaları İncelemesi

### 3.1 `[DOĞRULANMIŞ BULGU]` Kök Dokümanlar ve Tutarsızlıklar

- **`CLAUDE.md` (60 satır):** 11 temel bilimsel doğruluk/şeffaflık ilkesi, doğruluk kaynağı tablosu, CLI komut listesi ve onay gerektiren işlemler. **Eksikler:** `CLAUDE.md:41-56` komut listesinde `check_writing.py`, `import_draft.py`, `sample_report.py`, `config.py` ve `sync_skills.py` yer almaz; yalnızca Claude Code ve Codex anılır (Antigravity yok).
- **`AGENTS.md` (7 satır):** Codex için `CLAUDE.md`'ye göreli bağlantıyla yönlendiren ince köprü. Antigravity de çalışma alanında bu dosyayı otomatik kural olarak yükler; ancak `CLAUDE.md`'yi otomatik içe çekmeyen bir araçta temel ilkeler ek dosya okuması gerektirir (hedef mimaride yön tersine çevrilir: kanonik `AGENTS.md` + ince `@AGENTS.md` içeren `CLAUDE.md`, bkz. `ADR-004`).
- **`README.md` (79 satır):** `README.md:12` *"14 çalıştırılabilir araç + ortak kütüphaneler"* ifadesini kullanır; gerçekte `config.py` ve `bibkit.py` de CLI girişine sahip olduğundan `tools/` altında **17 CLI `.py` + 3 saf kütüphane + 1 `.ps1` = 21 dosya** bulunur.
- **`SETUP.md` (64 satır):** 3 işletim sistemi kurulumu ve Windows `chcp 65001` uyarısı içerir; Antigravity kurulumu eksiktir.

### 3.2 `[DOĞRULANMIŞ BULGU]` Kurallar, Proje Belgeleri, Şablonlar ve Promptlar

- **`rules/2209a-2026.json` (196 satır):** Her blok `source` ile resmî belge/madde numarasına bağlıdır; resmî kural ile TYBS ekran gözlemi açıkça ayrılır (satır 22, 23, 39, 51). *Eksikler:* JSON Schema doğrulaması yok; `T04` kimliği atlanmış.
- **`rules/writing-lint.json` (65 satır):** 4 regex anti-desen + özet kapsam ipuçları + ölçülebilirlik ve uzun cümle (40 kelime) eşikleri. *Sorunlar:* Satır `33`, `47`, `52`'de önceki kişisel projeden kalma `'N≥450'` ve `'site'` birimi yer alır; `62.` satırdaki **40 kelime** uzun cümle eşiği `academic-turkish/SKILL.md:30`'daki **~25 kelime** eşiğiyle çelişir.
- **`project/` (6 dosya):** `official-report-template.docx` (T07), `project-brief.md` (33 satır), `requirements-checklist.md` (A1–A31 / B1–B9, 60 satır), `tubitak-sources.md` (T01–T09, 71 satır), `tybs-screens.md` (41 satır) ve `writing-guide.md` (261 satır — Resmî vs Öneri ayrımıyla yüksek kaliteli içerik).
- **`prompts/` (10 dosya):** `00-README.md` + `01..09`. *Tutarsızlık:* `00-README.md:28`, `04:17`, `05:12`, `07:13` içinde `rules/2209a-2026.json` yılı; `02-idea-refinement.md:13` içinde `12 ay` sabit kodlanmıştır.
- **`templates/` (11 dosya):** `proposal.md` (267 satır), `tybs-application.md` (144 satır), `logs/*` (5 dosya), `permissions/*` (4 dosya, 6698 KVKK).
  - **Üç Yönlü Bölüm Numaralama Sapması:** `templates/proposal.md` (`1.1 Problem`, `1.2 Çerçeve`, `2. Literatür`, `3. Amaç/AS/H`, `4. Yöntem`, `5.1 Takvim`), `templates/tybs-application.md` (`1.1 Önem+Lit+AS+H`, `1.2 Amaç`, `2. Yöntem`, `3.1 Takvim`) ve `proposal-writing/SKILL.md:36-46` (`1.1 Problem`, `1.2 Literatür`, `2. Amaç/AS/H`, numarasız `Yöntem`, `3.1 Takvim`) üç farklı numaralama düzeni kullanır.
  - **Çift Log Kopyaları:** Kök `logs/{decisions,open-questions,quality-audit}.md` dosyaları `templates/logs/` altındakilerle bayt bayt aynıdır; buna karşın `templates/logs/revision-plan.md`, `tools/init_project.py:85-90` içindeki `LOG_FILES` sözlüğünde eksiktir.

---

## 4. `tools/` Derin Kod İncelemesi (21 Dosya)

### 4.1 `[DOĞRULANMIŞ BULGU]` Tam Araç Envanteri

| Dosya | Satır | EOL | Tür / Arg Parser | Temel Sorumluluk ve Girdi → Çıktı | Dış API / Ağ | TÜBİTAK Bağımlılığı | Hedef Sınıf |
| :--- | ---: | :--- | :--- | :--- | :--- | :--- | :--- |
| `tools/config.py` | 234 | CRLF | lib+CLI / manuel | `PATHS`, `project.json` + `rules/*.json` (`@cache`), eksik alan & tip denetimi | Yok | Yüksek (`2209a-*.json`, tek repo kökü) | `REFACTOR_TO_CORE` |
| `tools/init_project.py` | 366 | Karışık | CLI / manuel | `project.json` kurulum/güncelleme (`--defaults`/`--set`/`--set-json`/`--merge`/`--force`) + log/taslak açma | Yok | Yüksek (2209-A şeması ve şablonlar) | `REFACTOR_TO_CORE` |
| `tools/status.py` | 186 | Karışık | CLI / manuel | Tek ekran durum özeti, kalan gün, 4 denetçi özeti, açık soru sayısı, sonraki adım | Yok | Yüksek (TYBS/2209-A akışı) | `REFACTOR_TO_CORE` |
| `tools/sync_skills.py` | 75 | LF | CLI / manuel | `.claude/skills/` → `.agents/skills/` `copytree` + `--check` | Yok | Yok (genel altyapı — yön ters) | `REPLACE` |
| `tools/verify_source.py` | 362 | CRLF | CLI+lib / argparse | Crossref + OpenAlex + S2 + doi.org çapraz künye doğrulama (`VERIFIED/PARTIAL/CONFLICT/NOT_FOUND`) | 4 HTTP JSON API (urllib, 30s) | Yok (yalnız UA dizgesi) | `REFACTOR_TO_CORE` |
| `tools/bibkit.py` | 295 | CRLF | lib+CLI / manuel | `references.json` → `library.bib`, `list` (TÜBİTAK biçimi), `lint` | Yok | Karma (`format_entry`, YÖK tez, `ön baskı`) | `REFACTOR_TO_CORE` |
| `tools/matrix.py` | 176 | CRLF | CLI+lib / manuel | `literature-matrix.xlsx` `init`/`add`/`validate` + `references.json` eşleme | Yok | Düşük (ikili XLSX kanonik depo) | `REPLACE` |
| `tools/call_watch.py` | 134 | CRLF | CLI+lib / manuel | Yalnız `tubitak.gov.tr` belgelerini indirip SHA-256 karşılaştırır (strict redirect guard) | `tubitak.gov.tr` (urllib, 30s) | Tam (`ALLOWED_DOMAIN`, `cache/tubitak/`) | `MOVE_TO_TUBITAK_PACK` |
| `tools/check_application.py` | 447 | Karışık | CLI+lib / manuel | 2209-A/TYBS sınır, takvim (%100, yasak adım), bütçe, marka yasağı, atıf-kaynakça, DOI | Yok | Tam (TYBS/2209-A kuralları) | `MOVE_TO_TUBITAK_PACK` |
| `tools/check_writing.py` | 395 | LF | CLI+lib / manuel | `writing-lint.json` desenleri, satır-korumalı `strip_noise`, ölçülebilirlik, uzun cümle | Yok | Karma (motor genel; 1.1/1.2/3.1 2209-A) | `REFACTOR_TO_CORE` |
| `tools/check_consistency.py` | 247 | Karışık | CLI+lib / manuel | `project.json` ↔ `proposal` ↔ `TYBS` tutarlılık, yer tutucu, sonuç dili, tanımsız H/AS | Yok | Karma (çekirdek mantık + TYBS/TL) | `REFACTOR_TO_CORE` |
| `tools/check_report.py` | 295 | LF | CLI+lib / argparse | DOCX Şekil/Tablo ardışıklık+atıf, kaynakça, DOI, placeholder, boş T07, mock-data | Yok | Karma (`KL` stilleri, T07, Türk Kanun) | `REFACTOR_TO_CORE` |
| `tools/import_draft.py` | 275 | LF | CLI+lib / argparse | DOCX/PDF/MD/TXT → MD + `original/` arşiv + TYBS bölüm eşleme | Yok | Karma (ingest genel; `SECTION_HINTS` TYBS) | `REFACTOR_TO_CORE` |
| `tools/docxkit.py` | 395 | LF | saf lib / yok | T07 resmî şablon doldurma + OOXML `SectionWriter` (SEQ, tablo, şekil, kaynakça) | Yok | Karma (OOXML genel; T07 kapak/imza özel) | `REFACTOR_TO_CORE` |
| `tools/md2docx.py` | 342 | CRLF | CLI+lib / manuel | Sınırlı Markdown (`[[TOC]]`, `[[PAGEBREAK]]`, `[[KAYNAKCA]]`) → akademik DOCX | Yok | Düşük (TR/`KL Note` varsayılanı) | `REFACTOR_TO_CORE` |
| `tools/docx_to_pdf.py` | 144 | CRLF | CLI+lib / manuel | DOCX → PDF (Windows Word COM birincil, LibreOffice `soffice` yedek) | Yok (subprocess) | Yok | `REFACTOR_TO_CORE` |
| `tools/docx_to_pdf.ps1` | 52 | **LF** | PS1 yardımcı | Windows Microsoft Word COM ile alan/TOC güncelleme + PDF/A-1 dışa aktarım | Yok (Word COM) | Yok (Windows genel) | `REFACTOR_TO_CORE` |
| `tools/pdf_check.py` | 112 | LF | CLI+lib / argparse | PDF A4 boyutu, boş sayfa, kenar taşması, gömülü font, yetim başlık + 110 dpi PNG | Yok | Yok (genel, sabit A4) | `KEEP_AS_IS` |
| `tools/sample_report.py` | 148 | LF | CLI+lib / argparse | T07 üzerinde kurgusal geçerli / `--broken` negatif test DOCX üreteci | Yok | Tam (T07 şablonu) | `MOVE_TO_TUBITAK_PACK` |
| `tools/stats.py` | 133 | LF | saf lib / yok | `wilson_ci`, `worst_case_margin`, `holm`, `mcnemar_test`, `cohen_kappa`, `prf1`, `association_test` | Yok | Yok (saf çekirdek) | `KEEP_AS_IS` |
| `tools/figstyle.py` | 91 | LF | saf lib / yok | Okabe-Ito renk körlüğü paleti, 300 dpi, Türkçe ondalık, 4'lü kayıt (`PNG+SVG+CSV+JSON`) | Yok | Yok (saf çekirdek) | `KEEP_AS_IS` |

### 4.2 `[DOĞRULANMIŞ BULGU]` 12 Doğrulanmış Hata (Verifier Genişletmeleri Dahil)

| ID | Önem | Konum | Doğrulanmış Teknik Kök Neden ve Etki |
| :--- | :---: | :--- | :--- |
| **`BUG-01`** | **YÜKSEK** | `tools/check_application.py:236-240` | `_doi_check()` fonksiyonu `line = bibkit.format_entry(rec)` üzerinde `line.split(f"({rec['year']}")[0]` çalıştırır. `bibkit.format_entry()` yılı parantezsiz ürettiğinden (`Soyad, A. 2020.`), `head` **DOI dahil tüm satır** olur ve `e.startswith(head) and f"({rec['year']}" in e` koşulu eksik DOI durumunda **hem TÜBİTAK hem APA biçimli kaynakçalarda %100 `False` döner (ölü kod)**. `tests/test_check_application.py:187-193` yalnız negatif yolu test ettiği için hata yakalanmamıştır. |
| **`BUG-02`** | **YÜKSEK** | `tools/verify_source.py:114, 123-129, 137, 140, 193-202` | `openalex()` `OPENALEX_API_KEY` değerini URL sorgu parametresine (`?api_key=...`) gömer. Üçlü arıza doğurur: (1) `_get()` ham URL'yi `sources/cache/<sha24>.json` dosyasına **düz metin** yazar; (2) satır `137` ve `140` HTTP/ağ hatalarında ham URL'yi **`stderr`'e basarak** API anahtarını log/transkriptlere sızdırır; (3) satır `114` anahtarı SHA-256 önbellek anahtarına kattığından anahtar rotasyonu tüm OpenAlex önbelleğini geçersiz kılar. |
| **`BUG-07`** | **YÜKSEK** *(Yükseltildi)* | `tools/check_consistency.py:50-53, 185-195` | `proposal.md` ↔ `tybs-application.md` sayı karşılaştırması yalnızca `_section_key` numarasıyla yapılır. Doğrudan çalıştırıldığında: (1) sondaki nokta farkı (`"1.1." != "1.1"`) nedeniyle `1.1` ve `1.2` hiç karşılaştırılmaz; (2) Yöntem (`4.` vs `2.`) ve Çalışma Takvimi (`5.1` vs `3.1`) karşılaştırılmaz; (3) **4 çift tamamen alakasız bölüm** yanlışlıkla eşleştirilip yanlış-pozitif üretilir (`2. Literatür`↔`2. Yöntem`, `4. Yöntem`↔`4. Yaygın Etki`, `5. Proje Yönetimi`↔`5. Diğer Konular`, `6. Etik`↔`6. Ekler`). |
| **`BUG-03`** | **ORTA** | `tools/verify_source.py:256-261, 312-316` | `doi_resolves() -> bool \| None` imzasına rağmen `_get()` geçici ağ/timeout/5xx hatasında `None` döndüğünde `False` döner ve geçerli DOI'yi `CONFLICT` işaretler. |
| **`BUG-04`** | **ORTA** | `tools/md2docx.py:196` | `references_for()`, `check_report.citations(text)` çağrısına `institution_aliases()` geçirmez (`check_report.py:185` geçirir). Kurum takma adıyla (`TÜİK` vb.) yapılan atıflar `[[KAYNAKCA]]` çıktısından sessizce düşer. |
| **`BUG-05`** | **ORTA** | `tools/check_application.py:132-139` | `rules/2209a-2026.json:43` *"Başlık ve öneride"* marka yasağı koyarken `tybs_checks()` yalnız `rules.tybs_sections` içindeki bölümleri tarar; `"Başlık"` listede olmadığı için başlıktaki yasaklı marka yakalanmaz. |
| **`BUG-06`** | **ORTA** | `tools/init_project.py:210-214` | `--set-json` (`from_file=True`) `_resolve_value()` tip korumasını atlayıp geçersiz tipli `LIST_FIELDS`/`DICT_FIELDS` değerlerini `project.json`'a yazar ve çıkış kodu `0` döner. |
| **`BUG-08`** | **DÜŞÜK** | `tools/check_writing.py:31` | `WRITING_RULES_FILE` import anında sabitlenir; çalışma zamanı `PATHS` yönlendirmesini görmez (`tests/test_check_writing.py:90`'da `importlib.reload` hack'i gerektirir). |
| **`BUG-09`** | **DÜŞÜK** | `tools/sample_report.py:130-134` | `_add_dummy_figure()` `tempfile.mkstemp()` ile oluşturduğu geçici PNG'yi silmez (temp klasör sızıntısı). |
| **`BUG-10`** | **DÜŞÜK** | `tools/docx_to_pdf.ps1:40`, `tools/docx_to_pdf.py:38-59,86` | PS1 betiği sayfa sayımı için içeriden tekrar `& uv run python` çağırır (`uv` PATH'te yoksa başarısız); `docx_to_pdf.py` Word COM'u yoklama ve dönüştürme için iki kez başlatır ve `convert_with_word()` içinde `timeout` yoktur. |
| **`BUG-11`** | **DÜŞÜK** | `tools/md2docx.py:334-335` | `sys.stdout.reconfigure(encoding="utf-8")` satırı yinelenmiştir. |
| **`BUG-12`** | **DÜŞÜK** | `tools/bibkit.py:159-193` | `format_entry_apa()` CLI'dan erişilemez ve boş `authors`/`title` için `IndexError` korumasızdır; buna karşın `citation-management/SKILL.md:3,26` APA 7 çıktısı vaat eder. |

### 4.3 `[DOĞRULANMIŞ BULGU]` Kod Tekrarı ve Kişisel Proje Kalıntıları

- **5 Kod Tekrarı Kümesi:** (1) 4 ayrı Türkçe metin normalizasyonu (`verify_source.py:53-64`, `check_report.py:66-73`, `import_draft.py:52-54`, `bibkit.py:74`); (2) 4 ayrı Markdown başlık/bölüm ayrıştırıcısı (`check_application.py:56-86`, `check_consistency.py:37-53`, `check_writing.py:138-144,323-330`, `import_draft.py:152-170`); (3) 3 ayrı yazar-yıl atıf çıkarıcısı (`check_application.py:174-203`, `check_report.py:56-63,99-116`, `check_writing.py:206-225`); (4) 4 ayrı pipe-tablo ayrıştırıcısı (`check_application.py:329-336`, `check_writing.py:274-288`, `check_consistency.py:109-113`, `md2docx.py:178-184`); (5) 14 dosyada tekrarlanan `sys.path.insert` ve 5 `argparse` / 12 manuel `sys.argv` ayrıştırma karmaşası.
- **Kalıntılar ve Global Durum:** `docxkit.py:225` `SectionWriter.counters` sınıf düzeyinde değiştirilebilir global sayaçtır; `docxkit.py:87-126`, `md2docx.py:106` ve `check_report.py:155,165` önceki kişisel projenin `KL` stil önekini (`KL Body`, `KL Caption`, `KL Reference`, `KL Note`) sabit kodlar; `check_consistency.py:61` `site|sitede|kuruluş` birimini, `check_writing.py:201,305` `N≥450` örneğini, `check_application.py:3,245` `KAYNAK tools/` ve `docs/kaynaklar.md` yorumlarını taşır.

---

## 5. Skill Envanteri ve Senkronizasyon Denetimi (25 Skill)

### `[DOĞRULANMIŞ BULGU]` Senkronizasyon ve Frontmatter Özeti

- `.claude/skills/` (25 skill, 1.668 satır) ve `.agents/skills/` (25 skill) **%100 bayt bayt özdeştir** (`sync_skills.py --check` çıkış 0).
- Hiçbir skill'in altında `references/`, `scripts/` veya `assets/` destek klasörü yoktur; tamamı tek `SKILL.md` dosyasından oluşur (en büyüğü `draft-revision` 151 satır / 7.781 bayt — Antigravity'nin 24 KB / 500 satır sınırının rahatça altındadır).
- **Frontmatter Kesişimi:** 25/25 skill yalnızca **`name` ve `description`** anahtarlarını içerir. `[DEĞERLENDİRME]` Hedef v2.0 mimarisinin bağlayıcı kararı (`ADR-005` / `C-03`: yalnızca 5 güvenli Agent Skills alanı, `allowed-tools` ve `context: fork` yasak; 25 parçalı skill yerine **`references/*.md` kademeli açılımlı 12 odaklı yaşam döngüsü skill'i**) açısından bu minimal frontmatter **bir eksiklik değil, taşınabilirlik için hazır bir avantajdır**.

### `[DOĞRULANMIŞ BULGU]` 25 Skill Envanteri

| # | Skill Adı | Satır | EOL | Çağırdığı Araç / Satır İçi Komut | Bağımlı Skill'ler | Alan Bağımlılığı | Hedef Sınıf |
| --: | :--- | ---: | :---: | :--- | :--- | :--- | :--- |
| 1 | `academic-audit` | 58 | LF | `status`, `bibkit lint`, `matrix validate`, `check_consistency`, `check_application --tybs`, `check_writing --strict`, `check_report`, `pdf_check` | `budget-timeline`, `ai-research-compliance`, `consistency-hunt`, `reviewer-simulation` | Karma (ön inceleme 2209-A) | `REFACTOR_TO_CORE` |
| 2 | `academic-research` | 48 | LF | *Araç yok* — ham `curl -s` OpenAlex (satır 32!) | `source-verification` | Genel + TR (DergiPark/YÖK) | `REFACTOR_TO_CORE` |
| 3 | `academic-tables` | 45 | LF | `docxkit` (import) | `docx-engineering`, `report-consistency` | Genel | `REFACTOR_TO_CORE` |
| 4 | `academic-turkish` | 65 | CRLF | `check_writing` | `ai-research-compliance`, `literature-synthesis` | Karma (TR + TYBS taahhüt) | `REFACTOR_TO_CORE` |
| 5 | `ai-research-compliance` | 57 | LF | *Araç yok* (elle `logs/ai-use-log.md`) | `source-verification` | Karma (ÜYZ v04 / AYEK) | `REFACTOR_TO_CORE` |
| 6 | `budget-timeline` | 68 | CRLF | `check_application --tybs`, `check_consistency` | `check_writing` (ref) | **2209-A'ya özgü** | `MOVE_TO_TUBITAK_PACK` |
| 7 | `call-update` | 63 | LF | `call_watch`, `config`, `check_application --tybs` | — | **2209-A'ya özgü** | `MOVE_TO_TUBITAK_PACK` |
| 8 | `citation-management` | 37 | LF | `bibkit lint\|bib\|list` | `source-verification` | Karma (APA/TÜBİTAK) | `REFACTOR_TO_CORE` |
| 9 | `consistency-hunt` | 80 | CRLF | `check_consistency`, `check_application --tybs`, `bibkit lint`, `check_writing` | `proposal-writing`, `reviewer-simulation` | Karma | `REFACTOR_TO_CORE` |
| 10 | `data-analysis` | 80 | LF | `stats` + `config` (import) | `scientific-visualization` | Genel | `REFACTOR_TO_CORE` |
| 11 | `docx-engineering` | 71 | LF | `docxkit`, `docx_to_pdf`, `pdf_check`, `md2docx`, `check_report` | `report-consistency`, `call-update` | Karma (T07 şablon) | `REFACTOR_TO_CORE` |
| 12 | `draft-revision` | 151 | CRLF | `import_draft`, `status`, `init_project --merge`, `verify_source`, `bibkit lint`, `check_application`, `check_consistency`, `check_writing` | 11 skill (orkestratör) | Karma | `REFACTOR_TO_CORE` |
| 13 | `final-report` | 62 | LF | `check_report`, `docx_to_pdf`, `pdf_check` | `methodology-review`, `report-consistency`, `docx-engineering`, `ai-research-compliance` | **2209-A'ya özgü** (T07/BİDEB) | `MOVE_TO_TUBITAK_PACK` |
| 14 | `idea-refinement` | 97 | CRLF | *Araç yok* (`project/project-brief.md`) | `draft-revision`, `academic-research`, `methodology-review`, `proposal-writing` | Karma (adım 0 uygunluk) | `REFACTOR_TO_CORE` |
| 15 | `literature-review` | 49 | LF | `matrix add\|validate` + satır içi `python -c` (`pypdf`, satır 20) | `source-verification` | Genel | `REFACTOR_TO_CORE` |
| 16 | `literature-synthesis` | 36 | LF | *Araç yok* — satır içi `python -c` (`pandas.read_excel`, satır 18) | `academic-research`, `academic-turkish`, `report-consistency` | Genel | `REFACTOR_TO_CORE` |
| 17 | `methodology-review` | 72 | CRLF | `stats` (ref) | `data-analysis` | Genel (hafif 2209-A atfı) | `REFACTOR_TO_CORE` |
| 18 | `onboarding` | 77 | CRLF | `uv sync`, `status`, `init_project --set/--merge/--defaults` | `draft-revision`, `academic-research`, `idea-refinement` | Karma | `REFACTOR_TO_CORE` |
| 19 | `project-context` | 46 | LF | `status` | — | Karma | `REFACTOR_TO_CORE` |
| 20 | `proposal-writing` | 96 | CRLF | `check_writing`, `bibkit bib\|lint`, `check_application --tybs` | `idea-refinement`, `academic-research`, `consistency-hunt`, `reviewer-simulation`, `source-verification` | **2209-A'ya özgü** | `MOVE_TO_TUBITAK_PACK` |
| 21 | `report-consistency` | 44 | LF | `check_report`, `check_application`, `sample_report --broken` | `academic-turkish`, `academic-audit` | Karma | `REFACTOR_TO_CORE` |
| 22 | `reviewer-simulation` | 92 | CRLF | *Araç yok* (prose rubrik + izole alt-ajan önerisi) | `proposal-writing`, `consistency-hunt` | Karma (rubrik 2209-A) | `REFACTOR_TO_CORE` |
| 23 | `scientific-visualization` | 58 | LF | `figstyle` (import) | `data-analysis`, `academic-tables` | Genel | `KEEP_AS_IS` |
| 24 | `source-verification` | 58 | LF | `verify_source`, `bibkit lint` | `literature-review` | Genel | `REFACTOR_TO_CORE` |
| 25 | `tybs-application-check` | 58 | Karışık | `check_application --tybs`, `bibkit list` | `ai-research-compliance` | **2209-A'ya özgü** | `MOVE_TO_TUBITAK_PACK` |

### `[DOĞRULANMIŞ BULGU]` Skill İçi Somut Hatalar

- `academic-research/SKILL.md:32` ham `curl -s` OpenAlex çağrısı hem Windows PowerShell 5.1'de `Invoke-WebRequest` alias'ıyla kırılır hem de Şubat 2026 OpenAlex API anahtarı politikasıyla anahtarsız aramada günlük limite takılır (çifte kırılma).
- `academic-tables/SKILL.md:29` ve `docx-engineering/SKILL.md:37` `SectionWriter.SECTIONS` yazar (doğrusu `docxkit.SECTIONS`, `tools/docxkit.py:58`).
- `academic-audit/SKILL.md:37` `check_writing.py` henüz yokmuş gibi eski bir not bırakmıştır.
- `citation-management/SKILL.md:3,26` APA 7 çıktısı vaat ederken `bibkit.py list` TÜBİTAK biçimi üretir.
- `literature-review/SKILL.md:22` (`pdf` skill) ve `docx-engineering/SKILL.md:3` (`docx` skill) kitin parçası olmayan harici skill'lere referans verir.
- `reviewer-simulation/SKILL.md:28` ve `draft-revision/SKILL.md:90` izole hakem alt-ajanı önerir ancak taşınabilir izole yürütme protokolü yoktur (Faz 1'de tek-oturum izole denetim paketi, Faz 2'de opsiyonel 3-hedefli rol derleyicisi tanımlanır — `ADR-007`).

---

## 6. Veri Modelleri, Durum Yönetimi ve Test/Kalite Kapıları

### 6.1 `[DOĞRULANMIŞ BULGU]` Veri Depoları ve Provenance Boşlukları

| Veri Deposu | Biçim | Mevcut Güçlü Yön | Doğrulanmış Eksikler ve Hedef Karşılığı |
| :--- | :--- | :--- | :--- |
| `project.json` | JSON | Merkezi ayar, `TBD` disiplini, `checks.*` kancaları | Resmî Pydantic/JSON Schema, `schema_version`, dil parametresi (`locale: "tr" \| "en"`), aktif domain pack ve yetenek kapıları yok → `workspace.json` + `state/workflow.json` (`CG1`–`CG5` + `pack_stage`, `ADR-001`, `ADR-002`, `ADR-003`). |
| `sources/references.json` | JSON array | Tek doğruluk kaynağı (`library.bib` türetilir), `status` zorunlu | CSL-JSON uyumsuz; `verification/<id>.json` bağı, retraction bayrağı, preprint↔VoR ilişkisi, katmanlı kanıt düzeyi (`L1`/`L2`/`L3`), PDF SHA-256 ve OA URL yok → `sources/catalog.json` (`ADR-008`, `ADR-009`). |
| `sources/literature-matrix.xlsx` | İkili XLSX | `references.json` çapraz doğrulaması, `TAM METİN OKUNMADI` | Git diff/merge imkânsız, Türkçe anahtar adları, yinelenen ID kontrolü ve sayfa/bbox/quote span provenance yok → `knowledge/evidence.jsonl` + tek yönlü XLSX export (`ADR-008`). |
| `sources/search-log.md` & `logs/*.md` | Markdown | Düşük sürtünme, insan-okunur | Makine-doğrulanır değil; `ai-use-log.md` git-dışı elle tutuluyor → Git-izlenen temiz, düz PROV-O hizalı `logs/provenance.jsonl` (zorunlu JSON-LD `@context` olmadan; opsiyonel `ri export prov-jsonld`) + git-dışı `.research/{traces,cache}/` (`ADR-012`). |
| `report/mock-data.json` & `figures/*.json` | JSON | Mock sızıntı koruyucu ve 4'lü şekil provenance'ı | `analysis-log.md` ve `data/raw/` hash bütünlüğü otomatik doğrulanmıyor. |

`[DEĞERLENDİRME]` En büyük epistemik boşluk, metindeki bir iddiayı kaynak makalenin kesin konumuna (`page_no`/`bbox`/`charspan`/`quote`) veya bir analiz çalıştırmasının girdi hash'ine bağlayan **Claim → Evidence Span → Verified Source → Output Artifact** zincirinin ve doğrusal olmayan deterministik **Yetenek Kapılarının (`CG1`–`CG5`)** (statik `workspace.json`'dan ayrık `state/workflow.json`) olmamasıdır (`ADR-001`, `ADR-008`, `ADR-009`).

### 6.2 `[DOĞRULANMIŞ BULGU]` Test Paketi ve Kapsam Boşlukları (21 Test Dosyası)

- **Çalıştırma Özeti:** 194 toplanan öğe (175 `def test_*` + parametrik genişlemeler) → **193 passed, 1 skipped** (`tests/test_pdf_check.py::test_end_to_end_with_libreoffice`, LibreOffice yok), **0 failed**, süre **30,65 sn**. `ruff check`: **0 hata**. `sync_skills.py --check`: **çıkış 0**.
- **Araç Bazlı Kritik Kör Noktalar:**
  - `tools/sample_report.py`: Yalnız `--help` testi var; `build(broken=False/True)` → `check_report.check()` negatif testi pytest'te **hiç koşmuyor**.
  - `tools/docx_to_pdf.ps1` & `tools/docx_to_pdf.py`: Word COM yolu, motor seçimi ve `main()` **test edilmemiş**.
  - `tools/verify_source.py`: Tüm sağlayıcılar monkeypatch'lendiği için Crossref/OpenAlex/S2 JSON ayrıştırıcıları, `doi_resolves()` yanıt kodları ve HTTP 429 retry **hiç test edilmemiş**.
  - `tools/import_draft.py`: `_pdf_to_md()` ve `_pdf_heading()` için **sıfır test**.
  - `tools/check_application.py`: Eksik DOI pozitif testi yok (`BUG-01`'i gizledi).
  - `tools/config.py`: Ayrı `test_config.py` yok; `main()`, `--json`, `latest_rules_file()`, `document()` doğrudan test edilmemiş.
  - `tools/docxkit.py` & `tools/md2docx.py` & `tools/pdf_check.py`: `SectionWriter.table/figure/bullets/references`, `[[TOC]]`/`[[PAGEBREAK]]`/`institution_aliases`, gömülü olmayan font ve yetim başlık dalları test edilmemiş.
- **Kırılgan Test Örüntüleri:** 3 ayrı dosyada kopyalanmış yerel `fake_bibkit` + `sys.modules` monkeypatch (`test_check_report.py`, `test_md2docx.py`, `test_regressions_checks.py`); `test_check_writing.py:90`'da `importlib.reload(check_writing)`; `test_check_consistency.py:9` ve `test_regressions_core.py:306`'da import sırasına hassas `REPO_ROOT = config.ROOT`; `test_figstyle.py`'de sıfırlanmayan global `plt.rcParams`.
- **Eksik Test Katmanları (`ADR-013`):** Faz 1'de çevrimdışı HTTP sözleşme/VCR testleri (`respx`), saf-`pytest` deterministik adversarial paketi (uydurma DOI, retracted yayın, preprint-VoR, sentetik sızıntı, API anahtarı sızıntısı, pack kural ihlali, PDF prompt-injection zarfı) ve skill kontrat testleri; Faz 2'de Promptfoo semantik L2, 3-host parite protokolü ve Inspect AI L3 değerlendirmesi.

---

## 7. Güncel Varlık Sınıflandırma Matrisi (66 Birim — `C-01`..`C-11` Hizalı)

`[DEĞERLENDİRME]` Faz 1 doğrulama kararları (`C-01` kanonik `.agents/skills/`, `C-02` düz 1-düzey pack materyalizasyonu, `C-03` 5-alan frontmatter, `C-06` ayrık paket vs çalışma alanı) uygulanarak kesinleştirilmiş sınıflandırma:

| Sınıf | Adet | Kapsanan Varlıklar |
| :--- | :---: | :--- |
| **`KEEP_AS_IS`** | **5** | `tools/stats.py`, `tools/figstyle.py`, `tools/pdf_check.py`, `skill: scientific-visualization`, `data/data-dictionary.md + analysis/analysis-log.md + report/mock-data.json` |
| **`REFACTOR_TO_CORE`** | **37** | **13 araç** (`config`, `init_project`, `status`, `verify_source`, `bibkit`, `check_writing`, `check_consistency`, `check_report`, `import_draft`, `docxkit`, `md2docx`, `docx_to_pdf.py`, `docx_to_pdf.ps1`) · **19 skill** (`academic-audit`, `academic-research`, `academic-tables`, `academic-turkish`, `ai-research-compliance`, `citation-management`, `consistency-hunt`, `data-analysis`, `docx-engineering`, `draft-revision`, `idea-refinement`, `literature-review`, `literature-synthesis`, `methodology-review`, `onboarding`, `project-context`, `report-consistency`, `reviewer-simulation`, `source-verification`) · `rules/writing-lint.json` · `project/project-brief.md` · `templates/logs/*` · `tests/` · `.github/workflows/ci.yml` |
| **`MOVE_TO_TUBITAK_PACK`** | **18** | **3 araç** (`call_watch.py`, `check_application.py`, `sample_report.py`) · **5 skill** (`budget-timeline`, `call-update`, `final-report`, `proposal-writing`, `tybs-application-check`) · `rules/2209a-2026.json` · `project/{official-report-template.docx, requirements-checklist.md, tubitak-sources.md, tybs-screens.md, writing-guide.md}` · `templates/{proposal.md, tybs-application.md, permissions/*}` · `prompts/00..09` |
| **`REPLACE`** | **4** | `tools/sync_skills.py` (→ `ri install-skills --global` varsayılan küresel kurulum + opsiyonel `ri sync-adapters --local` + motor reposu `CI-G1..CI-G8`), `tools/matrix.py` (→ JSONL kanıt deposu + tek yönlü XLSX export), `CLAUDE.md & AGENTS.md` (→ kanonik `AGENTS.md` + `@AGENTS.md` köprüsü), `pyproject.toml` (`package = false` → yeni bağımsız `research-intel` reposunda kurulabilir `src/research_intel/` + `ri` CLI, `requires-python = ">=3.11"`) |
| **`RETIRE`** | **2** | Kök `logs/{decisions,open-questions,quality-audit}.md` çift kopyaları (yalnız `ri init` şablonundan üretilir); elle yönetilen `.claude/skills/*` kanonik kaynak rolü (artık kanonik değil, CI-kapılı üretilen fiziksel ayna olur — bkz. `ADR-004` / `C-01`). |

*(66 varlığın tamamı tekil gerekçe ve hedef yollarıyla `json/current-state-audit.json` ve `08-migration-plan.md` içinde eşleştirilmiştir.)*

---

## 8. Taşınabilirlik Gerçekliği ve Evrim Engelleyicileri

- **Claude Code:** Mevcut birincil hedef (`.claude/skills/`, `CLAUDE.md`); ancak `.agents/skills/` klasörünü okumaz ve Windows'ta symlink kullanımı kırılır (`ADR-004`). v2.0 mimarisinde `ri install-skills --global` fiziksel aynayı `~/.claude/skills/` altına kurar; kullanıcı depolarında 0 kopya skill bırakır.
- **OpenAI Codex:** `.agents/skills/` (ve küresel `~/.agents/skills/`) ile `AGENTS.md` okur; ancak `v0.176.0+` sürümünde ilk listede `description` alanını gizlediğinden mevcut 25 jenerik skill adının (ör. `project-context`, `onboarding`) kendi kendini anlatan 12 odaklı fiil-nesne kebab-case yaşam döngüsü skill'ine konsolide edilmesi gerekir (`ADR-005`).
- **Google Antigravity:** `[DOĞRULANMIŞ BULGU]` Mevcut repoda `AGENTS.md` ve `.agents/skills/` içindeki 25 skill'i otomatik keşfedebilmektedir; ancak Antigravity'nin **1-düzey tarama sınırı** (`packs/` alt klasörlerini atlaması) ve **24 KB** tavanı yeni mimaride düz materyalizasyonu (`<pack>-<verb-noun>`) ve `references/*.md` kademeli açılımını zorunlu kılar (`ADR-005`). Faz 1–2'de yerel stdio MCP'nin sandbox eksikliği ve 3 ayrı config maliyeti nedeniyle CLI-First (`uv run ri <cmd> --json`, PowerShell 5.1 için `--input`/`stdin` güvenli) seçilip ince MCP `2026-07-28` sarmalayıcı koşullu Faz 3'e bırakılmıştır (`ADR-006`).
- **Çapraz İşletim Sistemi:** Windows PowerShell 5.1 tırnak yutma (`--merge`/`--set-json` → v2.0'da `--input`/`stdin` JSON), `curl` alias kırılması, Word COM çift başlatma/PDF-A asimetrisi, Linux/macOS Arial font eksikliği ve `.gitattributes` EOL sapması Faz 0 ve Faz 1'de kapatılacak öncelikli teknik borçlardır (ayrıntılar için bkz. [`08-migration-plan.md`](08-migration-plan.md), [`09-risks-debt-and-alternatives.md`](09-risks-debt-and-alternatives.md) ve [`10-prioritized-roadmap.md`](10-prioritized-roadmap.md)).
