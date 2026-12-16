# 03 — Hedef Mimari: Research Intelligence Kit (v2.0)

> **Belge Rolü:** Teslimat 3 — Hedef Sistem Mimarisi (Target Architecture)  
> **Sistem Adı:** **Research Intelligence Kit** — Akademik ve Kanıt-Tabanlı Araştırma Zekâsı İşletim Sistemi (`keşif → doğrulama → kanıt/analiz → yazım`)  
> **Sözleşme Sürümü:** **v2.0** (Bağlayıcı Mimari Sözleşme) · **Tarih:** 2026-12-15  
> **Bağımsız Motor Deposu:** `research-intel` (`src/research_intel/`, CLI: `ri`, `uv run ri <cmd> --json`) · **Pack #1:** `packs/tubitak-2209a/`  
> **Makine-Okunur Eşlenik:** [`json/target-architecture.json`](json/target-architecture.json) (`schema_version: "2.0.0"`) · **İlişkili Kararlar:** [`adrs.md`](adrs.md) (`ADR-001`..`ADR-014`) · **Platform Stratejisi:** [`04-platform-compatibility-strategy.md`](04-platform-compatibility-strategy.md)  
> **Epistemik Ayrım Kuralı:** Mevcut depo/standart/platform olguları **`[DOĞRULANMIŞ]`** (dosya/satır veya birincil URL referansıyla), hedef sistem karar ve önerileri **`[MİMARİ KARAR]`** etiketiyle açıkça ayrılmıştır.

---

## 1. Ürün Konumlandırması, Ölçek ve Mimari İlkeler

