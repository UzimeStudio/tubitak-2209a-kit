# 10 — Önceliklendirilmiş Yol Haritası, Kilometre Taşları ve Çıkış Ölçütleri

> **Belge Kimliği:** Deliverable 10 · **Mimari Sözleşme:** v2.0 · **İlgili Belgeler:** [`01-current-state-analysis.md`](01-current-state-analysis.md), [`03-target-architecture.md`](03-target-architecture.md), [`07-testing-and-benchmark-strategy.md`](07-testing-and-benchmark-strategy.md), [`08-migration-plan.md`](08-migration-plan.md), [`adrs.md`](adrs.md)  
> **Makine-Okunur Eşlenik:** [`json/migration-and-roadmap.json`](json/migration-and-roadmap.json)  
> **Ölçek ve Efor Varsayımı (`[VARSAYIM]`):** Tek geliştirici / küçük çekirdek ekip + yapay zekâ kodlama ajanları; ilk 3–6 ay hedef kullanıcı kitlesi depo sahibi + akademisyenler ve TÜBİTAK 2209-A öğrencileri (**Windows 11 CPU-öncelikli** + macOS/Linux). Efor sınıfları (`S`: 2–3 gün, `M`: 2–4 hafta) öngörüdür; her fazın tamamlanma ölçütü takvim değil, **doğrulanabilir çıkış kapılarıdır (exit criteria)**.

---

## 1. Önceliklendirme İlkeleri ve Yalın Kritik Yol (v2.0)

