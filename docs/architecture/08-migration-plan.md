# 08 — Göç Planı, Faz 0 Acil Düzeltmeleri ve Geriye Uyumluluk Stratejisi (`GAP-02`)

> **Belge Kimliği:** Deliverable 8 · **Mimari Sözleşme:** v2.0 · **İlgili ADR'ler:** `ADR-014` (İki-Depolu Ayrım & `ri migrate-legacy`), `ADR-001` (Yetenek Kapıları), `ADR-002` (Motor–Çalışma Alanı Ayrımı), `ADR-003` (Domain Pack & Dil Parametrizasyonu), `ADR-004` (Küresel-Varsayılan Skill Dağıtımı + Ayna), `ADR-005` (12 Odaklı Skill + `references/*.md` + 5-Alan Frontmatter), `ADR-008` (CSL-JSON/Yalın JSONL), `ADR-009` (Katmanlı Kanıt & Fail-Closed), `ADR-011` (`requires-python >=3.11` & MIT-Temiz Ayrıştırma), `ADR-012` (Düz PROV-O Provenance)  
> **Makine-Okunur Eşlenik:** [`json/migration-and-roadmap.json`](json/migration-and-roadmap.json)  
> **Kapsam:** Mevcut `tubitak-2209a-kit` (`v0.1.0`, commit `034a7a7`) kod tabanının ve etkin kullanıcı çalışma alanlarının, sıfır veri kaybıyla ve 2026 TÜBİTAK 2209-A başvuru sahiplerini kırmadan iki-depolu yeni **Research Intelligence İşletim Sistemi** (`research-intel` deposu, `src/research_intel/`, CLI `ri`, `packs/tubitak-2209a/`) mimarisine kontrollü göçü.

---

## 1. Göç Stratejisi Kararı: İki-Depolu Kontrollü Evrim (`ADR-002`, `ADR-014`)

