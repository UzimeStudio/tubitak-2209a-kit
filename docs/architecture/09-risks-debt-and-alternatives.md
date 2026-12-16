# 09 — Riskler, Güvenlik/Uyum Tehdit Modeli, Teknik Borç ve Reddedilen Alternatifler (v2.0)

> **Belge Rolü:** Teslimat 9 (`docs/architecture/09-risks-debt-and-alternatives.md`) · **Mimari Sözleşme:** `v2.0` · Makine-okunur eşlenik: `docs/architecture/json/risks-and-alternatives.json`  
> **Kapsam:** `GAP-01` Birleşik Güvenlik, Lisans, KVKK (6698), TÜBİTAK ÜYZ, API, Platform ve Windows Tehdit Modeli; mevcut `tubitak-2209a-kit` Teknik Borç Defteri (`TD-01`..`TD-14`, ağırlaştırılmış `BUG-01`/`BUG-02`/`BUG-07` dahil) ve iki-repo göç haritası; teknik karşı-kanıtlarla reddedilen 4 alternatif mimari.  
> **İlişkili ADR'ler:** `ADR-001`..`ADR-014`  
> **Kanıt Disiplini:** Doğrulanmış dış 2025–2026 olgular **`[VERIFIED]`**, mevcut depo kaynak-kod kanıtları **`[REPO-FACT]`**, v2.0 mimari önlem/kararlar **`[DESIGN]`** etiketiyle ayrılmıştır.

---

## 1. Birleşik Güvenlik, Lisans, KVKK/ÜYZ ve Platform Tehdit Modeli (`GAP-01`)

### 1.1 Güven Sınırları ve Veri Akışı

```mermaid
flowchart LR
    subgraph UNTRUSTED["Güvenilmez Dış Yüzey"]
        API["Akademik API Yanıtları\n(Zero-Key OpenAlex, Crossref, Europe PMC, arXiv, Faz 2 TR/S2)"]
        PDF["Dış PDF / Web / YÖK Tez Dosyaları\n(Dolaylı Prompt Injection Riski)"]
    end

    subgraph LOCAL_PRIVATE["Yerel Gizli Bölge (.gitignore — Git'e ASLA Girmez)"]
        ENV[".env / OS Ortam Değişkenleri\n(OPENALEX_API_KEY, S2_API_KEY)"]
        RES[".research/\ncache/ (anahtarsız!) · traces/ · entailment/ · (Faz 2: index.db)"]
        KVKK["data/raw/ (Ham Anket / Katılımcı / KVKK Verisi)"]
    end

    subgraph LOCAL_GIT["Git-İzlenen Kanonik Bölge (Gizlilik-Temiz · 0 Yinelenen Skill)"]
        CAN["workspace.json (locale) · state/workflow.json (CG1-CG5)\nsources/catalog.json · knowledge/{evidence,claims}.jsonl · outputs/"]
        PROV["logs/provenance.jsonl (Düz PROV-O JSONL)\nYalnız ID, SHA-256, araç/model sürümü, etkinlik"]
    end

    API -->|"SecretStr + URL Sanitizer (BUG-02 fix)"| RES
    PDF -->|"JATS / pypdfium2+pdfplumber + untrusted_source_excerpt zarfı"| RES
    ENV -.->|"Yalnız HTTP başlık/istemci içinde; log/cache/stderr'e YASAK"| API
    RES -->|"Katman A (L1/L2/L3 + Retraction) + İzole Katman B"| CAN
    CAN --> PROV
    PROV -->|"ri export ai-disclosure --format tubitak-uyz/ieee/elsevier/generic"| OUT["TÜBİTAK ÜYZ / Dergi AI Beyanı"]
```

### 1.2 Risk ve Tehdit Kayıt Defteri (`R-01`..`R-16`)