`[DEĞERLENDİRME]` v2.0 yol haritası, erken aşırı mühendisliği (Docling/ONNX, SQLite/FTS5, 3-hedefli rol derleyici, Promptfoo/Inspect AI ve MCP'nin Faz 1'e yığılmasını) bilinçli olarak kesip beş net mühendislik önceliğine odaklanır:
1. **Önce Güvenlik, Bilimsel Doğruluk ve LTS Dondurma (Faz 0 — 2–3 gün):** Sessiz DOI kaçıran (`BUG-01`), API anahtarı sızdıran (`BUG-02`) ve yanlış bölüm eşleyen (`BUG-07`) hatalar ile kritik hijyen kusurları mevcut `tubitak-2209a-kit` reposunda kapatılır ve `v0.1-tubitak-2026` LTS dondurulur (`ADR-014`).
2. **Yeni Bağımsız Depoda Yalın Çekirdek MVP (Faz 1 — 2–3 hafta):** Yeni temiz `research-intel` deposunda (`src/research_intel/`, CLI `ri`, `requires-python = ">=3.11"`) yalnız kanıtlanmış çekirdek yetenekler kurulur: PowerShell 5.1 güvenli `--input`/`stdin` CLI, küresel-varsayılan 12 konsolide skill, 5 doğrusal olmayan Çekirdek Yetenek Kapısı (`CG1`..`CG5`), dil-parametrik çekirdek (`locale: "tr" | "en"`), `packs/tubitak-2209a/` (Pack #1), Zero-Key Day-1 keşif + Retraction/VoR + Katmanlı Kanıt (`L1`/`L2`/`L3`), JATS+`pypdfium2`+`pdfplumber`, bellek-içi TR katlamalı arama, düz PROV-O provenance, Katman B entailment, `ri migrate-legacy` ve saf-`pytest` L1 + deterministik Adversarial paketi (`ADR-001`..`ADR-014`).
3. **Çoklu Alan Paketleri, Türkiye Ekosistemi ve İsteğe Bağlı Motor Genişletmeleri (Faz 2A — `v1.1.0`):** `tubitak-2209a` gerçek kullanımda doğrulandıktan sonra yeni Domain Pack'ler (`literature-review`, `journal-article`, `thesis`, `grant-proposal`), TR Ekosistemi bağlayıcıları (`TR Dizin`, `DergiPark`, `YÖK Tez` HITL), Semantic Scholar + Zotero/Obsidian/Pandoc interop, opsiyonel `--extra parse` IBM Docling ONNX (`<3.14` wheel kısıtı yalnız bu eklentide), `>500` kaynak için `.research/index.db` SQLite+FTS5, opsiyonel 3-hedefli rol derleyici (`ADR-007`, `CI-G7`) ve Agent Plugins v1.0.0 + `.claude-plugin/` eklenir.
4. **Semantik Değerlendirme, 3-Host Parite ve Opt-In Semantik Arama (Faz 2B — `v1.2.0`):** Promptfoo semantik L2, Claude Code / Codex / Antigravity 3-Host Parite Protokolü, Inspect AI L3 (`pass@3` vs `pass^3`) ve yalnızca `>2.000` belge / TR↔EN erişim boşluğu eşiğinde açılan opt-in `--extra semantic` (`sqlite-vec`) devreye alınır.
5. **Tetikleyici Kapılı Koşullu Genişleme (Faz 3 — `v2.0.0`, Koşullu):** İnce MCP `2026-07-28` sarmalayıcısı (`src/research_intel/mcp_server.py`, 3–5 kaba-taneli araç), opsiyonel MCP Apps `ui://` ve opsiyonel headless batch (`PydanticAI` + `Prefect 3.0`) yalnızca somut talep tetikleyicisi oluşursa geliştirilir. A2A `v1.0.0` kalıcı olarak reddedilmiştir (`ADR-001`, `ADR-006`).

```mermaid
flowchart LR
    M0["Faz 0: Hotfix ve LTS (tubitak-2209a-kit v0.1.1, 2-3 gun) [S]"] --> M1["Faz 1: Yeni research-intel Yalin Cekirdek MVP (v1.0.0, 2-3 hafta) [M]"]
    M1 --> M2A["Faz 2A: Coklu Pack + TR Ekosistem + Interop + Docling/FTS5/Rol/Plugin (v1.1.0) [M]"]
    M1 --> M2B["Faz 2B: Promptfoo L2 + 3-Host Parite + Inspect AI L3 + sqlite-vec (v1.2.0) [M]"]
    M2A --> M3["Faz 3 (Kosullu): Ince MCP 2026-07-28 + MCP Apps + Headless Batch (v2.0.0) [M]"]
    M2B --> M3
```

---

## 2. Faz ve Kilometre Taşı Planı

### Faz 0 — Acil Hata Düzeltme, Kritik Hijyen ve LTS Dondurma (`tubitak-2209a-kit` `v0.1.1`)
- **Depo:** `tubitak-2209a-kit` · **Efor / Tahmini Süre:** `S` (2–3 gün) · **Bağımlılık:** Yok (hemen başlar) · **İlgili ADR:** `ADR-014`
- **Hedef:** Aktif 2026 TÜBİTAK 2209-A kullanıcılarını doğrulanmış yüksek/orta öncelikli hatalardan korumak ve güvenilir `v0.1-tubitak-2026` LTS dalını dondurmak.
- **Somut Teslimatlar:**
  1. `BUG-01` (`check_application.py:236-240` `_doi_check` TÜBİTAK + APA tam düzeltme + pozitif testler).
  2. `BUG-02` (`verify_source.py` OpenAlex header/redaction — disk cache + `stderr` + anahtarsız cache anahtarı + sızıntı testleri).
  3. `BUG-07` (`check_consistency.py` sondaki nokta normalize + anlamsal bölüm rol eşleme + yanlış-pozitif regresyon testleri).
  4. `BUG-03`..`BUG-06` (`doi_resolves` ağ vs 404 ayrımı, `md2docx` kurum takma adı, `Başlık` marka yasağı, `init_project --set-json` tip koruması).
  5. Kritik hijyen + `BUG-08`..`BUG-12` (`academic-research/SKILL.md:32` ham `curl` kaldırma, `docx_to_pdf.ps1` `uv` kaldırma & CRLF + Word COM `timeout=120`, `check_writing` çağrı-zamanı yol, `sample_report` temp PNG temizliği + `test_sample_report.py`, `.gitattributes` EOL normalizasyonu, `md2docx` çift `reconfigure`, `bibkit` APA koruması, 3 yönlü bölüm numaralama ve doküman tutarlılık düzeltmeleri).
- **Sert Çıkış Ölçütleri (Exit Criteria):**
  - 3-OS CI matrisinde `pytest` %100 geçer (Linux 0 skip; Windows'ta yalnız LibreOffice yokken 1 skip) + `BUG-01..07` ve `sample_report` için ≥10 yeni regresyon testi.
  - `OPENALEX_API_KEY` disk önbelleği ve `stderr` sızıntı taraması: **0 eşleşme**.
  - `ruff check .` = 0, `tools/sync_skills.py --check` = 0, EOL drift = 0.
  - `v0.1.1` etiketi ve `v0.1-tubitak-2026` LTS dalı yayımlanmış.

---

### Faz 1 — Yalın Çekirdek MVP (`research-intel` `v1.0.0`)
- **Depo:** Yeni temiz bağımsız depo `research-intel` · **Efor / Tahmini Süre:** `M` (2–3 hafta) · **Bağımlılık:** Faz 0 · **İlgili ADR'ler:** `ADR-001`..`ADR-006`, `ADR-008`..`ADR-014`
- **Hedef:** Sıfır aşırı mühendislikle uçtan uca çalışan **Academic & Evidence-Based Research Intelligence Operating System** (`keşif → doğrulama → kanıt/analiz → yazım`, `tubitak-2209a` Pack #1) üretim sürümünü (`v1.0.0`) yayımlamak.
- **Somut Teslimatlar:**
  1. **Paket, CLI ve Dil-Parametrik Çekirdek (`ADR-002`, `ADR-003`, `ADR-011`):**
     - Kurulabilir `src/research_intel/` paketi, `ri` CLI (`uv run ri <cmd> --json`), **`requires-python = ">=3.11"`** (Python 3.14 tam uyumlu!), MIT-temiz çekirdek bağımlılıkları (`pydantic>=2`, `httpx`, `pypdfium2`, `pdfplumber`, istatistik/DOCX/çizim kütüphaneleri).
     - Windows PowerShell 5.1 UTF-8 güvenliği: tüm JSON yazma/güncelleme komutlarında `--input <dosya.json>` ve `stdin` desteği.
     - Paylaşımlı `core/text/` modülü (5 kod tekrarı kümesinin tekilleştirilmesi) ve `workspace.json` `locale: "tr" | "en"` ile `rules/writing-tr.json` / `rules/writing-en.json` yükleme.
  2. **Doğrusal Olmayan Çekirdek Yetenek Kapıları ve `packs/tubitak-2209a/` Pack #1 (`ADR-001`, `ADR-003`):**
     - `state/workflow.json` (statik `workspace.json`'dan ayrık): domain-agnostik 5 **Çekirdek Yetenek Kapısı** (`CG1_WORKSPACE_VALID`, `CG2_SOURCES_VERIFIED`, `CG3_EVIDENCE_LINKED`, `CG4_CLAIMS_AUDITED`, `CG5_PACK_VALIDATED`) + aktif pack'in isteğe bağlı `pack_stage` kaydı.
     - `packs/tubitak-2209a/` (`pack.json`: `scoping → discovery → proposal → tybs_check → advisor_review → execution → final_report` aşamaları, `rules/2209a-2026.json`, `validators/`, `templates/` [T07, proposal, TYBS, KVKK], `checklists/`, `prompts/`, 3 TÜBİTAK skill'i, `fixtures/sample_report.py`).
  3. **Küresel-Varsayılan Skill Dağıtımı ve 12 Odaklı Skill (`ADR-004`, `ADR-005`):**
     - **`ri install-skills --global`** (varsayılan: `~/.agents/skills/` + fiziksel ayna `~/.claude/skills/`, sıfır symlink → kullanıcı araştırma depolarında **0 kopya motor skill'i**, yalnız araştırma verisi + `AGENTS.md` + ince `CLAUDE.md` `@AGENTS.md`) + opsiyonel **`ri sync-adapters --local`**.
     - Motor reposu CI kapıları (`CI-G1`..`CI-G6` ve `CI-G8`; `CI-G7` rol derleyici Faz 2'de): `.agents/skills/` kanonik → `.claude/skills/` bayt eşitliği, sıfır symlink, 5 güvenli frontmatter alanı, 1-düzey düz adlar, ≤500 satır / ≤24 KB.
     - **12 Konsolide Odaklı Yaşam Döngüsü Skill'i** (`9` çekirdek: `init-research-workspace`, `design-research-study`, `discover-academic-sources`, `verify-academic-sources`, `extract-paper-evidence`, `synthesize-literature-claims`, `analyze-and-visualize-data`, `write-and-publish-manuscript`, `audit-and-review-research` + `3` Pack #1: `tubitak-2209a-prepare-proposal`, `tubitak-2209a-prepare-final-report`, `tubitak-2209a-sync-call-rules`, her biri `references/*.md` kademeli açılımlı).
  4. **Zero-Key Day-1 Keşif, Retraction/VoR Doğrulama ve Katmanlı Kanıt (`ADR-009`, `ADR-010`):**
     - `ri discover`: API anahtarsız ilk gün çalışabilen Crossref Polite + Europe PMC + arXiv + isteğe bağlı anahtarlı OpenAlex (header auth, anahtarsız cache anahtarı, `BUG-02` kapalı) + ileri/geri snowballing.
     - `ri verify`: Çok-kaynaklı uzlaştırma, **çevrimdışı Retraction Watch CSV** (Crossref/CSI atfıyla) + Crossref `update-to` + `is-preprint-of` VoR çözümleme, **Fail-Closed (`RETRACTED_BLOCKED` ve `UNVERIFIED_BLOCKED` → çıkış 4**; meta-araştırma için `--allow-retracted-as-subject` istisnası) ve şeffaf **Katmanlı Kanıt (`L1_FULLTEXT_SPAN`, `L2_ABSTRACT_ONLY`, `L3_METADATA_CITED`)**.
  5. **MIT-Temiz Ayrıştırma, Yalın Kanonik Depo, Düz PROV-O ve Katman B Entailment (`ADR-008`, `ADR-009`, `ADR-011`, `ADR-012`):**
     - `ri ingest pdf`: JATS XML → `pypdfium2` (Apache-2.0) + `pdfplumber` (MIT) → `SourceSpan` (`page_no`/`bbox`/`charspan`/`sha256`).
     - Git-izlenen kanonik dosyalar: `workspace.json`, `state/workflow.json`, `sources/catalog.json` (CSL-JSON), `knowledge/evidence.jsonl`, `knowledge/claims.jsonl`, **düz PROV-O hizalı `logs/provenance.jsonl`** (zorunlu JSON-LD `@context` yok; opsiyonel `ri export prov-jsonld`; `ri export ai-disclosure --format tubitak-uyz|ieee|elsevier|generic`) + tek yönlü XLSX export.
     - **Bellek-içi Türkçe `İ/i/I/ı` katlamalı arama** (`<5 ms` / `<500` kaynak — sıfır harici veritabanı/indeks kurulumu).
     - Katman B entailment: `ri audit prepare-entailment` (PDF prompt-injection veri/talimat zarfıyla) → izole host alt-ajanı → `ri audit record-entailment` (Katman 1 CLI'da 0 LLM API çağrısı).
  6. **Göç Köprüsü ve Pragmatik Faz 1 Değerlendirme (`ADR-013`, `ADR-014`):**
     - `ri migrate-legacy` (`--dry-run`, `--out`, `--in-place`, `--rollback`, SHA-256 yedek manifesti).
     - **L1 (`<30 sn`, `$0`):** `pytest` + Pydantic v2 + `respx`/VCR sözleşme testleri + taşınan 194 eski test + skill/CI-kapı kontrat testleri.
     - **Saf-`pytest` Deterministik Adversarial Paketi (harici eval çerçevesi yok!):** Uydurma DOI, retracted yayın, preprint→VoR çakışması, sentetik veri sızıntısı, API anahtarı sızıntısı, pack kural ihlali ve PDF prompt-injection zarfı testleri.
- **Sert Çıkış Ölçütleri (`v1.0.0` GA Kapısı):**
  - 3-OS (Windows 11 / macOS / Linux) × Python `3.11`, `3.13` ve **`3.14`** çekirdek CI matrisi: %100 `pass^1`, L1 süresi **<30 sn**, dış ağ çağrısı **0 ($0)**.
  - Taşınan 194 eski test + yeni saf-`pytest` deterministik Adversarial Paketi %100 yeşil: sahte DOI sızıntısı **%0**, retracted sızıntısı **%0**, sentetik veri sızıntısı **%0**, API anahtarı/PII sızıntısı **%0**.
  - 12 skill ve motor aynası `CI-G1..CI-G6`, `CI-G8` ve MIT-temiz lisans kapısından %100 geçer; `ri install-skills --global` sonrasında örnek kullanıcı çalışma alanı reposu **0 kopya motor skill'i** içerir.
  - `ri migrate-legacy` 3 gerçekçi `v0.1` test projesinde 0 veri kaybı ve çalışan `--rollback` ile geçer; PowerShell 5.1 `--input`/`stdin` UTF-8 testleri %100 yeşil.

---

### Faz 2A — Çoklu Alan Paketleri, Türkiye Ekosistemi, Interop ve Opsiyonel Genişletmeler (`v1.1.0`)
- **Efor / Tahmini Süre:** `M` (3–4 hafta) · **Bağımlılık:** Faz 1 (`v1.0.0`) · **İlgili ADR'ler:** `ADR-003`, `ADR-007`, `ADR-008`, `ADR-010`, `ADR-011`
- **Hedef:** Platformu TÜBİTAK 2209-A dışındaki genel akademik iş akışlarına, Türkiye akademik ekosistemine ve büyük/karmaşık belge ölçeklerine açmak.
- **Somut Teslimatlar:**
  1. **Yeni Bildirimci Domain Pack'ler (`ADR-003`):** `packs/literature-review/` (döngüsel PRISMA aşamaları), `packs/journal-article/` (döngüsel IMRaD + revise-and-resubmit, APA 7/IEEE/Vancouver CSL), `packs/thesis/` ve `packs/grant-proposal/`.
  2. **Türkiye Ekosistemi Bağlayıcıları (`ADR-010`):**
     - **TR Dizin:** `search.trdizin.gov.tr/api/defaultSearch/...` için sıkı hız sınırlı (≥2 sn aralık, tek eşzamanlılık, önbellekli, `429`/`403` circuit-breaker) istemci + web CSV/XLS offline içe aktarıcı.
     - **DergiPark:** Dergi bazlı OAI-PMH v2.0 (`oai_dc` → CSL-JSON, 1–3 sn gecikme) + BibTeX/RIS içe aktarıcı (sıfır HTML scraping).
     - **YÖK Ulusal Tez Merkezi:** Sıkı **insan-döngülü (HITL)** arama stratejisi üreteci + yerel `ri ingest thesis` + üniversite kurumsal arşiv OAI-PMH / ULAKBİM Harman.
  3. **Semantic Scholar & Araştırmacı Interop:** Semantic Scholar (`x-api-key` + `paper/batch`), Zotero yerel API (`localhost:23119/api/` — Zotero 7–9 salt-okunur, 10+ onaylı yazma) + Better BibTeX + Obsidian uyumlu Markdown/citekey + **Pandoc `--citeproc` (CSL-JSON)** + `stats.py` sürekli değişken/güç analizi genişletmesi.
  4. **Opsiyonel Ayrıştırma & İndeksleme Genişletmeleri:**
     - **`--extra parse` IBM Docling ONNX (`docling[onnxruntime]`, MIT):** Karmaşık çok-sütunlu/tablolu akademik PDF'ler için (`<3.14` Python wheel kısıtı yalnızca bu opsiyonel eklentiye environment marker/dokümanla sınırlandırılır; core Python 3.14 uyumlu kalır; `ADR-011`). Opsiyonel GROBID (Docker/CRF) adaptörü.
     - **Türetilmiş `.research/index.db` (SQLite+FTS5):** Çalışma alanı **`>500` kaynağa** ulaştığında etkinleşen, Türkçe `İ/i/I/ı` ön-normalizasyonlu, `.gitignore` altındaki tek-komutta yeniden üretilebilir (`ri index rebuild`) BM25 arama indeksi (`ADR-008`).
  5. **Opsiyonel 3-Hedefli Rol Derleyici & Agent Plugins (`ADR-007`, `ADR-004`):**
     - `specs/roles/{verifier,reviewer,reader,scout}.yaml` → `.claude/agents/*.md`, `.agents/agents/*.md`, `.codex/agents/*.toml` (CI kapısı **`CI-G7`** bu fazda etkinleşir).
     - **Agent Plugins v1.0.0** (`plugin.json`) + `.claude-plugin/plugin.json` dağıtım paketi.
- **Sert Çıkış Ölçütleri:**
  - En az 3 yeni domain pack (`literature-review`, `journal-article`, `thesis`) sıfır çekirdek kodu değişikliğiyle `ri pack validate` + E2E testlerinden geçer.
  - TR Dizin circuit-breaker, DergiPark OAI-PMH, YÖK HITL, Semantic Scholar ve Zotero/Pandoc VCR/fixture testleri %100 yeşil.
  - `--extra parse` Windows 11 CPU üzerinde (GPU'suz) 2-sütunlu TR/EN PDF'lerde `SourceSpan` üretir; SQLite+FTS5 `>500` kaynaklı sentetik korpusta `<20 ms` sorgu süresi sağlar; `CI-G7` 3-hedefli rol derleme doğrulaması %100 yeşil.

---

### Faz 2B — Semantik L2 (Promptfoo), 3-Host Parite, L3 (Inspect AI) ve Opt-In `sqlite-vec` (`v1.2.0`)
- **Efor / Tahmini Süre:** `M` (2–3 hafta) · **Bağımlılık:** Faz 1 (`v1.0.0`) · **İlgili ADR'ler:** `ADR-008`, `ADR-013`
- **Hedef:** Deterministik Faz 1 kapılarını semantik LLM değerlendirmesi, 3 ajan platformu arasında ölçülebilir kalite paritesi ve büyük/çok-dilli korpuslarda isteğe bağlı semantik aramayla tamamlamak.
- **Somut Teslimatlar:**
  1. **Promptfoo Semantik L2 Değerlendirme Paketi (`ADR-013`):** Claim overreach, attribution drift ve canlı dolaylı PDF prompt-injection senaryolarını kapsayan haftalık / skill-değişikliği değerlendirme kapısı.
  2. **3-Host Parite Protokolü:** Claude Code, OpenAI Codex ve Google Antigravity üzerinde aynı 5 altın araştırma görevinde uçtan uca kıyaslama.
  3. **Inspect AI L3 Değerlendirme Paketi (`ADR-013`):** DeepResearch Bench (RACE/FACT) & VeriScore/ALCE uyarlamaları, maliyet/token muhasebesi, MAST iz sağlığı tarayıcısı, **`pass@3` vs. `pass^3`**, çapraz-aile ve insan kalibreli ($\kappa \ge 0.80$) LLM-judge.
  4. **Opt-In Semantik Arama (`--extra semantic` — `sqlite-vec`, `ADR-008`):** Yalnızca çalışma alanı **`>2.000` belge** veya ölçülebilir **TR↔EN diller arası erişim boşluğu** eşiğine ulaştığında açılır; varsayılan kuruluma sıfır ağırlık ekler.
- **Sert Çıkış Ölçütleri:**
  - Semantik L2 yakalama oranı **≥%95**; L3 Citation Precision **≥%95**, Citation Recall **≥%90**, Unsupported Claim Rate **≤%2**, Reviewer Catch Rate **≥%85**, **`pass^3 ≥ 0.90`**.
  - **3-Host Parite:** Claude Code, Codex ve Antigravity üzerinde L1 sözleşme uyumu **%100**, görev kalite puanı sapması **≤10 puan**.

---

### Faz 3 — Koşullu İnce MCP `2026-07-28`, MCP Apps ve Headless Batch (`v2.0.0` — Tetikleyici Kapılı)
- **Efor / Tahmini Süre:** `M` (4–6 hafta) · **Bağımlılık:** Faz 2 + **Açık Tetikleyici Doğrulaması** · **İlgili ADR'ler:** `ADR-001`, `ADR-006`
- **Koşullu Başlatma Tetikleyicileri (Biri kanıtlanmadan Faz 3'e GEÇİLMEZ):**
  1. Kabuksuz (no-shell) istemcilerden (Claude Desktop / ChatGPT Web / uzak tarayıcı istemcisi) somut kullanıcı talebi.
  2. Uzak OAuth 2.1 SaaS bilgi servisi veya Antigravity etkileşimli **MCP Apps (`ui://`)** görünümü ihtiyacı.
  3. Gece boyu otonom CI/batch literatür izleme veya toplu değerlendirme yürütme gereksinimi.
- **Somut Teslimatlar (Tetiklenirse):**
  1. **İnce Dual-Surface MCP `2026-07-28` Sunucusu (`src/research_intel/mcp_server.py`):** Aynı `src/research_intel/core/` çekirdeğini saran **3–5 kaba-taneli araç** (`discover_sources`, `verify_catalog`, `query_evidence`, `audit_manuscript`, `export_artifact`), durumsuz `_meta`, `server/discover`, `Roots`/`Sampling`/`Logging` kullanmaz; uzak kullanımda Streamable HTTP + OAuth 2.1, yerel stdio kullanımda açık güven-alanı uyarısı (`ADR-006`).
  2. **Opsiyonel MCP Apps (`ui://`):** Kanıt/doğrulama tablosu ve kapı durumu için etkileşimli görsel bileşen.
  3. **Opsiyonel Headless Batch Kabuğu:** `PydanticAI` + `Prefect 3.0` (yalnızca CI/batch yürütmeler için; etkileşimli host oturumlarında çifte orkestrasyon yasağı kalıcıdır — `ADR-001`).
- **Sert Çıkış Ölçütleri:**
  - MCP araçları ile CLI komutları birebir aynı çekirdek fonksiyonları çağırır (0 iş mantığı tekrarı) ve birebir aynı Pydantic v2 JSON şemalarını döner.
  - Güvenlik taraması: `mcp_server.py` dosya sistemi erişimi aktif `workspace_root` ile sınırlıdır (path traversal testi %100 geçer).

---

## 3. Açık Kapsam Dışı Öğeler (Explicit Non-Goals)

`[DEĞERLENDİRME]` Kapsam şişmesini, tek-geliştirici/küçük-ekip bakım yükünü ve bilimsel/hukuki riskleri engellemek için aşağıdaki öğeler bilinçli olarak **kapsam dışı** tutulmuştur:

| Kapsam Dışı Öğe | Geçerli Fazlar | Mühendislik / Etik Gerekçesi ve İlgili ADR |
| :--- | :---: | :--- |
| **Çekirdekte Doğrusal 2209-A İş Akışı Aşamaları (sabit danışman-onayı aşaması vb.) veya Yalnız Türkçe Sabit Kodlama** | Tüm Fazlar (Kalıcı Yasak) | Çekirdek doğrusal olmayan 5 Yetenek Kapısı (`CG1..CG5`) ve `locale: "tr" \| "en"` ile genel kalır; alan iş akışları `pack.json` içinde tanımlanır (`ADR-001`, `ADR-003`). |
| **Faz 1 Çekirdeğine Ağır Bağımlılık/Çerçeve Yığma (Docling/ONNX, SQLite+FTS5, `sqlite-vec`, Promptfoo, Inspect AI, Rol Derleyici, MCP)** | Faz 1 (Faz 2/3'e Erteli) | 2–3 haftalık yalın MVP hızını, Python 3.14 çekirdek uyumluluğunu ve `$0` hızlı L1 CI döngüsünü korur (`ADR-007`, `ADR-008`, `ADR-011`, `ADR-013`). |
| **Web UI / SaaS Paneli / Harici Veritabanı Sunucusu** | Faz 0–2 | Yerel-öncelikli, Git-sürümlü Markdown + JSON/JSONL + CLI iş akışı en düşük sürtünmeyi ve tam denetlenebilirliği sağlar (`ADR-002`, `ADR-008`). |
| **Harici Ağır Orkestrasyon Çerçeveleri (`LangGraph`, `CrewAI`, `AutoGen/AG2`, `MAF`, `OpenAI Agents SDK`, `Temporal`)** | Faz 0–2 (ve çoğu kalıcı) | Etkileşimli host oturumunda "çifte orkestrasyon" anti-pattern'i, çift API anahtarı, token patlaması ve host sandbox kırılması yaratır (`ADR-001`). |
| **Katman 1 Python CLI İçinde LLM API Çağrısı** | Tüm Fazlar (Etkileşimli Kipte Kalıcı) | L1 determinizmini, `$0` test maliyetini ve tek-oturum kimlik modelini korur; Katman B entailment ev sahibi ajanın izole alt-ajanıyla yürütülür (`ADR-009`). |
| **A2A `v1.0.0` Protokolü Entegrasyonu** | Tüm Fazlar (Kalıcı Ret) | Kurumlar-arası uzak opak ajan ağı içindir; yerel dosya tabanlı araştırma işletim sistemi için açıkça YAGNI/overkill'dir (`ADR-006`). |
| **YÖK Tez Merkezi Scraping, DergiPark HTML Kazıma veya CAPTCHA/Oturum Atlama** | Tüm Fazlar (Kalıcı Yasak) | Hukuki, etik ve teknik kırılganlık (WAF/CAPTCHA/KVKK/telif); YÖK Tez sıkı HITL içe aktarım, DergiPark ise OpenAlex/Crossref/TR Dizin + OAI-PMH ile yönetilir (`ADR-010`). |
| **`PyMuPDF` (`AGPL-3.0`) ve `MinerU` (Ticari Maddeli Özel Lisans) Çekirdek Bağımlılığı** | Tüm Fazlar (Kalıcı — Çekirdek) | MIT çekirdek lisans hijyenini bozar; yerine MIT/Apache-2.0 (`pypdfium2`, `pdfplumber`, Faz 2 opsiyonel `docling[onnxruntime]`) kullanılır (`ADR-011` / `EXT-05`). |
| **Git Symlink Tabanlı Skill Paylaşımı, Kullanıcı Reposuna Zorunlu Motor Skill Kopyalama ve Host-Özel `SKILL.md` Makroları (`allowed-tools`, `context: fork`, `` !`cmd` ``)** | Tüm Fazlar (Kalıcı Yasak) | Windows klonlarını, kullanıcı repo hijyenini ve 3-host taşınabilirliğini kırar (`ADR-004`, `ADR-005`). |
| **Otomatik TYBS / BİDEB / Dergi Portalı Gönderimi veya Danışman/Etik Onayı Verme** | Tüm Fazlar (Kalıcı Yasak) | Bilimsel sorumluluk ve başvuru taahhüdü tamamen ekibe ve akademik danışmana aittir; araç yalnızca taslak ve denetim kanıtı üretir (`CLAUDE.md` İlke 11, `ADR-012`). |
