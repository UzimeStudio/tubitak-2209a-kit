# Research Intelligence Kit — Master Mimari Paket ve Navigasyon Rehberi (v2.0)

> **Sözleşme Sürümü:** **v2.0** (`schema_version: "2.0.0"`) · **Tarih:** 2026-12-15  
> **Temel Depo (*Baseline*):** `tubitak-2209a-kit` (`main@034a7a7` · 150 izlenen dosya · 21 araç · 25 skill · 193 geçen / 1 atlanan test)  
> **Hedef Ürün:** **Research Intelligence Kit** — Akademik ve Kanıt-Tabanlı Araştırma Zekâsı İşletim Sistemi (`keşif → doğrulama → kanıt/analiz → yazım`; `tubitak-2209a` Pack #1)  
> **İki-Depolu Dağıtım:** `tubitak-2209a-kit` (`v0.1.1` / `v0.1-tubitak-2026` LTS) + Yeni Bağımsız Motor Deposu **`research-intel`** (`src/research_intel/`, CLI `ri`, `uv run ri <cmd> --json`)  
> **Sıfır Kod Değişikliği Garantisi:** Bu paket salt mimari araştırma ve tasarım teslimatıdır; mevcut `tubitak-2209a-kit` kaynak kodlarında, araçlarında, skill'lerinde ve testlerinde **sıfır değişiklik** yapılmıştır (`git diff --stat` boş; `git status --short` yalnız `?? docs/`).

---

## 1. Yönetici Özeti (Executive Summary — v2.0)

### Problem Tanımı ve Ölçek Gerçekliği
Mevcut `tubitak-2209a-kit` deposu tek bir TÜBİTAK 2209-A başvurusu için yüksek disiplinli, halüsinasyon-karşıtı bir ilk prototiptir (bkz. [`01-current-state-analysis.md`](01-current-state-analysis.md)). Ancak salt-okunur teknik denetim, bu yapının çok-amaçlı ve üç ajan platformunda (**Claude Code**, **OpenAI Codex**, **Google Antigravity**) kaymasız çalışan bir **Araştırma Zekâsı İşletim Sistemine** evrilmesini engelleyen **beş yapısal darboğaz** ve **12 doğrulanmış hata** ortaya koymuştur:

1. **Depo = Tek Çalışma Alanı Kilidi (`package = false`):** Motor kodu, tek proje verisi ve 25 skill aynı kökte iç içedir; 14 araç `sys.path.insert` yamasına bağımlıdır.
2. **Yüksek Öncelikli Doğruluk ve Güvenlik Hataları:** `BUG-01` (`tools/check_application.py:236-240`, eksik DOI kontrolü hem TÜBİTAK hem APA biçiminde %100 ölü kod), `BUG-02` (`tools/verify_source.py`, `OPENALEX_API_KEY` hem disk önbelleğine hem `stderr`'e düz metin sızıyor ve anahtar rotasyonunda önbelleği kırıyor) ve `BUG-07` (`tools/check_consistency.py`, `1.1`/`1.2` bölümlerini atlayıp 4 çift tamamen alakasız bölümü çapraz karşılaştırıyor).
3. **Eksik Bilimsel Kanıt & Keşif Çekirdeği:** Literatür keşif CLI'si yoktur (`academic-research/SKILL.md:32` Windows PowerShell'de ve 2026 OpenAlex politikasında kırılan ham `curl -s` önerir); yapılandırılmış PDF çıkarımı, kademeli kanıt modeli, provenance defteri ve retraction/VoR kapısı eksiktir; ikili `literature-matrix.xlsx` Git diff/merge dostu değildir.
4. **Dörtlü Kod Tekrarı ve Dil/Kurum Kilidi:** Türkçe katlama, Markdown bölümleyici, yazar-yıl atıf çıkarıcı ve pipe-tablo ayrıştırıcı 3–4 araçta çatallanmış; çekirdekte Türkçe/2209-A sabitleri gömülü ve Pydantic v2 şema sözleşmeleri yoktur.
5. **Üçlü Platform Sürtünmesi:** `.claude/skills/` ↔ `.agents/skills/` yönü açık standartla ters, 25 parçalı skill yüzeyi dağınık; Antigravity 1-düzey tarama/24 KB sınırları ile Codex `v0.176.0+` `description` gizleme davranışı karşılanmamıştır.

### Neden Yama Yerine İki-Depolu Kontrollü Evrim (`ADR-002`, `ADR-014`)?
Tek geliştirici / küçük çekirdek ekip + yapay zekâ ajanları gerçekliğiyle (ilk 3–6 ay kullanıcıları: proje sahibi + akademisyenler ve TÜBİTAK 2209-A öğrencileri, **Windows 11 CPU-öncelikli** + macOS/Linux) hem 6 aylık aşırı-yüklü bir "büyük patlama" hem de monolitik yama reddedilir:

- **Faz 0 (`tubitak-2209a-kit`, `v0.1.1` + `v0.1-tubitak-2026` LTS, 2–3 gün):** `BUG-01..07` + kritik hijyen (`academic-research:32` ham `curl`, `docx_to_pdf.ps1` CRLF/timeout/`uv`) + regresyon testleri → güvenilir LTS dalında dondurma.
- **Faz 1 — Yalın Çekirdek MVP (`research-intel`, `v1.0.0`, 2–3 hafta):** Yeni temiz bağımsız repoda yalnızca kanıtlanmış çekirdek: `ri` CLI (`--input`/`stdin` PowerShell 5.1 UTF-8 güvenliği), `ri init --pack`, `ri install-skills --global` (+ ops. `--local`), `ri migrate-legacy`, 5 doğrusal olmayan Çekirdek Yetenek Kapısı (`CG1`–`CG5`), `packs/tubitak-2209a/` Pack #1, **12 odaklanmış skill**, Zero-Key Day-1 keşif (Crossref/Europe PMC/arXiv/Offline Retraction Watch + ops. OpenAlex), Kademeli Kanıt (`L1`/`L2`/`L3`), JATS+`pypdfium2`+`pdfplumber` (**Python `>=3.11`**, 3.14 uyumlu), yalın JSONL + düz PROV-O `logs/provenance.jsonl` + **bellek-içi Türkçe-katlamalı arama (`<5 ms` / `<500` kaynak)**, Katman B `prepare-entailment`/`record-entailment` ve `pytest`+VCR L1 + **pure-`pytest` deterministik Adversarial Suite**.
- **Faz 2 (`v1.1.0`–`v1.2.0`):** Ek Domain Pack'ler (`literature-review`, `journal-article`, `thesis`, `grant-proposal`), TR Ekosistemi (`TR Dizin` hız limitli API + CSV/XLS import, `DergiPark` OAI-PMH, `YÖK Tez` kesin HITL), Semantic Scholar + Zotero/Obsidian/Pandoc, opsiyonel `--extra parse` IBM Docling ONNX (`<3.14` wheel kısıtı **yalnız bu extra'da**), SQLite+FTS5 (`>500` kaynak) + opt-in `--extra semantic` `sqlite-vec` (`>2.000` belge / TR↔EN boşluğu), opsiyonel **3-Hedefli Rol Derleyici (`ADR-007`, `CI-G7`)**, Agent Plugins v1.0.0 + `.claude-plugin/`, **Promptfoo** semantik L2 + **3-Host Parite** + **Inspect AI** L3.
- **Faz 3 (`v2.0.0`, Koşullu — Tetikleyici-Kapılı):** İnce MCP `2026-07-28` sarmalayıcı (`src/research_intel/mcp_server.py`, 3–5 kaba taneli araç) + opsiyonel MCP Apps `ui://` + opsiyonel headless `PydanticAI`+`Prefect 3.0`. **A2A `v1.0.0` kalıcı olarak reddedilir.**