| ID | Alan | Risk / Tehdit Tanımı & Kanıt | Olasılık / Etki | Bağlayıcı v2.0 Mimari Önlem (`ADR` / Faz) |
| :--- | :--- | :--- | :---: | :--- |
| **`R-01`** | **Güvenlik / Sırlar** | **API Anahtarı Sızıntısı (`BUG-02` Ağırlaştırılmış):** Mevcut `tools/verify_source.py:125,197,202` `OPENALEX_API_KEY`'i disk önbelleğine, satır `137,140` ise hata anında `stderr`'e düz metin yazıyor; satır `114` anahtarı cache SHA-256'sına kattığından anahtar rotasyonu önbelleği kırıyor `[REPO-FACT: REPO-05]`. | Yüksek / **KRİTİK** | Faz 0 `v0.1.1` hotfix + Faz 1 `research-intel`: Pydantic `SecretStr`, URL sanitizer, kimlik bilgisinden bağımsız `cache_key` ve Faz 1 `pytest` `ADV-09` kapısı (`ADR-012`, `ADR-014`). |
| **`R-02`** | **Güvenlik / Ajan** | **Dolaylı Prompt Injection (PDF / Web Metni İçi — `ADV-08`):** Makale PDF'i veya özet metnine gizlenmiş talimatlarla ajanın doğrulama kapısını atlaması veya sahte `SUPPORTED` üretmesi `[VERIFIED]`. | Orta / **KRİTİK** | Katman A %100 deterministik Python'dadır. Katman B (`prepare-entailment`) kaynak metnini `untrusted_source_excerpt` veri zarfına alır; `record-entailment` katı Pydantic enum + `batch_sha256` ister; Faz 1 `pytest` zarf + Faz 2 Promptfoo canlı red-team (`ADR-009`, `ADR-013`). |
| **`R-03`** | **Güvenlik / MCP** | **Yerel `stdio` MCP Sandbox Yokluğu & Araç Zehirleme:** MCP `2026-07-28` resmî güvenlik belgesi yerel `stdio` sunucularının sandbox olmadığını ve *tool poisoning / shadowing / rug pull* risklerini doğrular `[VERIFIED: 02-platform-portability §4.2]`. | Orta / Yüksek | Faz 1–2 **%100 CLI-First** (`ADR-006`) — komutlar host terminal sandbox'ında (Codex `mxc`, Antigravity AppContainer, Claude Code Bash) çalışır. Faz 3 MCP koşulludur (yalnız 3–5 kaba taneli araç). |
| **`R-04`** | **Güvenlik / Kod** | **Kontrolsüz Veri Analizi Kod Yürütme:** Sakana AI Scientist-v2 (`arXiv:2504.08066`) sandbox olmadan otonom Python betik yürütmenin dosya/ağ/kaynak risklerini gösterdi `[VERIFIED: EXT-24]`. | Orta / Yüksek | Analiz betikleri `analysis/` altına açık dosya olarak kaydedilir; host sandbox + HITL onayıyla çalıştırılır; `data/raw/` SHA-256 değişmezlik denetimine alınır. |
| **`R-05`** | **Lisans Hijyeni** | **Copyleft / Kısıtlı Lisans Bulaşması (`EXT-04`, `EXT-05` Düzeltili):** `PyMuPDF` **GNU AGPL-3.0**; `opendatalab/MinerU` saf Apache-2.0 değil, **MinerU Open Source License** (>100M MAU veya >$20M/ay gelirde ticari lisans + zorunlu çevrimiçi atıf + otomatik fesih); `Marker` ağırlıkları **Modified Open RAIL-M** (>$5M gelir/fon kısıtı) `[VERIFIED: EXT-04, EXT-05]`. | Yüksek / **KRİTİK** | MIT çekirdek yalnızca OSI-izinli paketlerden oluşur (`pypdfium2` Apache-2.0, `pdfplumber` MIT; Faz 2 `--extra parse` `docling[onnxruntime]` MIT — `ADR-011`, `C-08`). `PyMuPDF` ve `MinerU` kalıcı olarak çekirdekten dışlanır; CI `pip-licenses` kapısı. |
| **`R-06`** | **Veri Lisansı / ToS** | **Üçüncü Taraf Veri Seti & API Koşul İhlali (`EXT-06` Düzeltili):** Crossref GitLab `retraction-watch-data` CSV deposunda bağımsız makine-okunur `CC BY 4.0` LICENSE dosyası yoktur (`EXT-06`); S2 yeniden dağıtımı kısıtlar; arXiv aynalamayı yasaklar; ORCID Public API yalnız non-commercial `[VERIFIED: EXT-06]`. | Orta / Orta | Retraction Watch *"Crossref & Retraction Watch (CSI) atfıyla açık kamusal kaynak"* olarak belgelenir; S2/arXiv/ORCID ve PDF'ler asla yeniden dağıtılmaz, yalnız yerel önbelleklenir (`C-08`). |
| **`R-07`** | **KVKK (6698) & Gizlilik** | **Kişisel Verinin / Ham Promptların Git'e veya Dış API'ye Sızması:** Katılımcı anketleri, kişisel veriler veya ham LLM oturumlarının Git'e commit edilmesi 6698 sayılı KVKK ve etik kurul ihlali doğar `[DESIGN]`. | Orta / **KRİTİK** | **Çift Akışlı Gizlilik Ayrımı (`ADR-012`):** Git-izlenen düz PROV-O `logs/provenance.jsonl` yalnız ID, SHA-256, araç/model sürümü ve etkinlik taşır (ham prompt/anahtar/KVKK yasak); `.research/{traces,cache,entailment}/` ve `data/raw/` `.gitignore` altında; `ri check privacy` kapısı. |
| **`R-08`** | **Akademik Etik / ÜYZ** | **TÜBİTAK ÜYZ & Uluslararası Dergi AI Beyan Eksikliği:** Elle tutulan `logs/ai-use-log.md` unutulabilir ve uluslararası dergilere uyarlanamaz `[REPO-FACT]`. | Orta / Yüksek | Her `ri` etkinliği düz `logs/provenance.jsonl`'a (W3C PROV-O 1-e-1 eşleşmeli, gereksiz `@context` yükü olmadan) yazılır; `ri export ai-disclosure --format tubitak-uyz\|ieee\|elsevier\|generic` (+ opsiyonel `ri export prov-jsonld`) deterministik beyan üretir (`ADR-008`, `ADR-012`). |
| **`R-09`** | **Akademik API Kırılması** | **2026 API Fiyatlandırma & Emeklilik Değişiklikleri (`EXT-01`..`EXT-03`):** OpenAlex 24 Şub 2026 kullanım bazlı fiyatlandırma ($1,01/gün ücretsiz anahtar; `search=` $1/1k vs `filter=` $0,10/1k vs lookup $0); Unpaywall `/v2/search` 18 Eyl 2026 `410 Gone` VE ücretsiz 6 aylık Unpaywall snapshot'ları emekli (`EXT-03`); S2 başlangıç anahtarı 1 req/sn `[VERIFIED]`. | Yüksek / Yüksek | **Zero-Key Day-1** keşif (OpenAlex `$0` lookup + Crossref Polite + Europe PMC + arXiv + Offline Retraction Watch); ücretsiz OpenAlex anahtarı ile tam bütçe, `per_page=100`, dar `select=`, yerel önbellek ve `cost_usd` telemetrisi; Faz 2 S2 `paper/batch` (`ADR-010`). |
| **`R-10`** | **TR Ekosistemi** | **TR Dizin IP Ban, DergiPark WAF ve YÖK Tez CAPTCHA:** TR Dizin hızlı istekte IP engeli koyar; DergiPark HTML scraping WAF'a takılır; YÖK Tez resmî API'siz ve CAPTCHA/e-Devlet korumalıdır `[VERIFIED: 04-evidence-knowledge §1.3]`. | Yüksek / Orta | Faz 2 TR adaptörleri: TR Dizin `>=2 sn` gecikme + circuit-breaker + offline CSV/XLS import; DergiPark HTML scraping YASAK (yalnız OpenAlex/Crossref/TR Dizin + dergi OAI-PMH); YÖK Tez kesin HITL yerel import (`L3_METADATA_CITED` → PDF yüklenince `L1`, CAPTCHA asla aşılmaz) (`ADR-009`, `ADR-010`). |
| **`R-11`** | **Platform Kayması** | **3-Host Skill, Talimat & Manifest Uyumsuzlukları (`EXT-09`..`12`, `AGY-07`):** Claude Code `.agents/skills/` okumaz (`EXT-10`) ve `CLAUDE.local.md` varsa `AGENTS.md` yedeğini kapatır (`EXT-09`); Antigravity 1-düzey tarar (`AGY-01`), 24 KB kırpar (`AGY-02`) ve `skills.json` yerel↔çevrimiçi regex çelişkilidir (`AGY-07`); Codex `v0.176+` `description` gizler (`EXT-11`) `[VERIFIED]`. | Yüksek / Yüksek | `AGENTS.md` ($\le 200$ satır/16 KB) + yalnız `@AGENTS.md` `CLAUDE.md`; varsayılan **`ri install-skills --global`** (`~/.agents/skills/` + `~/.claude/skills/`, opsiyonel `--local`, 0 symlink); 12 odaklanmış 1-düzey düz `<verb-noun>` skill; 5 güvenli frontmatter alanı; manifestte sıfır wildcard/regex; `CI-G1`..`CI-G8` (`ADR-004`, `ADR-005`). |
| **`R-12`** | **Windows & Python** | **Windows Symlink, PowerShell 5.1, EOL, Encoding & Docling Wheel Riski:** Windows `core.symlinks=false` symlink'i bozar; PS 5.1 `curl` alias'ı kırılır (`REPO-14`) ve satır içi JSON tırnaklarını yutar; `cp1254` Türkçe bozar; Python 3.14'te `docling[onnxruntime]` Windows wheel uyumu henüz doğrulanmamış risktir `[VERIFIED + REPO-FACT]`. | Yüksek / Yüksek | Sıfır symlink; tüm yapısal CLI girdilerinde `--input <file.json>` / `--stdin` (UTF-8); çekirdekte **`requires-python = ">=3.11"`** (3.14 uyumlu!), `<3.14` kısıtı **yalnız Faz 2 `--extra parse` Docling** için izole edilir; `.gitattributes` EOL CI kapısı; Word COM timeout + tek oturum (`ADR-006`, `ADR-011`). |
| **`R-13`** | **Epistemik / MAS** | **Context Rot, Atıf Kayması, Token Patlaması (15×) ve `pass^k` Çöküşü:** Chroma 2025 (18 modelde context rot), MAST (%41–%86+ hata), Anthropic (çoklu ajan ~15× token), OpenScholar (%78–90 ham atıf halüsinasyonu), $\tau$-bench ($0.75^3 = \%42,2$) `[VERIFIED]`. | Yüksek / **KRİTİK** | İzole alt-ajanlar + PaperQA2 RCS + dosya blackboard + effort scaling (maks 5 işçi) + 5 Yetenek Kapısı (`CG1`–`CG5`) + kademeli kanıt (`L1`/`L2`/`L3`) + Faz 1 `pytest` adversarial & Faz 2 Promptfoo/Inspect AI `pass^3 >= 0.90` (`ADR-001`, `ADR-009`, `ADR-013`). |
| **`R-14`** | **PDF Ayrıştırma** | **Taranmış PDF / Karmaşık Çok-Sayfalı Tablo & Denklem Kaybı:** `pypdfium2`+`pdfplumber` karmaşık çok sütunlu/taranmış PDF'lerde sınırlıdır; Docling ONNX OCR'ı CPU'da yavaşlatabilir `[VERIFIED]`. | Orta / Orta | Faz 1: Tier 0 JATS XML önceliği + `pypdfium2`/`pdfplumber` + düşük güven uyarısı + `L2_ABSTRACT_ONLY` / `L3_METADATA_CITED` şeffaf düşüşü; Faz 2: `--extra parse` IBM Docling ONNX (born-digital'de OCR kapalı) (`ADR-009`, `ADR-011`). |
| **`R-15`** | **Ağ / Dayanıklılık** | **Geçici Ağ Hatasının Yanlış `CONFLICT` Sayılması (`BUG-03`):** Mevcut `verify_source.py:256-261` timeout/5xx anında kaynağı `CONFLICT` işaretliyor `[REPO-FACT: REPO-06]`. | Orta / Orta | `exit_code=3` (`transient_error`) ile `exit_code=4` (`UNVERIFIED_BLOCKED`/`RETRACTED_BLOCKED`) kesin ayrımı + exponential backoff + `Retry-After` (`ADR-009`). |
| **`R-16`** | **Göç / Süreklilik** | **Mevcut `tubitak-2209a-kit` Kullanıcılarının Kırılması (`GAP-02`):** `project.json`, `references.json` ve `literature-matrix.xlsx` kullanan aktif 2026 başvurularının iki-repo geçişinde aksaması `[REPO-FACT]`. | Orta / Yüksek | Faz 0'da `tubitak-2209a-kit` üzerinde `BUG-01..07` + hijyen hotfix (`v0.1.1`) → `v0.1-tubitak-2026` LTS dondurması; Faz 1 `research-intel`'de yedekli/kayıpsız `ri migrate-legacy` köprüsü (`ADR-014`). |