`[DEĞERLENDİRME]` Üç seçenek değerlendirilmiştir:
1. **Büyük Patlama Yerinde Yeniden Yazım (Big-Bang In-Place Rewrite) — REDDEDİLDİ:** Mevcut `tubitak-2209a-kit` içindeki 194 testlik regresyon mirası, `rules/2209a-2026.json` madde eşlemesi ve T07 `docxkit` OOXML mühendisliği yeniden icat edilirken kaybolma riski taşır; ayrıca 2026 çağrısı süresince aktif öğrenciler `BUG-01`/`BUG-02`/`BUG-07` ile baş başa kalır.
2. **Yalnız Yerinde Yama (Patch-Only Incremental) — REDDEDİLDİ:** `pyproject.toml:23` (`package = false`), `tools/config.py:22` (`ROOT = parents[1]`), ikili `literature-matrix.xlsx` kanonik deposu, 5 kod tekrarı kümesi ve her kullanıcı projesine 25 motor skill'i kopyalayan yapı yerinde yamalarla çözülemez; çok-alanlı paket mimarisini tıkar.
3. **İki-Depolu Kontrollü Evrim (Faz 0 LTS Dondurma + Yeni Temiz `research-intel` Deposunda Faz 1 Yalın Çekirdek MVP + `ri migrate-legacy`) — KABUL EDİLDİ (`ADR-002`, `ADR-014`):**
   - **`tubitak-2209a-kit` (`v0.1.1` / `v0.1-tubitak-2026` LTS, 2–3 gün):** Kritik doğruluk, güvenlik ve hijyen hataları (`BUG-01..07` + `academic-research:32` ham `curl`, `docx_to_pdf.ps1` CRLF/timeout/`uv`, `BUG-08..12` + regresyon testleri) kapatılıp güvenilir bir LTS dalı olarak dondurulur. Aktif 2026 başvuru sahipleri sıfır kırılmayla çalışmaya devam eder.
   - **Yeni Bağımsız `research-intel` Deposu (`v1.0.0`, 2–3 hafta):** Eski çalışma alanı kalıntıları taşınmadan sıfırdan temiz `src/research_intel/` paketi, `ri` CLI, `packs/tubitak-2209a/` (Pack #1) ve 12 konsolide yaşam döngüsü skill'i kurulur; mevcut 194 testin mirası temiz sınırlarla yeni pakete aktarılır.
   - **Kayıpsız Kullanıcı Göç Köprüsü (`ri migrate-legacy`):** Eski `v0.1.x` klasöründeki gerçek öğrenci projeleri tek komutla (önce `--dry-run` / `--out` yan yana test edilerek) temiz `research-intel` kullanıcı çalışma alanına taşınır.

```mermaid
flowchart LR
    V0["v0.1.0 tubitak-2209a-kit (034a7a7)"] --> P0["Faz 0: Hotfix (v0.1.1 / v0.1-tubitak-2026 LTS, 2-3 gun)"]
    P0 --> LTS["Aktif 2026 2209-A Basvurulari (Sifir Kirilma)"]
    P0 --> P1["Faz 1: Yeni research-intel Reposunda Yalin Cekirdek MVP (v1.0.0, 2-3 hafta)"]
    P1 --> P2A["Faz 2A: Coklu Pack + TR Ekosistem + Interop + Docling/FTS5/Rol/Plugin (v1.1.0)"]
    P1 --> P2B["Faz 2B: Promptfoo L2 + 3-Host Parite + Inspect AI L3 + sqlite-vec (v1.2.0)"]
    P2A --> P3["Faz 3 (Kosullu): Ince MCP 2026-07-28 + MCP Apps + Headless Batch (v2.0.0)"]
    P2B --> P3
```

---

## 2. Faz 0: Acil Hata Düzeltme, Hijyen ve LTS Dondurma (`tubitak-2209a-kit` `v0.1.1`)

`[DOĞRULANMIŞ BULGU]` Faz 1 teknik denetimi ve bağımsız doğrulaması (`01-current-state-analysis.md` Bölüm 4.2), mevcut repoda **hemen kapatılması gereken 3 yüksek öncelikli ve 4 orta öncelikli kusur** ile kritik çapraz-OS hijyen sorunları tespit etmiştir. Yeni `research-intel` deposuna geçmeden önce bu düzeltmeler 2–3 gün içinde `tubitak-2209a-kit` `v0.1` hattına uygulanır ve `v0.1-tubitak-2026` kararlı LTS dalı dondurulur.

### 2.1 Önceliklendirilmiş Hotfix Tablosu

| Öncelik | ID | Hedef Dosya ve Satır | Somut Mühendislik Düzeltmesi | Zorunlu Regresyon Testi |
| :---: | :---: | :--- | :--- | :--- |
| **P0** | **`BUG-01`** | `tools/check_application.py:218-241` | `_doi_check()` fonksiyonunu parantezli APA `({year}` bölmekten kurtar: her `references.json` kaydını `(fold(cite_key_name), str(year))` veya başlık çekirdeğiyle `entries` satırlarına eşleştir (hem TÜBİTAK `Soyad, A. 2020.` hem APA `Soyad, A. (2020).` biçimlerinde); eşleşen satırda `rec["doi"].lower()` yoksa hata üret. | `tests/test_check_application.py`: TÜBİTAK ve APA biçimli iki **pozitif test** (DOI varken geçer, DOI silinince `"DOI'li kaynakta DOI yok"` hatası verir). |
| **P0** | **`BUG-02`** | `tools/verify_source.py:110-142, 192-203` | (1) `OPENALEX_API_KEY` değerini URL query string yerine `Authorization: Bearer <key>` HTTP başlığında gönder (ve URL kaydedilmeden/loglanmadan önce `api_key` parametresini temizleyen `_sanitize_url()` kullan); (2) cache hash'ini (`satır 114`) her zaman anahtarsız kanonik URL'den hesapla; (3) satır `137` ve `140` `stderr` uyarılarında daima sanitize edilmiş URL bas. | `tests/test_regressions_core.py`: `OPENALEX_API_KEY=secret-test-key` ortam değişkeniyle cache dosyasında VE `capsys.err` çıktısında gizli anahtarın **sıfır kez** geçtiğini ve anahtar değişince aynı cache anahtarının üretildiğini doğrulayan 2 test. |
| **P0** | **`BUG-07`** | `tools/check_consistency.py:50-53, 185-195` | `_section_key()` içindeki sondaki noktayı normalize et (`rstrip(".")`) VE `proposal.md` ↔ `tybs-application.md` karşılaştırmasını ham bölüm numarası yerine **anlamsal bölüm rol haritası** (`Özet↔Özet`, `1.1/1.2/2.↔1.1`, `3.↔1.2`, `4.↔2.`, `5.1↔3.1`, `5.3↔3.2`, `5.4↔3.3`, `7.↔4.`) üzerinden yürüt. | `tests/test_check_consistency.py`: gerçek `proposal.md` ve `tybs-application.md` yapılarıyla (a) `2. Literatür`↔`2. Yöntem` yanlış-pozitif üretmediğini, (b) `4. Yöntem`↔`2. Yöntem` ve `5.1`↔`3.1` sayı farkının yakalandığını doğrulayan testler. |
| **P1** | **`BUG-03`** | `tools/verify_source.py:256-261, 312-316` | `_get()` ağ/timeout/5xx hatası ile kesin `404` sonucunu ayır (`_FetchResult` veya sentinel). `doi_resolves()` yalnızca gerçek `404` / `responseCode != 1` durumunda `False` dönsün; ağ/timeout hatasında `None` döndürüp `CONFLICT` yerine uyarı + `PARTIAL` (doğrulanamadı) korusun. | `tests/test_verify_source.py`: `TimeoutError` sırasında `doi_resolves() is None` ve durumun yanlış `CONFLICT` olmadığını doğrulayan test. |
| **P1** | **`BUG-04`** | `tools/md2docx.py:36, 196` | `from check_report import citations, fold, institution_aliases` ekleyip `cited = citations(text, institution_aliases())` çağır. | `tests/test_md2docx.py`: `checks.institution_aliases = {"TÜİK": "Türkiye İstatistik Kurumu"}` ile `[[KAYNAKCA]]` çıktısının kurum kaynağını içerdiğini doğrulayan test. |
| **P1** | **`BUG-05`** | `tools/check_application.py:132-139` | Marka yasağı tarama kapsamına `Başlık` bölümünü (varsa) açıkça dahil et (`rules/2209a-2026.json:43` ile uyum). | `tests/test_check_application.py`: `## Başlık` içinde yasaklı marka geçtiğinde yakalandığını doğrulayan test. |
| **P1** | **`BUG-06`** | `tools/init_project.py:210-214` | `_value_for()` içinde `from_file=True` (`--set-json`) dalında da `LIST_FIELDS`/`DICT_FIELDS` tip denetimini uygula; tip uyuşmazsa `ConfigError` (çıkış 2) ver ve dosyayı yazma. | `tests/test_regressions_core.py`: `--set-json project.keywords=not_a_list.json` çağrısının çıkış 2 döndüğünü ve `project.json`'ı değiştirmediğini doğrulayan test. |
| **P1/P2** | **Kritik Hijyen + `BUG-08`..`12`** | `academic-research:32`, `docx_to_pdf.ps1:40`, `docx_to_pdf.py:86`, `check_writing.py:31`, `sample_report.py:130`, `md2docx.py:334`, `bibkit.py:159`, `proposal-writing:36-46`, `.gitattributes` | `academic-research/SKILL.md:32` ham `curl` kaldırılsın; `docx_to_pdf.ps1` içindeki `& uv run python` kaldırılıp CRLF'ye alınsın + `docx_to_pdf.py` Word COM `timeout=120` ve tek başlatma eklensin; `WRITING_RULES_FILE` çağrı anında okunsun (`importlib.reload` kaldırılsın); `sample_report` geçici PNG'yi `finally` bloğunda silsin ve pytest'e eklensin (`build` → `check_report`); tüm `.py`/`.md` dosyaları LF'ye normalize edilsin; `md2docx` çift `reconfigure` ve `bibkit.format_entry_apa` koruması eklensin; `proposal-writing:36-46`, `academic-tables:29`, `docx-engineering:37`, `citation-management:3,26`, `academic-audit:37` ve `README.md:12` doküman uyumsuzlukları düzeltilsin. | `tests/test_sample_report.py` (yeni: `broken=False` → 0 sorun, `broken=True` → >0 sorun); `tests/test_check_writing.py` `reload` kaldırılarak geçmeli; EOL doğrulama kontrolü. |

### 2.2 Faz 0 Çıkış Kapısı (2–3 Gün)
- Tüm yeni regresyon testleriyle `pytest` %100 yeşil (Windows'ta yalnızca LibreOffice testi atlanabilir; Linux CI'da 0 skip).
- `OPENALEX_API_KEY` disk önbelleği ve `stderr` sızıntı taraması = 0 eşleşme.
- `ruff check .` = 0, `tools/sync_skills.py --check` = 0, EOL kontrolü `.gitattributes` ile %100 uyumlu.
- `v0.1.1` sürümü etiketlenip `v0.1-tubitak-2026` LTS dalı dondurulur.

---

## 3. Varlık Bazlı Göç Haritası: `tubitak-2209a-kit` → Yeni `research-intel` Deposu

Aşağıdaki tablolar, mevcut repodaki **tüm 21 aracı, 25 skill'i ve destek varlıklarını** yeni bağımsız `research-intel` motor deposu (`src/research_intel/`, `packs/tubitak-2209a/`, `.agents/skills/`) ile temiz kullanıcı çalışma alanı (`my-research-project/`) yollarına birebir eşler (`ADR-002`..`ADR-005`, `ADR-008`..`ADR-012`).

### 3.1 `tools/` (21 Dosya) → `src/research_intel/` & `packs/tubitak-2209a/`

| Mevcut Yol (`v0.1`) | Karar | Hedef Konum (`research-intel` `v1.0`) | Hedef CLI / API Yüzeyi | Göç Notları & ADR |
| :--- | :--- | :--- | :--- | :--- |
| `tools/config.py` | `REFACTOR_TO_CORE` | `src/research_intel/core/workspace.py` + `schemas/workspace.py` | `ri config show --json`, `ri doctor --json` | `ROOT=parents[1]` ve `2209a-*.json` glob'u kaldırılır; Pydantic v2 `WorkspaceConfig` (`locale: "tr" \| "en"`) + dinamik pack yükleme (`ADR-002`, `ADR-003`). |
| `tools/init_project.py` | `REFACTOR_TO_CORE` | `src/research_intel/cli/init_cmd.py` + `core/scaffolding.py` | `ri init --pack <id> --locale tr\|en`, `ri config set --input <json>\|stdin` | Aktif pack şemasından kurulum; PowerShell 5.1 tırnak yutmasını önleyen `--input`/`stdin` JSON girişi; `BUG-06` kapalı; kullanıcı reposu motor skill'lerinden temiz kalır (`ADR-002`, `ADR-004`). |
| `tools/status.py` | `REFACTOR_TO_CORE` | `src/research_intel/core/state.py` + `cli/status_cmd.py` | `ri status --json`, `ri check gates --json` | Doğrusal olmayan **Çekirdek Yetenek Kapıları (`CG1_WORKSPACE_VALID`..`CG5_PACK_VALIDATED`)** + pack tarafından tanımlı isteğe bağlı `pack_stage` (`state/workflow.json`, statik `workspace.json`'dan ayrık; `ADR-001`, `ADR-003`). |
| `tools/sync_skills.py` | `REPLACE` | `src/research_intel/adapters/sync.py` (+ Faz 2 `adapters/roles.py`) | `ri install-skills --global` (varsayılan), `ri sync-adapters --local`, `ri sync-adapters --check` | **Küresel-varsayılan dağıtım (`ADR-004`):** Kullanıcı için `~/.agents/skills/` + `~/.claude/skills/` fiziksel kurulum (kullanıcı projelerinde 0 kopya motor skill, sıfır symlink); motor reposunda `.agents/skills/` → `.claude/skills/` CI-kapılı ayna (`CI-G1..CI-G8`, 5-alan frontmatter, 1-düzey düz adlar, ≤500 satır / ≤24 KB; `CI-G7` rol derleyici Faz 2'de devreye girer; `ADR-005`, `ADR-007`). |
| `tools/verify_source.py` | `REFACTOR_TO_CORE` | `src/research_intel/core/verify.py` + `core/retraction.py` + `core/http.py` | `ri verify source\|catalog\|retractions --json` | `httpx` + `SecretStr` + URL redaction (`BUG-02` kapalı), `404` vs ağ ayrımı (`BUG-03`), **Zero-Key Day-1** (OpenAlex/Crossref/Europe PMC/arXiv), çevrimdışı Retraction Watch CSV + Crossref `update-to` + `is-preprint-of` VoR, **Katmanlı Kanıt (`L1_FULLTEXT_SPAN`/`L2_ABSTRACT_ONLY`/`L3_METADATA_CITED`)** ve Fail-Closed (`RETRACTED_BLOCKED`/`UNVERIFIED_BLOCKED` exit 4; `--allow-retracted-as-subject` istisnası; `ADR-009`, `ADR-010`). Semantic Scholar Faz 2'de eklenir. |
| `tools/bibkit.py` | `REFACTOR_TO_CORE` | `src/research_intel/core/bibliography.py` + `packs/tubitak-2209a/formatters/tubitak_bib.py` | `ri export bib\|csl`, `ri check citations --json` | Kanonik giriş `sources/catalog.json` (CSL-JSON); TÜBİTAK biçimi ve YÖK tez kuralı pack formatter'ına ayrılır; `format_entry_apa` güvenli + CLI'dan seçilebilir olur (`ADR-008`). |
| `tools/matrix.py` | `REPLACE` | `src/research_intel/core/evidence.py` + `core/search_mem.py` + `core/exporters/xlsx_matrix.py` | `ri evidence add\|validate\|query`, `ri export table --format xlsx` | İkili XLSX kanonik depo **emekli edilir**; kanonik kaynak `knowledge/evidence.jsonl` (Pydantic v2 + `SourceSpan`), Faz 1'de bellek-içi Türkçe `İ/i/I/ı` katlamalı arama (`<5 ms` / `<500` kaynak; Faz 2'de `>500` kaynak için `.research/index.db` SQLite+FTS5), XLSX tek yönlü dışa aktarım olur (`ADR-008`). |
| `tools/call_watch.py` | `MOVE_TO_TUBITAK_PACK` | `packs/tubitak-2209a/validators/call_watch.py` *(core `core/url_watch.py` üzerine)* | `ri pack watch tubitak-2209a --json` | `_StrictRedirectHandler` genel `allowlisted_domains` güvenlik primitifine çıkarılır; `tubitak.gov.tr` listesi `packs/tubitak-2209a/pack.json`'da tanımlanır. |
| `tools/check_application.py` | `MOVE_TO_TUBITAK_PACK` | `packs/tubitak-2209a/validators/tybs_application.py` | `ri check pack --stage tybs [--strict] --json` | Ortak Markdown/atıf/tablo ayrıştırıcı `core/text/`'ten alınır; `BUG-01` ve `BUG-05` kapalı; 2209-A sınır/katkı/marka/bütçe kuralları `packs/tubitak-2209a/rules/`'dan okunur (`ADR-003`). |
| `tools/check_writing.py` | `REFACTOR_TO_CORE` | `src/research_intel/core/writing_lint.py` | `ri check writing <md> [--strict] --json` | Dil-parametrik çekirdek (`rules/writing-tr.json` ve `rules/writing-en.json`, `workspace.json` `locale` alanına göre); 2209-A bölüm kuralları (`1.1`/`1.2`/`3.1`) pack override'ına taşınır (`BUG-08` kapalı; `ADR-003`). |
| `tools/check_consistency.py` | `REFACTOR_TO_CORE` | `src/research_intel/core/consistency.py` | `ri check consistency --json` | Rol-tabanlı bölüm eşlemesi (`BUG-07` kapalı), pack aşama farkındalığı, genel birimler (kalıntı `site`/`sitede` temizlenir). |
| `tools/check_report.py` | `REFACTOR_TO_CORE` | `src/research_intel/core/docx_audit.py` + `packs/tubitak-2209a/validators/t07_report.py` | `ri check report <docx> [--draft] --json` | `KL Caption`/`KL Reference` kilidi kaldırılır (yapılandırılabilir stil/dil profilleri); T07 boş bölüm kuralı TÜBİTAK pack'ine ayrılır; `mock-data.json` koruyucusu korunur. |
| `tools/import_draft.py` | `REFACTOR_TO_CORE` | `src/research_intel/core/ingest.py` + `packs/tubitak-2209a/section_hints.json` | `ri ingest draft\|pdf <file>` | Faz 1 MIT-temiz JATS XML → `pypdfium2` (Apache-2.0) + `pdfplumber` (MIT) hattı (Python 3.14 uyumlu!); Faz 2'de opsiyonel `--extra parse` IBM Docling ONNX (`<3.14` kısıtı yalnız bu eklentiye daraltılır; `ADR-011`); `SECTION_HINTS` pack'e taşınır. |
| `tools/docxkit.py` | `REFACTOR_TO_CORE` | `src/research_intel/core/export/docx_writer.py` + `packs/tubitak-2209a/exporters/t07_template.py` | Python API + `ri export docx` | OOXML primitifleri (SEQ, tablo, instance-scoped sayaç — global `ClassVar` kaldırılır, `RI` stil adları) core'a; T07 kapak/imza adaptörü pack'e. |
| `tools/md2docx.py` | `REFACTOR_TO_CORE` | `src/research_intel/core/export/md_to_docx.py` | `ri export docx <md> <out.docx>` | `institution_aliases` bug'ı (`BUG-04`) ve çift `reconfigure` (`BUG-11`) kapalı; Faz 2'de Pandoc `--citeproc` arka ucu opsiyonel eklenir. |
| `tools/docx_to_pdf.py` | `REFACTOR_TO_CORE` | `src/research_intel/core/export/pdf_render.py` | `ri export pdf <docx> [pdf]` | Tek geçişli Word COM çağrısı + `timeout=120` + LibreOffice fallback (`BUG-10` kapalı). |
| `tools/docx_to_pdf.ps1` | `REFACTOR_TO_CORE` | `src/research_intel/core/export/scripts/docx_to_pdf.ps1` | İç Windows backend | İçindeki `& uv run python` kaldırılır; `try/finally` içinde `$doc.Close()` garantilenir; CRLF korunur. |
| `tools/pdf_check.py` | `KEEP_AS_IS` | `src/research_intel/core/export/pdf_check.py` | `ri check pdf <pdf> [--outdir] --json` | Mevcut mantık doğrudan korunur; opsiyonel `--outdir` ve sayfa boyutu profili eklenir. |
| `tools/sample_report.py` | `MOVE_TO_TUBITAK_PACK` | `packs/tubitak-2209a/fixtures/sample_report.py` | `pytest` + `ri pack test tubitak-2209a` | Geçici PNG temizlenir (`BUG-09`); varsayılan çıktı `report/final/` yerine `tmp` olur; L1 testlerine bağlanır. |
| `tools/stats.py` | `KEEP_AS_IS` | `src/research_intel/core/stats.py` | Python API + `ri stats <test>` | Olduğu gibi korunur; Faz 2'de sürekli değişken ve güç analizi eklenir. |
| `tools/figstyle.py` | `KEEP_AS_IS` | `src/research_intel/core/figstyle.py` | Python API | 4'lü kayıt (PNG+SVG+CSV+JSON) korunur; font fallback ve `synthetic=True` otomatik damga eklenir. |

### 3.2 25 Mevcut Skill → 12 Konsolide Odaklı Yaşam Döngüsü Skill'i (`ADR-004`, `ADR-005`)

> **v2.0 Bağlayıcı Skill ve Dağıtım Kuralları:**
> - **25 → 12 Odaklı Konsolidasyon (`ADR-005`):** Aşırı parçalanmış 25 skill, **9 çekirdek + 3 `tubitak-2209a-*` = 12 odaklı yaşam döngüsü skill'ine** birleştirilir. Her skill'de kısa `SKILL.md` (≤500 satır, ≤24 KB, yalnız **5 güvenli frontmatter alanı**: `name`, `description`, `license`, `compatibility`, `metadata`; `allowed-tools`, `context: fork`, `` !`cmd` ``, `${CLAUDE_*}` yasak) ve kademeli açılım için `references/*.md` dosyaları bulunur.
> - **Küresel-Varsayılan Dağıtım (`ADR-004`):** Kullanıcı araştırma çalışma alanları için varsayılan yol **`ri install-skills --global`** komutudur; 12 düz skill `~/.agents/skills/` (Antigravity + Codex) ve fiziksel ayna `~/.claude/skills/` (Claude Code) altına sıfır symlink ile kurulur. Böylece kullanıcının araştırma Git deposu **0 kopya motor skill'i** ile temiz kalır (yalnız araştırma verisi + `AGENTS.md` + ince `CLAUDE.md` `@AGENTS.md`). Kendi kendine yeten takım depoları için opsiyonel **`ri sync-adapters --local`** mevcuttur.
> - **Motor Deposu Senkronizasyonu:** `research-intel` reposunun kendisi `.agents/skills/` kanonik → `.claude/skills/` CI-kapılı fiziksel ayna düzenini (`CI-G1`..`CI-G8`, sıfır symlink) korur; `packs/tubitak-2209a/skills/` kaynakları Antigravity 1-düzey tarama kuralı için düz `tubitak-2209a-<verb-noun>/` adıyla materyalize edilir.

| # | v2.0 Kanonik Düz Skill Adı (12 Skill) | `references/*.md` Kademeli Açılım Dosyaları | Birleştirilen Mevcut `v0.1` Skill'leri (25 → 12) | Kaynak Konum (`research-intel`) | Temel Dönüşüm & CLI Kancası |
| --: | :--- | :--- | :--- | :--- | :--- |
| 1 | **`init-research-workspace`** | `references/workspace-layout.md` | `onboarding`, `project-context` *(2→1)* | `.agents/skills/init-research-workspace/` | Pack + `locale` (`tr`/`en`) seçimi, `ri init --pack`, `ri status --json`, `workspace.json` + `state/workflow.json` (`CG1..CG5`). |
| 2 | **`design-research-study`** | `references/methodology-checklists.md` | `idea-refinement`, `methodology-review` *(2→1)* | `.agents/skills/design-research-study/` | Araştırma sorusu/hipotez/ölçüt + yöntem/güç/etik denetimi; 2209-A uygunluk ve takvim kuralları pack'e ayrılır. |
| 3 | **`discover-academic-sources`** | `references/search-databases.md` | `academic-research` *(1→1)* | `.agents/skills/discover-academic-sources/` | Satır 32 ham `curl` kaldırılır → Zero-Key Day-1 `ri discover search\|snowball --json` (OpenAlex/Crossref/Europe PMC/arXiv; Faz 2 TR/S2; `ADR-010`). |
| 4 | **`verify-academic-sources`** | `references/evidence-tiers.md` | `source-verification` *(1→1)* | `.agents/skills/verify-academic-sources/` | `ri verify source\|catalog\|retractions` + Preprint→VoR + Katmanlı Kanıt (`L1`/`L2`/`L3`) + Fail-Closed exit 4 (`ADR-009`). |
| 5 | **`extract-paper-evidence`** | `references/rcs-rubric.md` | `literature-review` *(1→1)* | `.agents/skills/extract-paper-evidence/` | Satır içi `pypdf` one-liner kaldırılır → `ri ingest pdf` (JATS+`pypdfium2`+`pdfplumber`) + `ri evidence add` (`SourceSpan`, `ADR-011`). |
| 6 | **`synthesize-literature-claims`** | `references/synthesis-patterns.md` | `literature-synthesis` *(1→1)* | `.agents/skills/synthesize-literature-claims/` | Satır içi `pandas.read_excel` kaldırılır → bellek-içi TR katlamalı `ri evidence query` + `ri claim add\|map` (`ADR-008`). |
| 7 | **`analyze-and-visualize-data`** | `references/stats-and-plots.md` | `data-analysis`, `scientific-visualization` *(2→1)* | `.agents/skills/analyze-and-visualize-data/` | `research_intel.core.{stats,figstyle}` + sentetik izolasyon + raw data SHA-256 `logs/provenance.jsonl` kaydı (`KEEP_AS_IS` çizim disiplini korunur). |
| 8 | **`write-and-publish-manuscript`** | `references/style-tr.md`, `references/style-en.md`, `references/docx-pdf-rules.md` | `academic-tables`, `academic-turkish`, `citation-management`, `docx-engineering`, `draft-revision` *(5→1)* | `.agents/skills/write-and-publish-manuscript/` | Dil-parametrik yazım (`locale` → `style-tr`/`style-en`, `rules/writing-{tr,en}.json`), CSL-JSON/BibTeX, `ri ingest draft`, `ri export docx\|pdf`, `ri check pdf`; `SectionWriter.SECTIONS` ve APA çelişkisi kapanır. |
| 9 | **`audit-and-review-research`** | `references/audit-checklist.md`, `references/reviewer-rubric.md`, `references/ai-disclosure.md` | `academic-audit`, `ai-research-compliance`, `consistency-hunt`, `report-consistency`, `reviewer-simulation` *(5→1)* | `.agents/skills/audit-and-review-research/` | `ri check all --strict --json`, `ri check consistency\|report`, Katman B `ri audit prepare-entailment`/`record-entailment`, düz PROV-O `ri export ai-disclosure --format tubitak-uyz\|ieee\|elsevier\|generic`, rubrik-güdümlü izole hakemlik (`ADR-009`, `ADR-012`). |
| 10 | **`tubitak-2209a-prepare-proposal`** | `references/tybs-rules.md`, `references/budget-timeline.md` | `proposal-writing`, `budget-timeline`, `tybs-application-check` *(3→1)* | `packs/tubitak-2209a/skills/tubitak-2209a-prepare-proposal/` | 2209-A öneri + 4 gider kalemi/12.000 TL/katkı=%100 takvim + `ri check pack --stage tybs --strict` + 3 yönlü bölüm sapması tek eşlemede kapanır (`ADR-003`). |
| 11 | **`tubitak-2209a-prepare-final-report`** | `references/t07-template.md` | `final-report` *(1→1)* | `packs/tubitak-2209a/skills/tubitak-2209a-prepare-final-report/` | T07 şablon (`ri export docx --template t07`), demirbaş kayıt belgesi, fatura/BİDEB yükleme ve danışman onayı. |
| 12 | **`tubitak-2209a-sync-call-rules`** | `references/call-update-guide.md` | `call-update` *(1→1)* | `packs/tubitak-2209a/skills/tubitak-2209a-sync-call-rules/` | `ri pack watch tubitak-2209a` ile yıllık çağrı kurallarını resmî TÜBİTAK belgelerinden yenileme. |

### 3.3 Destek Varlıkları, Kurallar, Şablonlar ve Talimatlar

| Mevcut Varlık (`tubitak-2209a-kit`) | Karar | Hedef Konum (`research-intel` / Kullanıcı Çalışma Alanı) | Not |
| :--- | :--- | :--- | :--- |
| `CLAUDE.md` + `AGENTS.md` | `REPLACE` | Kanonik `AGENTS.md` (≤200 satır, ≤16 KB) + ince `CLAUDE.md` (yalnız `@AGENTS.md`) | Sıfır symlink (`ADR-004`). |
| `pyproject.toml` | `REPLACE` | Yeni `research-intel` reposunda kurulabilir paket (`src/research_intel/`, `ri` CLI, **`requires-python = ">=3.11"`**) | Python 3.14 tam uyumlu MIT çekirdek (`pypdfium2`, `pdfplumber`); Faz 2 opsiyonel `--extra parse` (`docling[onnxruntime]`, `<3.14` wheel kısıtı yalnız bu eklentide) ve `--extra semantic` (`sqlite-vec`; `ADR-002`, `ADR-011`). |
| `rules/2209a-2026.json` | `MOVE_TO_TUBITAK_PACK` | `packs/tubitak-2209a/rules/2209a-2026.json` | JSON Schema Draft 2020-12 doğrulamalı; `pack.json` iş akışı aşamalarını (`scoping → discovery → proposal → tybs_check → advisor_review → execution → final_report`) beyan eder (`ADR-003`). |
| `rules/writing-lint.json` | `REFACTOR_TO_CORE` | `src/research_intel/rules/writing-tr.json` + `writing-en.json` + `packs/tubitak-2209a/rules/writing-overrides.json` | Dil-parametrik çekirdek (`locale: "tr" \| "en"`); kalıntı `'site'` ve `'N≥450'` silinir; uzun cümle eşiği skill ile eşitlenir (`ADR-003`). |
| `project/official-report-template.docx`, `requirements-checklist.md`, `tubitak-sources.md`, `tybs-screens.md`, `writing-guide.md` | `MOVE_TO_TUBITAK_PACK` | `packs/tubitak-2209a/{templates,checklists,docs}/` | T07 SHA-256 doğrulaması (`8401F2AE6E0E8D08`) korunur. |
| `project/project-brief.md` | `REFACTOR_TO_CORE` | `src/research_intel/templates/project-brief.md` | Pack alanları (ör. 2209-A öncelikli alan) şablon parçasıyla enjekte edilir. |
| `templates/proposal.md`, `templates/tybs-application.md`, `templates/permissions/*`, `prompts/00..09` | `MOVE_TO_TUBITAK_PACK` | `packs/tubitak-2209a/{templates,prompts}/` | Promptlardaki sabit `2026` yılı ve `12 ay` dinamik kural referansıyla değiştirilir. |
| `templates/logs/*` | `REFACTOR_TO_CORE` | `src/research_intel/templates/logs/` | `ri init` sırasında kullanıcı çalışma alanına üretilir. |
| `logs/{decisions,open-questions,quality-audit}.md` (kök çift kopyalar) | `RETIRE` | Motor deposundan kaldırılır | Yalnız `ri init` ile kullanıcı çalışma alanında oluşturulur. |
| `.claude/skills/*` (kanonik rolü) | `RETIRE` *(kanonik kaynak olarak)* | Motor reposunda CI-kapılı fiziksel ayna (`CI-G1..CI-G8`); kullanıcı depolarında varsayılan küresel kurulum (`ri install-skills --global`) | Elle düzenleme yasaklanır; kullanıcı araştırma depoları 0 kopya motor skill'i ile temiz kalır (`ADR-004`). |

---

## 4. Kullanıcı Çalışma Alanı Göç Köprüsü: `ri migrate-legacy` (`GAP-02`)

Mevcut `tubitak-2209a-kit` (`v0.1.x`) reposunu klonlayıp gerçek başvuru verisini doldurmuş bir öğrencinin tek bir kayıp yaşamadan yeni `research-intel` (`v1.0`) kullanıcı çalışma alanına geçmesi için deterministik, idempotent, PowerShell 5.1 UTF-8 uyumlu ve kuru-çalıştırmalı (`--dry-run`) **`ri migrate-legacy`** komutu sağlanır.

### 4.1 CLI Sözleşmesi ve Ön Güvenlik Kapıları

```bash
uv run ri migrate-legacy <LEGACY_REPO_DIR> --out <NEW_WORKSPACE_DIR> [--local-skills] [--dry-run] [--json]
uv run ri migrate-legacy . --in-place [--allow-dirty] [--local-skills] [--dry-run] [--json]
uv run ri migrate-legacy --rollback <BACKUP_DIR> --json
```

- **Fail-Closed Ön Kontroller:**
  1. `--in-place` kipinde `git status --porcelain` kirliyse (commit edilmemiş değişiklik varsa) `--allow-dirty` olmadan çalışmayı **reddeder** (çıkış kodu 2).
  2. Her gerçek göçten önce kaynak dosyaların eksiksiz ve salt-okunur bir anlık görüntüsü + `manifest.sha256.json` dosyası `.research/tmp/legacy-backup-<UTC>/` içine yazılır; yedek hash doğrulaması geçmeden tek bir hedef dosya yazılmaz.
  3. Göç tamamen **idempotent**'tir: aynı kaynak üzerinde yeniden çalıştırıldığında aynı kanonik çıktıyı üretir, mükerrer JSONL kaydı oluşturmaz.
  4. JSON parametre gerektiren yardımcı komutlar Windows PowerShell 5.1 tırnak yutma hatasını önlemek için `--input <dosya.json>` ve `stdin` destekler.

### 4.2 Dosya-Dosya Kayıpsız Dönüşüm Sözleşmesi

| Eski Yol (`tubitak-2209a-kit` `v0.1.x`) | Yeni Yol (`research-intel` Çalışma Alanı) | Dönüşüm Kuralı ve Kayıp Önleme Tedbiri |
| :--- | :--- | :--- |
| `project.json` | `workspace.json` + `state/workflow.json` | Statik `workspace.json` içine `schema_version: "2.0.0"`, `locale: "tr"`, `active_pack: {pack_id: "tubitak-2209a", ...}` eklenir; `project`, `team`, `timeline`, `budget`, `checks`, `ai_tools` alanları Pydantic v2 ile doğrulanarak (`pack_config` dahil) taşınır (`TBD` değerleri korunur, eksik/hatalı tipler raporlanır). Ayrık `state/workflow.json` içinde **5 Çekirdek Yetenek Kapısı (`CG1_WORKSPACE_VALID`..`CG5_PACK_VALIDATED`)** ve 2209-A `pack_stage` durumu mevcut dosyalardan doğrulanarak başlatılır (sessiz veri kaybı yok). |
| `sources/references.json` + `sources/verification/*.json` | `sources/catalog.json` | Her kayıt **CSL-JSON** öğesine çevrilir (`authors: ["Soyad, A."]` → structured `{family, given}` veya kurumsal `{literal}`); eski doğrulama durumları (`VERIFIED`/`PARTIAL`/`PUBLISHER_PAGE`), `agreeing_sources` ve `checked_utc` değerleri `x_verification` alt nesnesine aktarılır. **`retraction_checked: false` ve `vor_checked: false`** işaretlenir; doğrulanmış eski kayıtlar şeffaf biçimde `evidence_tier: "L3_METADATA_CITED"` (özet/PDF yoksa) veya `"L2_ABSTRACT_ONLY"` olarak etiketlenir (asla `L1_FULLTEXT_SPAN` ile karıştırılmaz; kullanıcıya `ri verify catalog --recheck-retractions` uyarısı verilir). |
| `sources/literature-matrix.xlsx` + `sources/matrix-rows/*.json` | `knowledge/evidence.jsonl` | İki kaynak birleştirilir (çakışmada satır bazlı rapor + en güncel satır seçimi). 14 Türkçe sütun İngilizce `snake_case` `EvidenceUnit` alanlarına kayıpsız eşlenir; her taşınan kayda **`legacy_import: true` ve `span_verified: false`** bayrağı konur ki `L1_FULLTEXT_SPAN` sayfa/bbox çıpalı yeni kanıtlardan açıkça ayrılsın. |
| `sources/search-log.md` | `knowledge/synthesis/legacy-search-log.md` + `logs/search-history.jsonl` | Markdown tablo satırları en iyi çabayla yapılandırılmış JSONL'ye ayrıştırılır; ayrıştırılamayan serbest metin notları için özgün dosya `knowledge/synthesis/legacy-search-log.md` altında kayıpsız saklanır. |
| `logs/ai-use-log.md` *(git-dışı)* | `logs/provenance.jsonl` *(Git-izlenen, düz PROV-O)* + `.research/traces/legacy-ai-use-log.md` *(git-dışı)* | Yalnız gizlilik/PII-temiz üstveri (tarih, araç/sürüm, aşama, nitelik, çıktı dosyası, doğrulama durumu) W3C PROV-O kavramlarına 1-e-1 eşlenen **yalın düz JSONL** olayları olarak `logs/provenance.jsonl`'ye yazılır (zorunlu JSON-LD `@context` kalabalığı yok; istenirse `ri export prov-jsonld` üretilir; `ADR-012`). Ham dosya git-dışı `.research/traces/` altında korunur. |
| `logs/{decisions,open-questions,quality-audit,revision-plan}.md` | `logs/{decisions,open-questions,quality-audit,revision-plan}.md` | Birebir korunur. |
| `report/{drafts,tybs,final,mock-data.json}` | `outputs/{drafts,tybs,final}/` + `outputs/mock-data.json` | Tüm taslaklar, `original/` yedekleri ve `mock-data.json` korunur; `workspace.json` içindeki belge yolları otomatik güncellenir. |
| `sources/pdf/*`, `data/*`, `analysis/*`, `figures/*`, `tables/*` | `sources/pdfs/*`, `data/*`, `analysis/*`, `figures/*`, `tables/*` | Dosya bazlı kopyalama/taşıma + SHA-256 doğrulaması. Eski `sources/cache/` (anahtar sızıntısı taşıyabilecek önbellek!) **taşınmaz**, temizlenir (`BUG-02` temizliği). |
| Host adaptörleri & skill'ler | `AGENTS.md` + ince `CLAUDE.md` (`@AGENTS.md`); küresel `~/.agents/skills/` + `~/.claude/skills/` *(varsayılan)* | Eski 25 kopya skill yeni kullanıcı çalışma alanına **taşınmaz** (0 kopya motor skill'i). `ri install-skills --global` ile 12 konsolide skill küresel kurulur (`--local-skills` verilirse opsiyonel `ri sync-adapters --local` proje içine materyalize eder). |

### 4.3 Göç Sonrası Zorunlu Doğrulama Zinciri
`ri migrate-legacy` tamamlandığında otomatik olarak dört kontrol çalıştırır ve yapısal JSON raporu döndürür:
1. `ri doctor --json` — şema bütünlüğü, Python (`>=3.11` / 3.14 uyumlu) ve bağımlılık sağlığı, gizli anahtar sızıntı taraması.
2. `ri pack validate tubitak-2209a --json` — 2209-A kural, iş akışı aşaması ve T07 şablon bütünlüğü.
3. `ri check gates --json` — `CG1_WORKSPACE_VALID`..`CG5_PACK_VALIDATED` yetenek kapıları başlangıç değerlendirmesi (`state/workflow.json` güncellenir).
4. `ri install-skills --global --check` (veya `--local-skills` kullanıldıysa `ri sync-adapters --local --check`) — 12 düz skill'in bayt eşitliği, 5-alan frontmatter, 1-düzey düz yapı ve sıfır symlink denetimi. *(Not: Faz 1'de `<500` kaynak için bellek-içi TR katlamalı arama kullanıldığından zorunlu bir indeks inşası gerekmez; Faz 2 SQLite+FTS5 etkinleştirildiğinde `ri index rebuild` eklenir.)*