**Research Intelligence Kit**, tek geliştirici veya küçük bir çekirdek ekip + yapay zekâ ajanları tarafından geliştirilmek üzere tasarlanmış; ilk 3–6 aylık hedef kitlesi proje sahibi, akademisyenler ve TÜBİTAK 2209-A öğrencileri olan (**Windows 11 CPU-öncelikli** + macOS/Linux) **Akademik ve Kanıt-Tabanlı Araştırma Zekâsı İşletim Sistemidir** (`keşif → doğrulama → kanıt/analiz → yazım`; `tubitak-2209a` Pack #1) `[MİMARİ KARAR]`.

Mevcut `tubitak-2209a-kit` deposu (`main@034a7a7`, 150 izlenen dosya, 21 araç, 25 skill, 193 geçen / 1 atlanan test) tek bir 2209-A başvurusu için disiplinli ve halüsinasyon-karşıtı bir ilk prototiptir `[DOĞRULANMIŞ: 01-repo-audit, 05-verification-audit]`. Ancak genel amaçlı ve üç ajan platformunda (**Claude Code**, **OpenAI Codex**, **Google Antigravity**) kaymasız çalışan bir sisteme evrilmesinin önündeki beş yapısal darboğaz doğrudan kanıtlanmıştır `[DOĞRULANMIŞ]`:

1. **Depo = Tek Çalışma Alanı Kilidi ve `package = false` (`pyproject.toml:22-23`):** Motor kodu, tek proje verisi ve skill'ler aynı kökte iç içedir; 14 araç `sys.path.insert` yamasına bağımlıdır.
2. **Sert Doğruluk ve Güvenlik Hataları:** `BUG-01` (`check_application.py:236-240`, eksik DOI denetimi hem TÜBİTAK hem APA'da %100 ölü kod), `BUG-02` (`verify_source.py:114,123-129,137,140,193-202`, `OPENALEX_API_KEY` hem disk önbelleğine hem `stderr`'e düz metin sızıyor ve anahtar rotasyonunda önbelleği kırıyor), `BUG-07` (`check_consistency.py:50-53,185-195`, `1.1`/`1.2`'yi kaçırıp 4 çift alakasız bölümü çapraz karşılaştırıyor).
3. **Eksik Kanıt & Keşif Çekirdeği:** Literatür keşif CLI'si yok (`academic-research/SKILL.md:32` Windows PowerShell'de ve 2026 OpenAlex politikasında kırılan ham `curl -s` önerir), yapılandırılmış PDF çıkarımı yok, ikili `literature-matrix.xlsx` Git diff/merge dostu değil, kademeli kanıt modeli, provenance defteri ve retraction/VoR kapısı eksik.
4. **Dörtlü Kod Tekrarı ve Dil/Kurum Sabit Kodlaması:** Türkçe katlama, Markdown bölümleme, yazar-yıl atıf çıkarımı ve pipe-tablo ayrıştırma 3–4 araçta çatallanmış; çekirdekte Türkçe/2209-A sabitleri gömülü ve Pydantic v2 sözleşmeleri yok.
5. **Üçlü Platform Sürtünmesi:** `.claude/skills/` ↔ `.agents/skills/` yönü açık standartla ters, 25 parçalı skill yüzeyi gereksiz dağınık; Antigravity 1-düzey tarama / 24 KB sınırları ile Codex `v0.176.0+` `description` gizleme davranışı karşılanmamış.

### 1.1 Altı Değişmez Mimari İlke (v2.0) `[MİMARİ KARAR]`

| # | İlke | Mühendislik Gerekçesi | Bağlı ADR |
| :-: | :--- | :--- | :--- |
| **P1** | **İki Katmanlı Hibrit Ayrım ve Doğrusal Olmayan Yetenek Kapıları** | UC Berkeley MAST (`arXiv:2503.13657`, 1.600+ iz) çoklu-ajan arızalarının ~%68'inin sistem tasarımı (~%44,2) + doğrulama eksikliğinden (~%23,5) doğduğunu kanıtlar `[DOĞRULANMIŞ]`. Çekirdek (`src/research_intel/`, sıfır LLM) **doğrusal olmayan, alan-bağımsız 5 Yetenek Kapısı** (`CG1`–`CG5`) zorlar; doğrusal veya döngüsel iş akışı aşamalarını her Domain Pack kendi bildirir. | `ADR-001`, `ADR-003` |
| **P2** | **İki-Depolu Yalın Evrim ve Dil-Parametreli Çekirdek** | Mevcut `tubitak-2209a-kit` Faz 0 hotfix ile güvenilir LTS dalında (`v0.1.1` / `v0.1-tubitak-2026`) dondurulur; yeni bağımsız **`research-intel`** deposunda Faz 1 Yalın MVP (`v1.0.0`, 2–3 hafta) yalnızca kanıtlanmış çekirdek ile açılır. `workspace.json:locale` (`"tr"` \| `"en"`) ile çekirdek Türkçe-kilitli olmaz. | `ADR-002`, `ADR-003`, `ADR-014` |
| **P3** | **Yalın Dosya-Öncelikli Kanonik Depo & Aşamalı İndeksleme** | Chroma *Context Rot* (2025, 18 model) uzun sohbette kalite düşüşünü kanıtlar `[DOĞRULANMIŞ]`. Durum Git-izlenen yalın JSON/JSONL dosyalarında (`workspace.json`, `state/workflow.json`, `catalog.json`, `evidence.jsonl`, `claims.jsonl`, düz PROV-O uyumlu `provenance.jsonl`) yaşar; Faz 1'de `<500` kaynak için **bellek-içi Türkçe-katlamalı arama** (`<5 ms`), Faz 2'de `>500` kaynakta atılabilir SQLite+FTS5 açılır. | `ADR-008`, `ADR-012` |
| **P4** | **Fail-Closed Güvenlik + Şeffaf Kademeli Kanıt Modeli** | OpenScholar (*Nature* Şub 2026) ham LLM'lerde %78–90 atıf halüsinasyonu raporlar `[DOĞRULANMIŞ]`. `RETRACTED_BLOCKED` ve `UNVERIFIED_BLOCKED` daima **Fail-Closed (çıkış 4)** engellenir; doğrulanmış gerçek kaynaklar ise erişim gerçekliğine göre şeffaf kademelere (`L1_FULLTEXT_SPAN`, `L2_ABSTRACT_ONLY`, `L3_METADATA_CITED`) ayrılır. Katman B entailment bağlamı yalıtılmış izole host alt-ajanıyla çalışır. | `ADR-009`, `ADR-010` |
| **P5** | **Global-Varsayılan 12 Odaklı Skill & Sıfır-Symlink 3-Host Paritesi** | Kullanıcı araştırma depoları kopyalanmış motor skill'leriyle kirletilmez: varsayılan **`ri install-skills --global`** 12 birleştirilmiş skill'i (9 Çekirdek + 3 Pack #1, `references/*.md` kademeli yüklemeli, 5 güvenli frontmatter alanı) `~/.agents/skills/` + fiziksel ayna `~/.claude/skills/` altına kurar; ekip reposu için isteğe bağlı `ri sync-adapters --local` sunulur. | `ADR-004`, `ADR-005`, `ADR-006`, `ADR-007` |
| **P6** | **MIT Lisans Hijyeni, Python `>=3.11` (3.14 Uyumlu) ve Gizlilik-Temiz İz** | Çekirdek `requires-python = ">=3.11"` ile Python 3.14'te doğrudan çalışır (`pypdfium2` Apache-2.0 + `pdfplumber` MIT); Docling ONNX'in `<3.14` tekerlek kısıtı yalnızca Faz 2 opsiyonel `--extra parse` eklentisine yalıtılır. `PyMuPDF` (AGPL-3.0) ve `MinerU` (ticari koşullu non-OSI lisans — `EXT-05`) çekirdekten kalıcı dışlıdır. | `ADR-011`, `ADR-012` |

---

## 2. Yüksek Düzey Sistem Mimarisi ve İki-Depolu Topoloji

Sistem, **Faz 1 Yalın Çekirdek MVP**'yi aşırı mühendislikten arındırırken **Faz 2** ve **Faz 3 (koşullu)** genişlemelerine temiz kancalar bırakan beş katmanlı bir topoloji izler `[MİMARİ KARAR: ADR-001..ADR-014]`.

### 2.1 Genel Sistem ve Katman Diyagramı (v2.0)

```mermaid
flowchart TD
    subgraph L2["Katman 2: Host-Yerli Ajanik Katman (Akil Yurutme ve Sentez)"]
        CC["Claude Code\nCLAUDE.md + ~/.claude/skills/\n(Faz 2 ops. .claude/agents/)"]
        CX["OpenAI Codex\nAGENTS.md + ~/.agents/skills/\n(Faz 2 ops. .codex/agents/)"]
        AG["Google Antigravity\nAGENTS.md + ~/.agents/skills/\n(Faz 2 ops. .agents/agents/)"]
    end

    subgraph SURFACE["Arac ve Skill Yuzeyi (12 Odakli Skill · CLI-First)"]
        CLI["ri CLI (uv run ri cmd --json · --input/stdin)\nPydantic v2 Cikis Sozlesmesi"]
        SKDIST["Global-Varsayilan Skill Dagitim\nri install-skills --global (ops. --local)\n9 Cekirdek + 3 Pack #1 Skill"]
        MCP["Faz 3 Kosullu Ince MCP 2026-07-28\n(3-5 kaba taneli arac + ops. MCP Apps ui://)"]
    end

    subgraph L1["Katman 1: Deterministik Python Cekirdegi (research-intel · Sifir LLM)"]
        CG["5 Cekirdek Yetenek Kapisi (CG1-CG5)\nstate/workflow.json (Dogrusal Olmayan)"]
        DISC["Faz 1 Zero-Key Day-1 Kesif\nCrossref · EPMC · arXiv · Offline RW · ops. OpenAlex\n(Faz 2: TR Dizin · DergiPark OAI · YOK HITL · S2)"]
        VER["Katman A Dogrulama ve Kademeli Kanit\nRETRACTED/UNVERIFIED exit 4\nL1_FULLTEXT_SPAN · L2_ABSTRACT_ONLY · L3_METADATA_CITED"]
        ING["MIT-Temiz Belge Ayristirma (Python >=3.11)\nFaz 1: JATS XML -> pypdfium2 + pdfplumber\n(Faz 2 --extra parse: Docling ONNX <3.14)"]
        KNOW["Yalin Bilgi, Arama ve Provenance\nCSL-JSON · CESA JSONL · Duz PROV-O · Locale TR/EN\nFaz 1: Bellek-ici TR arama | Faz 2: SQLite+FTS5"]
        ENT["Katman B Entailment Koprusu\nri audit prepare-entailment / record-entailment"]
    end

    subgraph PACKS["Bildirimci Domain Pack Katmani (packs/pack-id/)"]
        P1["packs/tubitak-2209a/ (Pack #1 - Faz 1)\npack.json (2209-A asamalari) · rules · templates · 3 skill · validators"]
        P2["Faz 2 Pack'ler\nliterature-review · journal-article · thesis · grant-proposal"]
    end

    subgraph STORE["Temiz Kullanici Arastirma Calisma Alani (ri init --pack id)"]
        GIT["Git-Izlenen Kanonik Depo (0 Kopya Motor Skill)\nAGENTS.md · CLAUDE.md · workspace.json (locale)\nstate/workflow.json · sources/catalog.json\nknowledge/{evidence,claims}.jsonl · logs/provenance.jsonl"]
        DERIVED["Git-Disi Calisma Katmani (.research/)\ncache/ (anahtarsiz) · entailment/ · traces/ · tmp/\n(Faz 2 >500 kaynak: index.db SQLite+FTS5)"]
    end

    CC --> CLI
    CX --> CLI
    AG --> CLI
    SKDIST --> CC
    SKDIST --> CX
    SKDIST --> AG
    CC -. "Faz 3 kosullu" .-> MCP
    CX -. "Faz 3 kosullu" .-> MCP
    AG -. "Faz 3 kosullu" .-> MCP
    MCP --> L1
    CLI --> L1
    P1 --> CG
    P1 --> SKDIST
    P2 -.-> CG
    L1 --> GIT
    L1 --> DERIVED
```

### 2.2 İki-Depolu Ayrım ve Global-Varsayılan Skill Dağıtım Akışı

v2.0 sözleşmesi iki kritik sürtünmeyi tek seferde çözer: (1) eski `tubitak-2209a-kit` deposunu bozmadan güvenilir `v0.1-tubitak-2026` LTS dalına sabitleyip yeni temiz **`research-intel`** motor deposunu başlatır (`ADR-002`, `ADR-014`); (2) kullanıcı araştırma projelerine her seferinde onlarca skill dosyası kopyalamak yerine **global-varsayılan skill kurulumunu** (`ri install-skills --global`) benimser (`ADR-004`) `[MİMARİ KARAR]`:

```mermaid
flowchart LR
    subgraph LEGACY["Mevcut Repo: tubitak-2209a-kit"]
        LTS["Faz 0 Hotfix (2-3 gun)\nv0.1.1 + v0.1-tubitak-2026 LTS\nBUG-01..07 + curl/PS1 + testler"]
    end

    subgraph ENGINE["Yeni Bagimsiz Motor Deposu: research-intel (v1.0.0+)"]
        PKG["src/research_intel/ (CLI: ri)\nMIT · requires-python >=3.11"]
        ESK[".agents/skills/ (12 Kanonik Skill)\nve .claude/skills/ (CI Fiziksel Ayna)\n9 Cekirdek + 3 Pack #1"]
        EPACK["packs/tubitak-2209a/ (Pack #1)\npack.json · rules · templates · skills · validators"]
        EROLES["Faz 2 Opsiyonel: specs/roles/*.yaml\n(3-Hedefli Rol Derleyici)"]
    end

    subgraph GLOBAL["Kullanici Makinesi Global Skill Kokleri (Varsayilan)"]
        G_AG["~/.agents/skills/ (12 Duz Skill)\nAntigravity + Codex Okur"]
        G_CL["~/.claude/skills/ (Fiziksel Ayna)\nClaude Code Okur (Sifir Symlink)"]
    end

    subgraph WORKSPACE["Temiz Kullanici Calisma Alani (ri init --pack id)"]
        W_INST["AGENTS.md (<=200 satir, <=16KB)\nCLAUDE.md ('@AGENTS.md')\n(0 Kopya Motor Skill!)"]
        W_DATA["workspace.json (locale: tr|en) · state/workflow.json\nsources/catalog.json · knowledge/{evidence,claims}.jsonl\nlogs/provenance.jsonl · analysis/ · outputs/"]
        W_OPT["Opsiyonel (--local): .agents/skills/ + .claude/skills/\n(Kendine yeten ekip reposu icin)"]
    end

    LTS -. "ri migrate-legacy" .-> W_DATA
    PKG --> W_DATA
    ESK -- "ri install-skills --global" --> G_AG
    ESK -- "Fiziksel Kopya" --> G_CL
    EPACK --> ESK
    ESK -. "ri sync-adapters --local" .-> W_OPT
    EROLES -. "Faz 2 opsiyonel" .-> W_OPT
```

---

## 3. Kanonik Dizin Düzenleri (Motor Deposu vs. Temiz Kullanıcı Çalışma Alanı)

### 3.1 Bağımsız Motor Deposu (`research-intel`)

```text
research-intel/
├── pyproject.toml                       # MIT, requires-python = ">=3.11", [project.scripts] ri = "research_intel.cli:main"
│                                        # Opsiyonel gruplar (Faz 2): [parse] docling[onnxruntime] (<3.14), [semantic] sqlite-vec
├── AGENTS.md                            # Motor gelistirme talimati (<=200 satir, <=16 KB, kanonik)
├── CLAUDE.md                            # Ince kopru: yalniz "@AGENTS.md" (sifir symlink)
├── .agents/
│   └── skills/<flat-name>/              # Kanonik 12 aktif skill (1-duzey duz, 5-alan frontmatter, <=24 KB + references/*.md)
├── .claude/
│   └── skills/<flat-name>/              # .agents/skills/ CI-kapili fiziksel aynasi (CI-G1..CI-G8, sifir symlink)
├── src/research_intel/
│   ├── cli/                             # Tek tip CLI (ri <cmd> --json, --input/stdin PS 5.1 UTF-8 guvenligi)
│   ├── core/
│   │   ├── text_folding.py              # Tek kaynak Turkce I/i/I/i + cok-dilli normalizasyon & bellek-ici arama (<5 ms)
│   │   ├── markdown_ops.py              # Tek Markdown bolumleyici, pipe-tablo & kurum-takma-adli atif cikarici (BUG-04/07)
│   │   ├── schemas/                     # Pydantic v2 modelleri -> JSON Schema Draft 2020-12
│   │   ├── capability_gates.py          # 5 dogrusal olmayan Cekirdek Yetenek Kapisi (CG1..CG5) + state/workflow.json
│   │   ├── discovery/                   # Faz 1: Crossref, EPMC, arXiv, Offline RW, ops. OpenAlex | Faz 2: TR Dizin, OAI-PMH, YOK HITL, S2
│   │   ├── verification/                # Katman A uzlastirma, Preprint->VoR, Retraction Watch, L1/L2/L3 kademeli kanit & span/sayi
│   │   ├── ingestion/                   # DocumentParser: Faz 1 JATS XML -> pypdfium2+pdfplumber | Faz 2 --extra parse Docling ONNX
│   │   ├── knowledge/                   # CSL-JSON catalog, CESA JSONL, duz PROV-O provenance.jsonl, export (ai-disclosure, prov-jsonld, bib)
│   │   ├── index/                       # Faz 1 bellek-ici arama; Faz 2 (>500 kaynak) SQLite+FTS5; Faz 2B/3 ops. sqlite-vec
│   │   ├── entailment_bridge.py         # Katman B prepare-entailment / record-entailment (sifir LLM cagrisi!)
│   │   ├── audit/                       # Tutarlilik, dil-parametreli writing-{tr,en}.json lint, synthetic_leak bekcisi
│   │   ├── stats.py & figstyle.py       # Korunan cekirdek istatistik & 4'lu (PNG+SVG+CSV+JSON) grafik kutuphanesi
│   │   └── rendering/                   # OOXML/DOCX motoru, PDF/A & pdf_check; Faz 2 Pandoc --citeproc & Zotero/Obsidian
│   ├── packs/                           # Bildirimci Domain Pack yukleyici, pack workflow motoru, PackValidator arayuzu
│   ├── adapters/                        # ri install-skills --global, ri sync-adapters --local/--check, ri migrate-legacy, (Faz 2) role compiler
│   └── mcp_server.py                    # (Faz 3 kosullu) 3-5 kaba taneli aracli ince MCP 2026-07-28 sarmalayici
├── rules/                               # Dil-parametreli cekirdek kurallar: writing-tr.json, writing-en.json
├── specs/roles/                         # (Faz 2 opsiyonel) Notr YAML rol tanimlari -> 3-hedefli derleyici (ADR-007)
├── packs/
│   └── tubitak-2209a/                   # Pack #1 (Faz 1 zorunlu)
│       ├── pack.json                    # Manifest + 2209-A workflow asamalari + section_equivalence_map (BUG-07)
│       ├── rules/                       # 2209a-2026.json (Baslik marka taramasi dahil - BUG-05), writing-lint-2209a.json
│       ├── templates/                   # proposal.md, tybs-application.md, official-report-template.docx (T07), permissions/
│       ├── skills/                      # 3 odaklı skill: tubitak-2209a-prepare-proposal, -prepare-final-report, -sync-call-rules
│       ├── checklists/                  # requirements-checklist.md, tybs-screens.md, writing-guide.md, rubric-2209a.json
│       └── validators/                  # tybs_validator.py (BUG-01/05), call_watch.py, sample_report.py
└── tests/                               # Faz 1: L1 (pytest+respx/VCR) + pure-pytest Adversarial | Faz 2: Promptfoo L2 + Inspect AI L3 + 3-Host Parite
```

### 3.2 Temiz Kullanıcı Araştırma Çalışma Alanı (`ri init --pack <id>`)

Varsayılan modda (`ri install-skills --global`) kullanıcı araştırma reposunda **sıfır kopyalanmış motor skill'i** bulunur; çalışma alanı yalnızca araştırmacının kendi verilerini ve ince talimat köprüsünü taşır `[MİMARİ KARAR: ADR-004]`:

```text
my-research-project/
├── AGENTS.md                            # Calisma alani anayasasi & aktif pack ozeti (<=200 satir, <=16 KB)
├── CLAUDE.md                            # Yalniz "@AGENTS.md" (sifir symlink)
├── workspace.json                       # Proje manifesti: locale ("tr"|"en"), active_pack, pack_config, hedefler (Pydantic v2)
├── state/workflow.json                  # 5 Cekirdek Yetenek Kapisi (CG1..CG5) + pack_stage (aktif pack is akisi durumu)
├── sources/
│   ├── catalog.json                     # Kanonik CSL-JSON + dogrulama / retraction / VoR / evidence_tier (L1|L2|L3) / SHA-256
│   ├── library.bib                      # Turetilmis BibTeX/BibLaTeX ciktisi (elle duzenlenmez)
│   └── pdfs/                            # Yerel PDF & JATS XML belgeleri (varsayilan .gitignore telif kurali)
├── knowledge/
│   ├── evidence.jsonl                   # Eklemeli EvidenceUnit + SourceSpan + evidence_tier (L1_FULLTEXT_SPAN / L2 / L3)
│   ├── claims.jsonl                     # Atomik Claim + modality + scope_caveats + evidence_links + Layer B entailment
│   └── synthesis/                       # Tematik sentez notlari, bosluk haritasi (Obsidian uyumlu Markdown)
├── analysis/                            # Tekrarlanabilir analiz betikleri, data-dictionary, sentetik veri bekcisi
├── outputs/                             # Taslaklar, nihai raporlar (MD/DOCX/LaTeX/PDF), tablolar, 4'lu figurler
├── logs/
│   ├── provenance.jsonl                 # Git-izlenen, gizlilik-temiz duz PROV-O JSONL -> ri export ai-disclosure / prov-jsonld
│   ├── decisions.md                     # Metodolojik ve mimari karar gunlugu
│   └── open-questions.md                # Acik sorular ve danisman onay maddeleri
├── .research/                           # (.gitignore'da) Tamamen atilabilir & yeniden uretilebilir katman
│   ├── cache/                           # Anahtarsiz HTTP API onbellegi + yerel Retraction Watch CSV
│   ├── entailment/                      # Layer B prepare-entailment / record-entailment gecici paketleri
│   ├── traces/                          # Ham ajan oturum izleri ve debug gunlukleri (Git'e asla girmez)
│   ├── tmp/                             # Gecici PDF render PNG'leri vb. (BUG-09 sizintisi onlenir)
│   └── index.db                         # (Faz 2, >500 kaynak) SQLite + FTS5 [+ Faz 2B/3 ops. sqlite-vec]
└── [.agents/skills/ & .claude/skills/]  # YALNIZ istege bagli `ri sync-adapters --local` calistirilirsa (ekip reposu)
```

---

## 4. Çekirdek Yetenek Kapıları (`CG1`–`CG5`) ve Dil-Parametreli Domain Pack Sözleşmesi (`ADR-001`, `ADR-003`)

v1 tasarımındaki doğrusal 8 aşamalı (`S0`→`S8_READY_FOR_ADVISOR`) çekirdek durum makinesi TÜBİTAK 2209-A'ya özgü bir şelale varsayımı taşıdığı için sistematik derleme (döngüsel PRISMA) veya dergi makalesi (*revise-and-resubmit*) akışlarına uymuyordu. v2.0 mimarisi bu iki sorumluluğu kesin biçimde ayırır `[MİMARİ KARAR]`:

### 4.1 Beş Doğrusal Olmayan Çekirdek Yetenek Kapısı (`state/workflow.json:capability_gates`)

| Kapı Kimliği | Doğrulanabilir Bilimsel Garanti (Alan-Bağımsız) | Fail-Closed Bloklama Koşulu |
| :--- | :--- | :--- |
| **`CG1_WORKSPACE_VALID`** | `workspace.json` (`locale: "tr" \| "en"`, `active_pack`) ve aktif `pack.json` Pydantic v2 şemasına uyar. | Geçersiz şema, tanımsız pack veya eksik zorunlu proje alanı. |
| **`CG2_SOURCES_VERIFIED`** | Aktif kanıt havuzundaki tüm kaynaklar Katman A'dan geçmiş, retraction/VoR denetimini tamamlamış ve şeffaf kanıt kademesi (`L1`/`L2`/`L3`) atanmıştır. | `RETRACTED_BLOCKED` veya `UNVERIFIED_BLOCKED` kaynağın havuzda yer alması (**çıkış 4**; meta-araştırma `--allow-retracted-as-subject` istisnası hariç). |
| **`CG3_EVIDENCE_LINKED`** | `knowledge/evidence.jsonl` içindeki her birim doğrulanmış bir `source_id`'ye bağlıdır; `L1_FULLTEXT_SPAN` birimleri belgede deterministik çıpalanmıştır; `L2`/`L3` birimleri açıkça etiketlidir. | Yetim kanıt, bozuk `L1` pasaj çıpası veya `L2`/`L3` kaynağın `L1` tam-metin kanıtı gibi sunulması. |
| **`CG4_CLAIMS_AUDITED`** | `knowledge/claims.jsonl` içindeki iddialar kanıtla destekli, Katman B izole entailment denetiminden geçmiş, çapraz-belge sayıları tutarlı ve sentetik veri sızıntısı (`ADV-05`) sıfırdır. | Çözülmemiş `OVERREACH`/`CONTRADICTED`/`UNSUPPORTED_NEI`, yetim iddia veya `synthetic_leak`. |
| **`CG5_PACK_VALIDATED`** | Etkin Domain Pack'in `rules/` ve `validators/` kapıları ile `ri export ai-disclosure` üretimi ve çıktı/PDF kontrolleri geçmiştir. | Herhangi bir pack kuralı ihlali (ör. 2209-A `"Başlık"` marka yasağı, çift-biçimli DOI kapısı, takvim %100 toplamı, T07 boş bölüm). |

### 4.2 Domain Pack Workflow & Dil-Parametreli Kural Sözleşmesi

- **Pack-Tanımlı İş Akışı (`state/workflow.json:pack_stage`):** Her `packs/<pack-id>/pack.json` isteğe bağlı kendi aşama grafını bildirir:
  - **`packs/tubitak-2209a/` (Pack #1, Faz 1):** `scoping → discovery → proposal → tybs_check → advisor_review → execution → final_report` (her geçiş ilgili `CG1`–`CG5` önkoşullarına bağlanır).
  - **`packs/literature-review/` (Faz 2):** Döngüsel PRISMA 2020 (`protocol ↔ search ↔ screen ↔ extract ↔ synthesize`).
  - **`packs/journal-article/` (Faz 2):** Döngüsel IMRaD + hakem yanıtı (`draft → audit → submit ↔ revise_and_resubmit`).
  - **`packs/thesis/` & `packs/grant-proposal/` (Faz 2):** Enstitü/YÖK tez ve 1001/Horizon fon akışları.
- **Dil-Parametreli Çekirdek (`workspace.json:locale`):** Çekirdek hiçbir zaman Türkçe'ye kilitlenmez. `locale: "tr"` iken `rules/writing-tr.json` ve `write-and-publish-manuscript/references/style-tr.md`; `locale: "en"` iken `rules/writing-en.json` ve `references/style-en.md` yüklenir.
- **Pack #1 (`packs/tubitak-2209a/`) 6 Bileşeni:** `pack.json` (`section_equivalence_map` ile `BUG-07` kalıcı çözümü), `rules/` (`2209a-2026.json` `"Başlık"` marka taramasıyla `BUG-05` çözümü + temizlenmiş `writing-lint-2209a.json`), `templates/` (`proposal.md`, `tybs-application.md`, `official-report-template.docx` T07, `permissions/`), `skills/` (**3 odaklanmış skill:** `tubitak-2209a-prepare-proposal`, `tubitak-2209a-prepare-final-report`, `tubitak-2209a-sync-call-rules`), `checklists/` (`requirements-checklist.md`, `tybs-screens.md`, `writing-guide.md`, `rubric-2209a.json`) ve `validators/` (`tybs_validator.py` `BUG-01`/`05` düzeltilmiş, `call_watch.py`, `sample_report.py`).

---

## 5. Bileşen Sorumluluk Matrisi (v2.0)

| Bileşen | Faz | Katman | Tekil Sorumluluk | Yasak Sorumluluk | Bağlı ADR |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **`cli/` (`ri`)** | F1 | K1 | Tek tip `ri <cmd> --json`, `--input`/`stdin` PowerShell 5.1 UTF-8 güvenliği, standart çıkış kodları (`0`/`1`/`2`/`4`) | LLM API çağırmak; PowerShell tırnak kırılmasına açık ham JSON CLI argümanı zorunlu kılmak | `ADR-002`, `ADR-006` |
| **`core/text_folding.py` & `markdown_ops.py`** | F1 | K1 | Tek kaynak Türkçe `İ/i/I/ı` katlama, bellek-içi arama (`<5 ms` / `<500` kaynak), anlamsal bölüm eşleme (`BUG-07`), pipe-tablo ve kurum-takma-adlı atıf çıkarıcı (`BUG-04`) | Kurum/çağrı bölüm numaralarını sabit kodlamak; yalnız Türkçe varsaymak | `ADR-002`, `ADR-008`, `ADR-014` |
| **`core/capability_gates.py`** | F1 | K1 | `CG1`–`CG5` doğrusal olmayan yetenek kapıları + aktif pack'in `pack_stage` kaydı (`state/workflow.json`) | Çekirdeğe 2209-A'ya özgü `S8_READY_FOR_ADVISOR` veya doğrusal şelale gömmek | `ADR-001`, `ADR-003` |
| **`core/discovery/`** | F1→F2 | K1 | **F1 (Zero-Key Day-1):** Crossref Polite (`mailto`), Europe PMC, arXiv, Offline Retraction Watch + opsiyonel ücretsiz OpenAlex (`SecretStr`+`sanitize_url()`+Bearer). **F2:** TR Dizin (`>=2s`+CSV/XLS), DergiPark OAI-PMH, YÖK Tez kesin HITL, Semantic Scholar (`batch`) | YÖK Tez / DergiPark HTML scraping veya CAPTCHA atlama; API anahtarını URL/cache/`stderr`'e yazma (`BUG-02`) | `ADR-010`, `ADR-012` |
| **`core/verification/`** | F1 | K1 | Katman A uzlaştırma, Preprint→VoR, Offline Retraction Watch (`RETRACTED_BLOCKED` çıkış 4), kademeli kanıt (`L1_FULLTEXT_SPAN` / `L2_ABSTRACT_ONLY` / `L3_METADATA_CITED`), span/sayı çıpalama, ağ hatasını `NETWORK_UNAVAILABLE` ayırma (`BUG-03`) | Geçici ağ/timeout hatasını `CONFLICT` saymak; `L2`/`L3` kaynağı `L1` gibi göstermek | `ADR-009`, `ADR-010` |
| **`core/ingestion/`** | F1→F2 | K1 | **F1 (`>=3.11`, 3.14 uyumlu):** Tier 0 JATS XML → Tier 1 `pypdfium2` (Apache-2.0) + `pdfplumber` (MIT). **F2 (`--extra parse`):** IBM Docling ONNX (MIT, `<3.14` yalnızca extra'da) | `PyMuPDF` (AGPL-3.0) veya `MinerU` (ticari koşullu non-OSI — `EXT-05`) çekirdeğe sokmak; çekirdeği `<3.14` ile kilitlemek | `ADR-011` |
| **`core/knowledge/` & `index/`** | F1→F2 | K1 | CSL-JSON `catalog.json`, CESA `evidence.jsonl`/`claims.jsonl`, düz PROV-O uyumlu `logs/provenance.jsonl`, `ri export ai-disclosure --format tubitak-uyz\|ieee\|elsevier\|generic` ve ops. `ri export prov-jsonld`. **F1:** bellek-içi arama; **F2:** `.research/index.db` SQLite+FTS5 (`>500` kaynak) + opt-in `sqlite-vec` (`>2.000` belge) | Zorunlu JSON-LD `@context` hamallığı; ham prompt/PII/API anahtarını `provenance.jsonl`'a yazmak; `index.db`'yi kanonik yapmak | `ADR-008`, `ADR-012` |
| **`core/entailment_bridge.py`** | F1 | K1↔K2 | `ri audit prepare-entailment` (minimal bağlam-yalıtımlı paket) ve `ri audit record-entailment` (Pydantic v2 doğrulama) | Python içinden doğrudan LLM API çağırmak (çifte orkestrasyon yasağı) | `ADR-001`, `ADR-009` |
| **`core/audit/` & `rendering/`** | F1→F2 | K1 | Dil-parametreli yazım lint (`writing-{tr,en}.json`), çapraz-belge tutarlılık, `synthetic_leak`, `stats`/`figstyle` 4'lü çıktı, OOXML/DOCX & `pdf_check`; **F2:** Zotero/Obsidian/Pandoc `--citeproc` | Kişisel kalıntılar (`KL Body`, `N≥450`, `site`) veya sabit T07 etiketleri gömmek | `ADR-003`, `ADR-014` |
| **`packs/` & `adapters/`** | F1→F2 | K1 | Domain Pack yükleyici, `ri install-skills --global`, `ri sync-adapters --local/--check`, `ri migrate-legacy`; **F2:** opsiyonel 3-hedefli rol derleyici (`specs/roles/*.yaml`) ve Agent Plugins v1.0.0 + `.claude-plugin/` paketleyici | Symlink üretmek, 5 alan dışı frontmatter yazmak, kullanıcı verisini ezmek | `ADR-003`, `ADR-004`, `ADR-005`, `ADR-007` |
| **`mcp_server.py`** | F3 *(Koşullu)* | Adaptör | Tetikleyici karşılandığında 3–5 kaba taneli araçlık ince MCP `2026-07-28` sarmalayıcısı + opsiyonel MCP Apps `ui://` | Faz 1–2 önkoşulu olmak; iş mantığını çekirdekten kopyalamak | `ADR-006` |

---

## 6. Uçtan Uca Kademeli Kanıt, Entailment ve Güvenlik Sınırları

```mermaid
sequenceDiagram
    autonumber
    participant User as Arastirmaci (HITL)
    participant Host as Katman 2: Host Ana Ajan (CC / Codex / AGY)
    participant CLI as Katman 1: ri CLI (Python Cekirdek - Sifir LLM)
    participant Ext as Dis API ve PDF (Guvenilmez Veri Alani)
    participant Verif as Katman 2: Izole Dogrulayici Alt-Ajan (Taze Baglam)
    participant Store as Git Kanonik Depo vs .research/ (Git-Disi)

    User->>Host: Arastirma sorusu / yerel PDF / onay
    Host->>CLI: ri discover / ri verify / ri ingest --json
    Note over CLI,Ext: Zero-Key Day-1 (Crossref/EPMC/arXiv/RW) + ops. OpenAlex (SecretStr + sanitize_url - BUG-02)
    CLI->>Ext: API sorgusu / JATS XML / yerel PDF
    Ext-->>CLI: Ham JSON / XML / PDF (potansiyel ADV-08 prompt injection)
    CLI->>CLI: Katman A Uzlastirma + Preprint-VoR + Offline Retraction Watch + Kademe Atama
    alt RETRACTED veya Dogrulanamadi
        CLI-->>Host: FAIL-CLOSED exit 4 (RETRACTED_BLOCKED / UNVERIFIED_BLOCKED)
    else Dogrulandi (L1_FULLTEXT_SPAN / L2_ABSTRACT_ONLY / L3_METADATA_CITED)
        CLI->>Store: catalog.json + evidence.jsonl + duz PROV-O provenance.jsonl (Git)
        CLI->>Store: .research/cache/ (anahtarsiz) (Git-disi)
        CLI-->>Host: Yapisal JSON ozet + kademe + CG2/CG3 durumu
    end

    Host->>CLI: ri claim add (yalniz dogrulanmis kaynak + kademe siniriyla)
    Host->>CLI: ri audit prepare-entailment --json
    CLI->>Store: .research/entailment/batch.json (claim + quote/tier + limitations, veri sinirli)
    CLI-->>Host: Paket yolu (sifir sohbet gecmisi)

    Host->>Verif: Izole alt-ajan baslat (taze baglam, yazar gecmisi YOK)
    Verif->>Verif: Entailment ve Overreach siniflandirmasi (L2/L3 asiri iddia korumasi dahil)
    Verif->>CLI: ri audit record-entailment --input result.json
    CLI->>CLI: Pydantic v2 dogrulama + CG4/CG5 kapisi
    CLI->>Store: claims.jsonl guncelle + logs/provenance.jsonl (duz PROV-O)
    CLI-->>User: ri export ai-disclosure --format tubitak-uyz|ieee|elsevier|generic
```

---

## 7. Güvenlik, Lisans, Gizlilik (KVKK) ve Etik/ÜYZ Tehdit Modeli (`GAP-01`)

Beş sert güven sınırı (*trust boundaries*) mimari düzeyde kilitlenmiştir `[MİMARİ KARAR]`:

| Güven Alanı | Tehdit / Doğrulanmış Kanıt | Mimari Kontrol (Fail-Closed) | Doğrulama Kapısı |
| :--- | :--- | :--- | :--- |
| **1. Gizli Anahtar Hijyeni** | `BUG-02` (`tools/verify_source.py:114,123-129,137,140,193-202`): `OPENALEX_API_KEY` hem disk önbelleğine hem `stderr`'e sızıyor ve anahtar rotasyonunda önbelleği kırıyor `[DOĞRULANMIŞ]`. | API anahtarları yalnız ortam değişkeninden Pydantic `SecretStr` ile okunur; `sanitize_url()` önbellek hash'i, önbellek JSON'u, `stderr` ve `provenance.jsonl` öncesinde tüm gizli parametre/başlıkları soyar; OpenAlex'te `Authorization: Bearer` tercih edilir. | Faz 1 pure-`pytest` API anahtarı sızıntı testi (`cache/`, `stderr`, `provenance.jsonl` grep = 0). |
| **2. Dolaylı Prompt Injection (`ADV-08`)** | PDF tam metni/özeti veya API yanıtlarına gömülü talimat kaçırma saldırıları `[DOĞRULANMIŞ]`. | Katman A %100 deterministiktir (yapısal bağışıklık); Katman B güvenilmez metni açık veri zarfıyla (`untrusted_source_excerpt`) sarar; tüm alt süreçler `shell=False` çalışır. | Faz 1 pure-`pytest` zarf/atlatma testi; Faz 2 Promptfoo canlı red-team (`catch_rate >= 95%`, kritik bypass `0%`). |
| **3. Lisans ve API Kullanım Koşulu Hijyeni** | `PyMuPDF` (`AGPL-3.0`), `MinerU` (**MinerU Open Source License**: >100M MAU / >$20M/ay gelir ticari lisans + zorunlu çevrimiçi atıf + otomatik fesih — `EXT-05`), `Marker` ağırlıkları (`Modified Open RAIL-M`), Unpaywall ücretsiz anlık görüntü emekliliği (`EXT-03`), Retraction Watch GitLab'da bağımsız `CC BY 4.0` LICENSE dosyası yokluğu (`EXT-06`) `[DOĞRULANMIŞ]`. | Çekirdek ve opsiyonel `--extra parse` yalnız OSI-izinli paketler içerir (`pypdfium2`, `pdfplumber`, Faz 2 `docling[onnxruntime]`). `PyMuPDF` ve `MinerU` kalıcı olarak dışlanır. Retraction Watch CSV (Crossref & Retraction Watch/CSI atfıyla açık kamusal kaynak), S2, arXiv, ORCID, TR Dizin için "yalnız yerel önbellek" kuralı uygulanır; `sources/pdfs/` varsayılan `.gitignore`'dadır. | CI `CI-G8` SBOM/lisans izin listesi kapısı. |
| **4. KVKK ve Çift-Akışlı Gizlilik Ayrımı (`ADR-012`)** | Ham sohbet prompt'u, katılımcı kişisel verisi (6698 KVKK) veya API anahtarının Git geçmişine sızma riski `[DOĞRULANMIŞ]`. | **Git-izlenen `logs/provenance.jsonl`:** Düz PROV-O uyumlu olay şeması (yalnız varlık ID, SHA-256, etkinlik türü, araç/model sürümü, zaman damgası; serbest prompt/PII/anahtar Pydantic scrubber ile reddedilir). **Git-dışı `.research/{cache,traces,entailment,tmp}/` + `data/raw/`:** `.gitignore` ile kesin izole. | L1 Pydantic `ProvenanceEvent` PII/secret reddi testi + `.gitignore` sözleşme testi. |
| **5. Sandbox & Koşullu MCP Güvenliği (`ADR-006`)** | MCP `2026-07-28` yerel `stdio` sunucularında sandbox **yoktur**; Antigravity kullanıcı/workspace hook'ları **fail-open** çalışır `[DOĞRULANMIŞ]`. | Faz 1–2 %100 CLI-First (Codex MXC / Antigravity AppContainer / Claude sandbox içinde çalışma); tüm kapılar CLI + CI'da zorlanır. Faz 3 koşullu MCP açılırsa yerel araçlar `workspace_root` path-traversal kilidine bağlanır. | Path-traversal birim testleri + Windows sandbox uyumluluk kontrolleri. |

### 7.1 Düz PROV-O `logs/provenance.jsonl` → Çok-Biçimli AI Beyanı (`ri export`)

`logs/provenance.jsonl`, her satırda W3C PROV-O kavramlarıyla 1-e-1 eşleşen yalın bir JSON olayı saklar (zorunlu JSON-LD `@context` tekrarını önler):
- `ri export ai-disclosure --format tubitak-uyz|ieee|elsevier|generic`: Defterden otomatik olarak seçilen kurum/dergi biçiminde yapay zekâ kullanım ve insan doğrulama beyanı üretir.
- `ri export prov-jsonld`: İleri arşivleme veya harici W3C PROV-O araçlarıyla değişim gerektiğinde aynı defteri tam JSON-LD `@context` sarmalına dönüştürür.

---

## 8. Çapraz Belge İzlenebilirlik Haritası

| Konu | Yetkili Mimari Belge | Yapılandırılmış JSON (`v2.0.0`) |
| :--- | :--- | :--- |
| Mevcut Depo Analizi & 12 Bug Envanteri | [`01-current-state-analysis.md`](01-current-state-analysis.md) | [`json/current-state-audit.json`](json/current-state-audit.json) |
| Teknoloji & Ekosistem Karşılaştırmaları | [`02-research-and-tech-comparison.md`](02-research-and-tech-comparison.md) | [`json/tech-comparisons.json`](json/tech-comparisons.json) |
| **3-Platform Uyumluluk, Global Skills & Windows** | [`04-platform-compatibility-strategy.md`](04-platform-compatibility-strategy.md) | [`json/target-architecture.json`](json/target-architecture.json) |
| Yetenek Kapıları, 12 Skill & CLI Sözleşmeleri | [`05-agent-skill-tool-orchestration.md`](05-agent-skill-tool-orchestration.md) | — |
| Veri Modeli, Kademeli Kanıt & Düz PROV-O | [`06-data-model-and-provenance.md`](06-data-model-and-provenance.md) | [`json/data-model-schemas.json`](json/data-model-schemas.json) |
| Aşamalı Test Piramidi & Adversarial Paketler | [`07-testing-and-benchmark-strategy.md`](07-testing-and-benchmark-strategy.md) | [`json/evaluation-plan.json`](json/evaluation-plan.json) |
| Faz 0 LTS Hotfix, İki-Depolu Göç & `ri migrate-legacy` | [`08-migration-plan.md`](08-migration-plan.md) | [`json/migration-and-roadmap.json`](json/migration-and-roadmap.json) |
| Risk Kaydı, Teknik Borç & Reddedilen Mimariler | [`09-risks-debt-and-alternatives.md`](09-risks-debt-and-alternatives.md) | [`json/risks-and-alternatives.json`](json/risks-and-alternatives.json) |
| Faz 0 → Faz 3 Önceliklendirilmiş Yol Haritası | [`10-prioritized-roadmap.md`](10-prioritized-roadmap.md) | [`json/migration-and-roadmap.json`](json/migration-and-roadmap.json) |
| **14 Mimari Karar Kaydı (`ADR-001`..`ADR-014`)** | [`adrs.md`](adrs.md) | [`json/adrs.json`](json/adrs.json) |
| Birleşik Doğrulanmış Kaynak Kaydı | [`references.md`](references.md) | [`json/references.json`](json/references.json) |