---

## 2. Mevcut Depo Teknik Borç Defteri (`tubitak-2209a-kit`, `HEAD 034a7a7`)

`01-repo-audit` (#8) ve `05-verification-audit` (#11) ile satır bazlı doğrulanmış tüm teknik borçlar (`[REPO-FACT]`):

| Borç ID | Önem | Kaynak / Kanıt (`tubitak-2209a-kit`) | Somut Teknik Kusur | Hedef Faz & İlişkili ADR |
| :--- | :---: | :--- | :--- | :--- |
| **`TD-01`** | **KRİTİK** | `tools/check_application.py:236-240`, `bibkit.py:91-156` (**`BUG-01`** Ağırlaştırılmış) | `_doi_check()` `line.split(f"({rec['year']}")[0]` kullanır; yıl parantezsiz olduğundan hem TÜBİTAK hem APA kaynakçalarında eksik DOI'ler için **%100 ölü kod** (`REPO-04`). | **Faz 0 LTS Hotfix** + Faz 1 (`ADR-014`, `ADR-013`) |
| **`TD-02`** | **KRİTİK** | `tools/verify_source.py:114,125,137,140,193-202` (**`BUG-02`** Ağırlaştırılmış) | `OPENALEX_API_KEY` hem `sources/cache/<sha24>.json` hem hata anında `stderr`'e düz metin sızar; anahtar rotasyonu tüm önbelleği geçersiz kılar (`REPO-05`). | **Faz 0 LTS Hotfix** + Faz 1 (`ADR-012`, `ADR-014`) |
| **`TD-03`** | **YÜKSEK** | `tools/check_consistency.py:50-53,185-195` (**`BUG-07`** Ağırlaştırılmış) | Sondaki nokta (`"1.1." != "1.1"`) yüzünden `1.1`/`1.2` atlanır; Yöntem/Takvim eşleşmez VE **4 çift alakasız bölüm** (`2.↔2.`, `4.↔4.`, `5.↔5.`, `6.↔6.`) yanlış-pozitif karşılaştırılır (`REPO-10`). | **Faz 0 LTS Hotfix** + Faz 1 (`ADR-014`) |
| **`TD-04`** | **YÜKSEK** | `pyproject.toml:22-23`, `tools/config.py:22` | `[tool.uv] package = false`, entry points yok, 14 araçta `sys.path.insert`; Repo = Tek Çalışma Alanı kilidi çoklu proje ve güncellemeyi engeller. | **Faz 1 (Yeni `research-intel` reposu)** (`ADR-002`) |
| **`TD-05`** | **YÜKSEK** | `verify_source.py:256-261`, `md2docx.py:196`, `check_application.py:133`, `init_project.py:210-214` (**`BUG-03..06`**) | Ağ hatası→`CONFLICT` (`BUG-03`); `institution_aliases` düşmesi (`BUG-04`); `Başlık` marka taraması eksikliği (`BUG-05`); `--set-json` tip korumasını atlayıp çıkış 0 dönme (`BUG-06`). | **Faz 0 LTS Hotfix** + Faz 1 (`ADR-014`) |
| **`TD-06`** | **YÜKSEK** | `project.json`, `rules/*.json`, `sources/references.json`, `matrix-rows/*.json` | Pydantic v2 / JSON Schema, CSL-JSON, `locale`, `SourceSpan` çıpalama, `L1`/`L2`/`L3` kanıt düzeyi, retraction/VoR bağı ve düz PROV-O defteri yok. | **Faz 1** (`ADR-008`, `ADR-009`) |
| **`TD-07`** | **YÜKSEK** | `sources/literature-matrix.xlsx` (`tools/matrix.py`) | İkili XLSX kanonik depo olarak Git diff/merge engeli oluşturur; yinelenen ID koruması ve sayfa/alıntı koordinatı yok. | **Faz 1** (`ADR-008`: JSONL kanonik + tek yönlü `ri export xlsx-matrix`) |
| **`TD-08`** | **ORTA** | `tools/*` (4× kod tekrarı kümesi) | 4 Türkçe normalizer, 4 MD başlık ayrıştırıcı, 3 yazar-yıl atıf çıkarıcı, 4 pipe-table parser, 12 araçta manuel `sys.argv` ayrıştırması. | **Faz 1** (`ADR-002`: ortak `src/research_intel/core/`) |
| **`TD-09`** | **ORTA** | `templates/{proposal,tybs-application}.md`, `proposal-writing:36-46`, `academic-research:32`, `README.md:12` | 3 yönlü bölüm numaralama sapması (`REPO-13`), `README` "14 araç" vs 21 dosya (`REPO-03`), Windows'ta kırılan ham `curl -s` (`REPO-14`) ve bozuk `SectionWriter.SECTIONS` atıfları (`REPO-15`). | **Faz 0 (`curl` hotfix)** + **Faz 1** (`ADR-003`, `ADR-005`) |
| **`TD-10`** | **ORTA** | `tools/sync_skills.py`, 25 parçalı skill (`.claude/` → `.agents/`) | Ters yönlü senkronizasyon, 25 skill parçalanması, frontmatter/boyut/düz-dizin/symlink CI kapısı yok, 2209-A skill'leri çekirdekle karışık. | **Faz 1** (`ADR-004`, `ADR-005`: 12 odaklanmış skill + global dağıtım) |
| **`TD-11`** | **ORTA** | `tests/*` kör noktaları & kırılganlıkları | API JSON ayrıştırıcıları, `sample_report`, `import_draft` PDF yolu ve `docx_to_pdf.ps1` sıfır testli; 3× `fake_bibkit` kopyası; `importlib.reload` hack'i (`BUG-08`). | **Faz 0–1** (`ADR-013`) |
| **`TD-12`** | **DÜŞÜK-ORTA** | `tools/docxkit.py:87-126`, `check_consistency.py:61`, `rules/writing-lint.json:33,47,52,62` | Kişisel önceki proje kalıntıları (`KL *` stilleri, `'N≥450'`, `'site'`, `docs/kaynaklar.md`) ve 40 vs 25 kelime çelişkisi (`REPO-15`). | **Faz 1** (`ADR-003`: dil-parametrik `writing-{tr,en}.json`) |
| **`TD-13`** | **DÜŞÜK** | `check_writing.py:31`, `sample_report.py:130`, `docx_to_pdf.{py,ps1}`, `md2docx.py:334`, `bibkit.py:159` (**`BUG-08..12`**) | Import-time yol, geçici PNG sızıntısı, PS1 içinden gereksiz `uv` + çift Word COM / timeout yok, çift `reconfigure`, `format_entry_apa()` `IndexError`. | **Faz 0 (`docx_to_pdf.ps1`)** + **Faz 1** (`ADR-002`, `ADR-011`) |
| **`TD-14`** | **DÜŞÜK** | `tools/docx_to_pdf.ps1` (0 CRLF/52 LF), 12 `.py` & 10 `SKILL.md` karışık EOL; `logs/*` çift kopya | `.gitattributes` kurallarıyla çelişen satır sonları (`REPO-12`) ve kök `logs/*.md` çift kopyaları. | **Faz 0 (`docx_to_pdf.ps1` CRLF)** + **Faz 1** (`ADR-002`) |

---

## 3. Reddedilen 4 Alternatif Mimari (Teknik Karşı-Kanıtlarla)

Her alternatif, 2025–2026 doğrulanmış ampirik kanıtları ve v2.0 kısıtlarımız (tek geliştirici/küçük çekirdek ekip hızı, 3-host taşınabilirliği, Faz 1 Lean Core MVP, Windows 11 CPU-first, MIT lisans hijyeni) üzerinden reddedilmiştir:

### Alternatif 1 — Harici Python Orkestrasyon Framework Çekirdeği (`LangGraph` / `CrewAI` / `Microsoft Agent Framework` / `Temporal`)
- **Öneri Neydi?** Tüm araştırma akışını LangGraph, CrewAI, Microsoft Agent Framework veya Temporal sunucusu üzerinde çalışan bir Python çoklu-ajan uygulamasına dönüştürmek.
- **Teknik Karşı-Kanıtlar `[VERIFIED + DESIGN]`:**
  1. **Çifte Orkestrasyon Anti-Pattern'i:** Aktif Claude Code, Codex veya Antigravity oturumu içinde ikinci bir LLM orkestratörü çalıştırmak çift API anahtarı, çift faturalama, host sandbox/HITL onay kırılması ve oturum bağlamından kopma yaratır (`ADR-001`).
  2. **MAST Ampirik Riski:** UC Berkeley MAST (`arXiv:2503.13657`, `EXT-18`) 7 çoklu-ajan çerçevesinde **%41–%86+** başarısızlık oranı ölçmüştür; konuşma tabanlı çoklu-ajan desenleri (AutoGen/AG2, CrewAI) özellikle kontrolsüz döngülerde kırılgan kalır.
  3. **Ağır Altyapı & Yanlış Ölçek:** Temporal ayrı sunucu/Docker ister; orijinal `microsoft/autogen` bakım moduna alınmış, Semantic Kernel ile kurumsal .NET/Python odaklı Microsoft Agent Framework'e (`EXT-21`) birleşmiştir *(Not: Verifier `EXT-22` gereği MAF için doğrulanmamış Go SDK iddiası dışlanmıştır)*. 5 çekirdek Yetenek Kapısı (`CG1`–`CG5`) için saf Python + JSON dosyası çok daha yalın ve $0 L1 testlidir.
- **Geri Dönüş Tetikleyicisi:** Faz 3'te host-dışı gece boyu toplu headless/CI çalıştırma gerekirse Katman 1 çekirdeğe dokunmadan dış kabuk olarak **`PydanticAI` + `Prefect 3.0`** (çok-kullanıcılı SaaS'ta Temporal) eklenir.