---

## 5. Geriye Uyumluluk, Kullanımdan Kaldırma (Deprecation) ve Geri Alma (Rollback) Planı

### 5.1 Aktif 2026 TÜBİTAK 2209-A Kullanıcıları İçin Kırılmasızlık Garantisi
- **İki-Depolu İzolasyon ve LTS Politikası:** Faz 0 hotfix'leri tamamlandığında `tubitak-2209a-kit` deposunda `v0.1.1` etiketlenir ve **`v0.1-tubitak-2026` LTS** dalı açılır. Bu dal 2026 çağrı dönemi kapanıp desteklenen projelerin ilk raporlama döngüsü oturana dek yalnız güvenlik/kural yamaları alır.
- **Sıfır Kalıntı Kesimi:** Yeni **`research-intel`** deposu ayrı bir Git deposu olduğundan eski `tools/*.py` betikleri kalıcı shim olarak taşınmaz; `sys.path` ve tek-repo borcu tamamen geride bırakılır.
- **Yan Yana Güvenli Geçiş:** Eski kullanıcılar `v0.1-tubitak-2026` dalında sıfır kesintiyle başvurularını tamamlayabilir ya da `uv tool install research-intel` + `ri install-skills --global` + `ri migrate-legacy <eski> --out <yeni>` ile yeni dizinde doğrulayıp istedikleri anda geçebilirler.