---

## 2. `v1.0 → v2.0` Gözden Geçirme Değişiklik Özeti

4 turluk mimari eleştirel inceleme sonucunda aşırı mühendislik ayıklanmış ve kilitli **v2.0 Sözleşmesi** tüm 23 dosyada eşitlenmiştir:

| Mimari Boyut | v1.0 Tasarımı | Kilitli v2.0 Sözleşmesi | Kazanç |
| :--- | :--- | :--- | :--- |
| **Depo Stratejisi (`ADR-002`, `ADR-014`)** | Tek repo içinde yerinde dönüşüm | İki-depolu ayrım: `tubitak-2209a-kit` (`v0.1.1`/`v0.1-tubitak-2026` LTS, 2–3 gün) + yeni bağımsız **`research-intel`** (`v1.0.0`, 2–3 hafta) | Sıfır kesintili LTS + tertemiz motor deposu |
| **Durum Yönetimi (`ADR-001`, `ADR-003`)** | Çekirdekte doğrusal 8 aşama (`S0`→`S8`) | Çekirdekte **5 doğrusal olmayan Yetenek Kapısı** (`CG1_WORKSPACE_VALID`..`CG5_PACK_VALIDATED`); iş akışı aşamaları Domain Pack (`pack.json`) içinde (`pack_stage`) | Hem doğrusal 2209-A hem döngüsel PRISMA / IMRaD desteği |
| **Dil Desteği (`ADR-003`)** | Türkçe-ağırlıklı çekirdek | Dil-parametreli çekirdek: `workspace.json:locale = "tr" \| "en"`, `rules/writing-{tr,en}.json`, `references/style-{tr,en}.md` | Sıfır Türkçe kilidi; uluslararası makale hazır |
| **Skill Dağıtımı & Sayısı (`ADR-004`, `ADR-005`)** | Her projeye 24 skill yerel kopyalama | **Global-varsayılan** (`ri install-skills --global` → `~/.agents/skills/` + `~/.claude/skills/`; ops. `--local`) ve **12 odaklı skill** (9 Çekirdek + 3 Pack #1 + `references/*.md`) | Kullanıcı repolarında 0 kopya motor skill'i; %52 daha az bakım |
| **Kanıt Modeli (`ADR-009`)** | İkili (tam metin yoksa engel) | Fail-Closed (`RETRACTED_BLOCKED`/`UNVERIFIED_BLOCKED` çıkış 4) + şeffaf **3 Kanıt Kademesi** (`L1_FULLTEXT_SPAN`, `L2_ABSTRACT_ONLY`, `L3_METADATA_CITED`) | Paywall makale, basılı kitap ve mevzuat dürüstçe desteklenir |
| **Keşif & Arama (`ADR-008`, `ADR-010`)** | Faz 1'de OpenAlex anahtar + SQLite+FTS5 + zorunlu JSON-LD `@context` | Faz 1 **Zero-Key Day-1** (Crossref/EPMC/arXiv/Offline RW + ops. OpenAlex), **düz PROV-O `provenance.jsonl`** (ops. `prov-jsonld`, çok-biçimli `ai-disclosure`) ve **bellek-içi TR arama (`<5 ms`)** → Faz 2 SQLite+FTS5 (`>500`) + TR ekosistemi | İlk gün sıfır sürtünme ve sıfır erken DB yükü |
| **Python & Ayrıştırma (`ADR-011`)** | Çekirdek `>=3.11,<3.14` + Faz 1 Docling | Çekirdek **`requires-python = ">=3.11"`** (Python 3.14 uyumlu) + Faz 1 JATS/`pypdfium2`/`pdfplumber`; Docling ONNX (`<3.14`) **yalnız Faz 2 `--extra parse`** | Python 3.14 uyumluluğu ve hafif MVP kurulumu |
| **Rol Derleyici & Eval (`ADR-007`, `ADR-013`)** | Faz 1'de 3-hedefli derleyici + Promptfoo | Faz 1 **`pytest`+VCR L1 + pure-`pytest` deterministik Adversarial** (sıfır harici eval çerçevesi); Faz 2 opsiyonel 3-Hedefli Rol Derleyici (`CI-G7`) + Promptfoo L2 + 3-Host Parite + Inspect AI L3 | 2–3 haftada gerçekçi, testli MVP teslimatı |

---

## 3. Teslimat Haritası ve Tam Navigasyon Tablosu (12 Rapor + 10 JSON)

Bu dizin toplam **23 dosya** içerir: bu indeks (`README.md`), kullanıcının talep ettiği 10 teslimatı karşılayan **10 ana mimari rapor (`01`..`10`)**, **14 bağlayıcı v2.0 ADR (`adrs.md`)**, **127 tekilleştirilmiş birincil kaynak (`references.md`)** ve **10 makine-okunur UTF-8 JSON (`schema_version: "2.0.0"`)** dosyası.

| Teslimat # | Markdown Raporu | Eşlenik JSON Çıktısı (`v2.0.0`) | Kapsam Özeti |
| :---: | :--- | :--- | :--- |
| **1** | [`01-current-state-analysis.md`](01-current-state-analysis.md) | [`json/current-state-audit.json`](json/current-state-audit.json) | `tubitak-2209a-kit` (`034a7a7`) teknik denetimi: 21 araç, 25 skill, 21 test (193/194), 12 doğrulanmış bug (`BUG-01`/`02`/`07` ağırlaştırılmış), 66 varlık sınıflandırması (`5/37/18/4/2`), v2.0 hedef referanslarıyla hizalı. |
| **2** | [`02-research-and-tech-comparison.md`](02-research-and-tech-comparison.md) | [`json/tech-comparisons.json`](json/tech-comparisons.json) | 2025–2026 doğrulanmış teknoloji karşılaştırmaları: 3 ajan platformu, açık standartlar, orkestrasyon çerçeveleri, 9 açık kaynak araştırma sistemi, 11 uluslararası + 4 TR API'si, 7 PDF ayrıştırıcı, depolama/indeksleme. |
| **3** | [`03-target-architecture.md`](03-target-architecture.md) | [`json/target-architecture.json`](json/target-architecture.json) | v2.0 5-katmanlı hedef mimari, 3 Mermaid diyagramı, iki-depolu ayrım, 5 Yetenek Kapısı (`CG1`–`CG5`), dil-parametreli `locale: tr\|en`, Kademeli Kanıt (`L1`/`L2`/`L3`), 11 bileşenli sorumluluk matrisi, `packs/tubitak-2209a/` Pack #1 ve `GAP-01` güvenlik/lisans/KVKK/ÜYZ sınırları. |
| **4** | [`04-platform-compatibility-strategy.md`](04-platform-compatibility-strategy.md) | [`json/target-architecture.json`](json/target-architecture.json) | Claude Code, OpenAI Codex ve Google Antigravity matrisi, `AGENTS.md` + `@AGENTS.md`, global-varsayılan `ri install-skills --global` (+ ops. `--local`), **12 odaklanmış skill** (`references/*.md`, 5-alan frontmatter), Faz 2 rol derleyicisi (`CI-G7`), CLI-First `--input`/`stdin` vs. Faz 3 koşullu MCP `2026-07-28`, `CI-G1`..`CI-G8` ve Windows 11/Python 3.14 kuralları. |
| **5** | [`05-agent-skill-tool-orchestration.md`](05-agent-skill-tool-orchestration.md) | [`json/target-architecture.json`](json/target-architecture.json) | 5 doğrusal olmayan Yetenek Kapısı (`CG1`–`CG5`) + Pack-tanımlı `pack_stage`, 25→12 skill konsolidasyonu, `ri` CLI JSON zarfı ve PowerShell 5.1 `--input`/`stdin`, Katman B `prepare-entailment`/`record-entailment` döngüsü ve Faz 2/3 genişleme kancaları. |
| **6** | [`06-data-model-and-provenance.md`](06-data-model-and-provenance.md) | [`json/data-model-schemas.json`](json/data-model-schemas.json) | CSL-JSON, CESA JSONL, Kademeli Kanıt (`L1`/`L2`/`L3`), düz PROV-O `logs/provenance.jsonl` (ops. `prov-jsonld`, çok-biçimli `ri export ai-disclosure`), Faz 1 bellek-içi arama → Faz 2 SQLite+FTS5, Zotero/Obsidian/Pandoc ve 7 adet JSON Schema Draft 2020-12 sözleşmesi (`workspace`, `catalog`, `evidence`, `claims`, `provenance`, `pack`, `state`). |
| **7** | [`07-testing-and-benchmark-strategy.md`](07-testing-and-benchmark-strategy.md) | [`json/evaluation-plan.json`](json/evaluation-plan.json) | Pragmatik aşamalı eval piramidi: Faz 1 `pytest`+VCR L1 + pure-`pytest` deterministik Adversarial Suite (`$0`); Faz 2 Promptfoo semantik L2 + 3-Host Parite + Inspect AI L3 (`pass@3` vs. `pass^3`) ve insan-kalibre hakem ($\kappa \ge 0.80$). |
| **8** | [`08-migration-plan.md`](08-migration-plan.md) | [`json/migration-and-roadmap.json`](json/migration-and-roadmap.json) | `GAP-02` iki-depolu göç planı: Faz 0 `tubitak-2209a-kit` `v0.1.1`/`v0.1-tubitak-2026` LTS hotfix paketi, 21 araç + **25 → 12 konsolide skill** göç haritası, kayıpsız `ri migrate-legacy` sözleşmesi ve geri alma planı. |
| **9** | [`09-risks-debt-and-alternatives.md`](09-risks-debt-and-alternatives.md) | [`json/risks-and-alternatives.json`](json/risks-and-alternatives.json) | Birleşik `GAP-01` Güvenlik/Lisans/KVKK/ÜYZ/API/Windows tehdit ve risk defteri (`R-01`..`R-16`), teknik borç defteri (`TD-01`..`TD-14`) ve teknik karşı-kanıtlarla reddedilen 4 alternatif mimari (`ALT-01`..`ALT-04`). |
| **10** | [`10-prioritized-roadmap.md`](10-prioritized-roadmap.md) | [`json/migration-and-roadmap.json`](json/migration-and-roadmap.json) | Yalın 5 aşamalı yol haritası: Faz 0 (2–3 gün) → Faz 1 Yalın MVP `v1.0.0` (2–3 hafta) → Faz 2A (`v1.1.0`) → Faz 2B (`v1.2.0`) → koşullu Faz 3 (`v2.0.0`), çıkış ölçütleri ve 10 açık non-goal. |
| **ADR** | [`adrs.md`](adrs.md) | [`json/adrs.json`](json/adrs.json) | Tüm 14 v2.0 Mimari Karar Kaydı (`ADR-001`..`ADR-014`): bağlam, karar, reddedilen alternatifler, sonuçlar ve geri dönüş tetikleyicileri. |
| **Kaynakça** | [`references.md`](references.md) | [`json/references.json`](json/references.json) | Tüm 5 Faz 1 raporundan tekilleştirilmiş **127** birincil kaynak, doğrulama etiketleri (`CONFIRMED`/`CORRECTED`/`UNVERIFIABLE`) ve verifier düzeltme notları. |
| **Manifest** | [`README.md`](README.md) *(bu dosya)* | [`json/manifest.json`](json/manifest.json) | Programatik v2.0 paket indeksi: tüm 22 teslimat dosyasının kesin `bytes`, `lines` ve `sha256` özeti, `1..10` teslimat haritası ve `ADR-001`..`ADR-014` listesi. |

---

## 4. Bağlayıcı 14 Mimari Karar Kaydı Özeti (`ADR-001`..`ADR-014` — v2.0)

Ayrıntılı bağlam, reddedilen alternatifler ve geri dönüş tetikleyicileri için [`adrs.md`](adrs.md) ve [`json/adrs.json`](json/adrs.json) dosyalarına bakınız:

| ADR ID | v2.0 Karar Özeti |
| :--- | :--- |
| **`ADR-001`** | İki Katmanlı Hibrit Orkestrasyon (Katman 1 sıfır-LLM Python çekirdek + Katman 2 Host ajanlar; Faz 1'de LangGraph/CrewAI/MAF yok) & 5 Doğrusal Olmayan Çekirdek Yetenek Kapısı (`CG1`–`CG5`). |
| **`ADR-002`** | İki-Depolu Ayrım (`tubitak-2209a-kit` `v0.1.1`/`v0.1-tubitak-2026` LTS vs. yeni bağımsız `research-intel` `src/research_intel/`, CLI `ri`) & Temiz Kullanıcı Çalışma Alanları (`ri init --pack`). |
| **`ADR-003`** | Bildirimci Domain Pack Mimarisi (`packs/<id>/`, `tubitak-2209a` Pack #1; Pack-tanımlı iş akışları) & Dil-Parametreli Çekirdek (`workspace.json:locale = "tr" \| "en"`). |
| **`ADR-004`** | Kanonik `AGENTS.md` (≤ 200 satır, ≤ 16 KB) + İnce `CLAUDE.md` (`@AGENTS.md`), Global-Varsayılan Skill Kurulumu (`ri install-skills --global`, ops. `--local`) & Motor CI Fiziksel Aynası (Sıfır Symlink). |
| **`ADR-005`** | 12 Birleştirilmiş Odaklı Yaşam Döngüsü Skill'i (9 Çekirdek + 3 `tubitak-2209a-*`, `references/*.md` kademeli yükleme), 1-Düzey Düz Materyalizasyon & Sıkı 5-Alan Frontmatter Kesişimi. |
| **`ADR-006`** | Faz 1–2 %100 CLI-First (`uv run ri <cmd> --json`, PowerShell 5.1 `--input`/`stdin`); Koşullu Faz 3 İnce MCP `2026-07-28` (3–5 araç + MCP Apps `ui://`); A2A `v1.0.0` Kalıcı Red. |
| **`ADR-007`** | Faz 2 Opsiyonel 3-Hedefli Rol Derleyicisi (`specs/roles/*.yaml` → `.claude/agents/*.md`, `.agents/agents/*.md`, `.codex/agents/*.toml`; `CI-G7` Faz 2 kapısı). |
| **`ADR-008`** | Yalın Dosya-Öncelikli Kanonik Depo (CSL-JSON + CESA JSONL + düz PROV-O `provenance.jsonl`) + Faz 1 Bellek-İçi TR Arama (`<5 ms`) → Faz 2 SQLite+FTS5 (`>500`) → Opt-In `sqlite-vec` (`>2.000`). |
| **`ADR-009`** | İki Katmanlı Doğrulama & Kademeli Kanıt (`RETRACTED_BLOCKED`/`UNVERIFIED_BLOCKED` Fail-Closed çıkış 4 + `L1_FULLTEXT_SPAN`/`L2_ABSTRACT_ONLY`/`L3_METADATA_CITED` + Katman B İzole Host Entailment). |
| **`ADR-010`** | Zero-Key Day-1 Keşif (Faz 1: Crossref/Europe PMC/arXiv/Offline Retraction Watch + ops. OpenAlex anahtar hijyeni) & Faz 2 TR Ekosistemi (TR Dizin hız limitli, DergiPark OAI-PMH, YÖK Tez kesin HITL) + S2. |
| **`ADR-011`** | MIT-Temiz Python `>=3.11` (3.14 Uyumlu) Ayrıştırma (Faz 1: JATS → `pypdfium2`+`pdfplumber`; Faz 2 `--extra parse`: Docling ONNX `<3.14` yalnız extra'da; `PyMuPDF` & `MinerU` Kalıcı Dışlı). |
| **`ADR-012`** | Çift Akışlı Gizlilik/Denetim Ayrımı (Git-İzlenen Arındırılmış Düz PROV-O `logs/provenance.jsonl` + Çok-Biçimli `ri export ai-disclosure` & ops. `prov-jsonld` vs. Git-Dışı `.research/{cache,entailment,traces,tmp}/`). |
| **`ADR-013`** | Pragmatik Aşamalı Eval Piramidi (Faz 1: `pytest`+VCR L1 + pure-`pytest` Deterministik Adversarial; Faz 2: Promptfoo Semantik L2 + 3-Host Parite + Inspect AI L3 `pass@3`/`pass^3`). |
| **`ADR-014`** | Kontrollü Aşamalı Evrim: Faz 0 LTS Hotfix (`2-3 gün`) → Faz 1 Yalın Çekirdek MVP (`research-intel`, `2-3 hafta`) + `ri migrate-legacy` → Faz 2 → Koşullu Faz 3. |

---

## 5. Doğrulanmış Temel Kısıtlar ve Kalite Güvencesi

- **Bağımsız Doğrulama Tabanı:** Faz 1 doğrulama denetimi (`05-verification-audit`: 47 atomik iddia, **41 `CONFIRMED`**, **5 `CORRECTED`** [`EXT-03` Unpaywall snapshot emekliliği, `EXT-05` MinerU non-OSI ticari lisans, `EXT-06` Retraction Watch GitLab LICENSE nüansı, `AGY-07` Antigravity `skills.json` wildcard çelişkisi, `AGY-08` SDK atıfı], **1 `UNVERIFIABLE`** [`EXT-22` dışlandı], **0 `REFUTED`**) ve 3 ağırlaştırılmış depo hatası (`BUG-01`, `BUG-02`, `BUG-07`) tüm 23 dosyada korunmuştur.
- **3-Platform Paritesi (`CI-G1`..`CI-G8`):** Sıfır Git symlink; 12 odaklı düz skill (`9 Core + 3 Pack #1`, `references/*.md`, 5 güvenli frontmatter alanı, `<=500 satır / <=24 KB`); global-varsayılan `~/.agents/skills/` + `~/.claude/skills/` (+ ops. `--local`); `CI-G7` Faz 2'de etkinleşir; çalışma alanı kapıları (`CG1`–`CG5`) ile CI kapıları (`CI-G1`–`CI-G8`) kesin olarak ayrılmıştır.
- **MIT-Temiz & Python 3.14 Uyumlu Çekirdek:** `requires-python = ">=3.11"`; çekirdekte yalnız OSI-izinli paketler (`pypdfium2`, `pdfplumber`, `pydantic>=2`, `httpx`, stdlib); `PyMuPDF` (AGPL-3.0) ve `MinerU` (non-OSI ticari koşullu lisans) kalıcı dışlıdır.
- **Sıfır Kod Değişikliği:** Mevcut 150 izlenen depo dosyasında sıfır değişiklik vardır.

---

## 6. Makine-Okunur `v2.0.0` JSON Çıktılarını Tüketme Rehberi

`docs/architecture/json/` altındaki 10 dosya BOM'suz UTF-8, saf LF, `schema_version: "2.0.0"` ve İngilizce `snake_case` anahtar sözleşmesiyle üretilmiştir:

1. **Giriş & Bütünlük — [`json/manifest.json`](json/manifest.json):** Tüm 22 teslimat dosyasının kesin `bytes`, `lines`, `sha256` özetini, `1..10` teslimat haritasını ve `ADR-001`..`ADR-014` dizinini barındırır.
2. **Mimari & Karar Sözleşmesi — [`json/target-architecture.json`](json/target-architecture.json) & [`json/adrs.json`](json/adrs.json):** İki-depolu yapı, 5 Yetenek Kapısı, 12 skill, Kademeli Kanıt ve 14 bağlayıcı ADR.
3. **Veri Şemaları — [`json/data-model-schemas.json`](json/data-model-schemas.json):** 7 adet JSON Schema Draft 2020-12 sözleşmesi (`workspace`, `catalog`, `evidence`, `claims`, `provenance`, `pack`, `state`).
4. **Uygulama & Kalite Planları — [`json/current-state-audit.json`](json/current-state-audit.json), [`json/migration-and-roadmap.json`](json/migration-and-roadmap.json), [`json/evaluation-plan.json`](json/evaluation-plan.json), [`json/risks-and-alternatives.json`](json/risks-and-alternatives.json):** Faz 0 hotfix, 25→12 skill göçü, Faz 1–3 yol haritası, eval piramidi ve risk/borç kayıtları.
5. **Kanıt & Kaynak Denetimi — [`json/tech-comparisons.json`](json/tech-comparisons.json) & [`json/references.json`](json/references.json):** 127 tekilleştirilmiş birincil kaynak ve teknoloji puanları.

### Hızlı Bütünlük Doğrulama Komutu (Windows / macOS / Linux)

```powershell
.venv\Scripts\python.exe -B -c "import hashlib, json, pathlib; root = pathlib.Path('docs/architecture'); m = json.loads((root / 'json/manifest.json').read_text(encoding='utf-8')); [(_ := json.loads(p.read_text(encoding='utf-8'))) for p in (root / 'json').glob('*.json')]; assert all(hashlib.sha256((root / f['path']).read_bytes()).hexdigest() == f['sha256'] for f in m['files']); print(f'OK v{m[\"architecture_version\"]}: {len(m[\"files\"])} dosya + manifest dogrulandi.')"
```