### Alternatif 2 — MCP-First / A2A-First Dağıtık Mikro-Ajan Mimarisi
- **Öneri Neydi?** Tüm araçları Faz 1'den itibaren yerel `stdio` MCP sunucularına, rolleri ise A2A `v1.0.0` uzak ajan kartlarına bölmek.
- **Teknik Karşı-Kanıtlar `[VERIFIED]`:**
  1. **Yerel MCP Sandbox Eksikliği:** MCP `2026-07-28` resmî güvenlik belgesi yerel `stdio` aktarımının sandbox sağlamadığını ve araç zehirleme/gölgeleme risklerini açıkça uyarır (`ADR-006`).
  2. **Üçlü Konfigürasyon & Ortam Değişkeni Borcu:** Claude Code (`.mcp.json`), Antigravity (`.agents/mcp_config.json`; plugin içinde OS env var genişletmez `AGY-04`) ve Codex (güvenilen `.codex/config.toml`) arasında 3 ayrı konfigürasyon bakımı doğar; MCP `2026-07-28` `Roots`/`Sampling`/`Logging` primitiflerini emekliye ayırmıştır (`EXT-14`).
  3. **A2A YAGNI:** A2A `v1.0.0` (`EXT-16`) kurumlar-arası opak uzak ajan protokolüdür; yerel dosya blackboard tabanlı araştırma işletim sisteminde kalıcı olarak reddedilmiştir.