### 5.2 Faz Bazlı Geri Alma (Rollback) Prosedürleri

| Faz | Tetikleyici Risk | Geri Alma Mekanizması | Veri Kaybı Riski |
| :--- | :--- | :--- | :---: |
| **Faz 0 (`tubitak-2209a-kit` `v0.1.1`)** | Hotfix kaynaklı beklenmedik regresyon | `git revert <hotfix-commit>` veya `v0.1.0` etiketine dönüş. | Sıfır |
| **Faz 1 (Yeni `research-intel` `v1.0.0`)** | Yeni `ri` CLI veya pack validatörlerinde bloklayıcı hata | Ayrı depo izolasyonu sayesinde `tubitak-2209a-kit` `v0.1-tubitak-2026` LTS dalı hiç etkilenmez; kullanıcılar `v0.1-tubitak-2026` üzerinde kalır. | Sıfır |
| **`ri migrate-legacy` (Kullanıcı Alanı)** | Göç sonrası beklenmeyen şema/dosya uyuşmazlığı | `--out` kipinde özgün klasöre hiç dokunulmamıştır (yeni klasörü silmek yeterlidir). `--in-place` kipinde `ri migrate-legacy --rollback .research/tmp/legacy-backup-<UTC>/` manifest SHA-256 doğrulamasıyla özgün dosyaları birebir geri yükler. | Sıfır |
| **Türetilmiş İndeks (Faz 2 `.research/index.db`)** | SQLite+FTS5 / `sqlite-vec` şema değişikliği veya bozulma | Faz 1'de bellek-içi arama kullanıldığından kalıcı indeks riski yoktur. Faz 2'de `.research/index.db` tamamen türetilmiş ve `.gitignore` altındadır; silinip `ri index rebuild` ile kanonik JSON/JSONL'den saniyeler içinde yeniden üretilir. | Sıfır |