- **Geri Dönüş Tetikleyicisi:** Kabuksuz istemci, uzak OAuth 2.1 Streamable HTTP servisi veya Antigravity MCP Apps (`ui://`) gerektiğinde Faz 3'te 3–5 kaba taneli araçlık ince MCP `2026-07-28` adaptörü açılır (`ADR-006`).

### Alternatif 3 — Saf Prompt / `SKILL.md`-Only Mimari (Deterministik Python Çekirdeği Olmadan)
- **Öneri Neydi?** Python CLI ve Pydantic şemaları olmadan tüm literatür doğrulama, tutarlılık ve raporlama disiplinini yalnızca `SKILL.md` yönergeleriyle çözmek.
- **Teknik Karşı-Kanıtlar `[VERIFIED]`:**
  1. **Halüsinasyon ve Doğrulama Çöküşü:** OpenScholar (*Nature* Şub 2026, `EXT-17`) parametrik öncü modellerde **%78–90** atıf halüsinasyonu ölçmüştür; MAST (`EXT-18`) hataların **~%68**'inin sistem tasarımı + doğrulama eksikliğinden çıktığını göstermiştir.
  2. **`pass^k` Güvenilirlik Çöküşü & Context Rot:** $\tau$-bench (`arXiv:2406.12045`) ve Anthropic *Demystifying Evals* (`EXT-23`) tek denemede %75 başarılı görünen kural ajanının $\text{pass}^3$'te **%42,2**'ye çöktüğünü; Chroma 2025 (`EXT-24`, 18 model) uzun bağlamda kural unutmayı kanıtlamıştır; saf prompt mimarisi $0 L1/L2-Det CI testine bağlanamaz.
- **Geri Dönüş Tetikleyicisi:** Yok — deterministik Katman 1 çekirdek akademik bütünlük için vazgeçilmezdir (`ADR-001`, `ADR-009`).

### Alternatif 4 — Vektör-Öncelikli RAG, Monolitik Veritabanı ve Agresif Otomatik Kazıma (`Chroma` / `PyMuPDF` / `MinerU` / `Scraper`)
- **Öneri Neydi?** Kanonik veriyi düz dosyalar yerine bir vektör veritabanında (Chroma/LanceDB) saklamak, tüm PDF'leri `PyMuPDF` veya `MinerU` ile ayrıştırmak ve YÖK Tez/DergiPark/TR Dizin'i headless tarayıcıyla otomatik kazımak.
- **Teknik Karşı-Kanıtlar `[VERIFIED]`:**
  1. **Gereksiz İndeks & CPU Yükü:** PaperQA2 (`arXiv:2409.13740`) ve OpenScholar ham parça RAG yerine RCS + iteratif erişimin üstünlüğünü kanıtlamıştır. `<500` kaynaklı Faz 1 projelerinde bellek-içi Türkçe katlamalı arama (`<5 ms`), `>500` kaynakta ise Faz 2 atılabilir SQLite+FTS5 (BM25) sıfır model ve sıfır embedding drift ile yeterlidir (`ADR-008`); ikili vektör DB Git diff/merge şeffaflığını bozar.
  2. **Lisans Blokajı:** `PyMuPDF` **GNU AGPL-3.0** (`EXT-04`), `MinerU` ticari eşikli **MinerU Open Source License** (`EXT-05`) taşır; MIT çekirdeği kirletir (`ADR-011`).
  3. **TR Ekosistemi Engeli:** YÖK Tez CAPTCHA/bot koruması aşımı hem kırılgan hem etik/hukuk dışı, DergiPark HTML scraping WAF engelli, TR Dizin agresif kazıma ise IP ban sebebidir (`ADR-010`).
- **Geri Dönüş Tetikleyicisi:** Yalnızca proje korpusu **>2.000 belge / >50.000 pasaj** eşiğini aşarsa veya TR↔EN kavramsal açık ölçülürse, kanonik JSONL korunarak Faz 2B/3'te `.research/index.db` içine opsiyonel `--extra semantic` **`sqlite-vec`** açılır (`ADR-008`).
