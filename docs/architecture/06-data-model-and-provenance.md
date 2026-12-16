# Veri Modeli, Köken (Provenance) ve Bilgi Mimarisi (Sözleşme v2.0)

> **Belge Kodu:** `06-data-model-and-provenance` (Teslimat 6 · Sözleşme Sürümü: **v2.0**)  
> **İlgili ADR'ler:** `ADR-001`, `ADR-002`, `ADR-003`, `ADR-004`, `ADR-005`, `ADR-008`, `ADR-009`, `ADR-010`, `ADR-011`, `ADR-012`, `ADR-014`  
> **Eşlenik JSON Schema Draft 2020-12 Paketi:** [`json/data-model-schemas.json`](json/data-model-schemas.json)

---

## 1. Yalın İki Katmanlı Depolama Felsefesi (`ADR-002`, `ADR-008`, `ADR-012`)

Mevcut `tubitak-2209a-kit` deposundaki 5 yapısal veri boşluğu (`01-repo-audit`: şemasız JSON dosyaları, CSL-JSON uyumsuz `references.json`, Git'te diff alınamayan ikili kanonik `literature-matrix.xlsx`, iddia→pasaj→kaynak köken zinciri yokluğu ve `verify_source.py`'de `OPENALEX_API_KEY` sızıntısı [`BUG-02`]) v2.0 mimarisinde **yalın iki katmanlı depolama** ile çözülür:

1. **Katman 1 — Kanonik Doğruluk Kaynağı (*Git-Tracked Canonical Store*):** İnsan tarafından okunabilir, `git diff` ile satır satır denetlenebilir, sıfır satıcı kilitli, deterministik sıralı JSON, eklemeli (*append-only*) JSONL ve YAML frontmatter'lı düz Markdown dosyaları. Tüm modeller **Pydantic v2** ile doğrulanır ve **JSON Schema Draft 2020-12** (`BaseModel.model_json_schema()`) sözleşmesini tek kaynaktan dışa aktarır (`[CONFIRMED]`).
2. **Katman 2 — Tek Kullanımlık Çalışma Önbelleği ve Aşamalı Türetilmiş İndeks (`.research/`, `.gitignore` altında):**
   - **Faz 1 (Yalın MVP, `<500` kaynak):** Sıfır ek veritabanı dosyası — arama doğrudan kanonik JSON/JSONL üzerinde **bellek-içi Python + Türkçe `fold_tr()`** ile (`<5 ms`) çalışır. `.research/` altında yalnız gizli anahtardan arındırılmış HTTP önbelleği, çevrimdışı Retraction Watch CSV önbelleği, geçici entailment paketleri ve izler tutulur.
   - **Faz 2 (`>500` kaynak):** Tek komutla (`uv run ri index rebuild`) yeniden üretilebilen tek dosyalı **SQLite + FTS5** (`.research/index.db`) devreye girer.
   - **Faz 2B/3 (`>2.000` belge veya TR↔EN kavramsal boşluk):** İsteğe bağlı `--extra semantic` ile **`sqlite-vec`** hibrit araması açılır.

---

## 2. Temiz Kullanıcı Çalışma Alanı Düzeni (`ri init --pack <id>`)

Motor deposu (`research-intel`, paket `src/research_intel/`, CLI `ri`, `requires-python = ">=3.11"`) ile kullanıcı araştırma çalışma alanı kesin olarak ayrılır (`ADR-002`). **Global-Varsayılan Skill Dağıtımı (`ADR-004`)** sayesinde `uv run ri install-skills --global` 12 odaklanmış skill'i `~/.agents/skills/` + fiziksel ayna `~/.claude/skills/` altına kurar; böylece kullanıcı proje deposu **sıfır kopya motor skill'iyle** tertemiz kalır *(kendi kendine yeten takım depoları için isteğe bağlı `ri sync-adapters --local` bulunur)*:

```text
my-research-project/
├── AGENTS.md                        # Kanonik çalışma alanı talimatı (<=200 satır, <=16 KB; ADR-004)
├── CLAUDE.md                        # İnce köprü: yalnız `@AGENTS.md` (sıfır symlink; ADR-004)
│                                    # (Varsayılan: skill'ler global ~/.agents/skills/ & ~/.claude/skills/ altında!)
├── workspace.json                   # Proje kimliği, locale ("tr"|"en"), aktif Domain Pack, gizlilik politikası
├── state/
│   └── workflow.json                # Doğrusal-olmayan Çekirdek Yetenek Kapıları (CG1..CG5) + opsiyonel pack_stage
├── sources/
│   ├── catalog.json                 # Kanonik kaynak kataloğu (CSL-JSON + doğrulama/retraction/VoR/evidence_tier)
│   ├── pdfs/                        # Kullanıcının indirdiği/yerel OA veya HITL (YÖK Tez) PDF'leri
│   └── library.bib                  # Türetilmiş dışa aktarım (elle düzenlenmez; `ri export bib`)
├── knowledge/
│   ├── evidence.jsonl               # Eklemeli EvidenceUnit + evidence_tier + DocumentSpan (sayfa/bbox/xpath)
│   ├── claims.jsonl                 # Atomik Claim + modality + caveats + tier-overclaim & Katman B entailment
│   └── synthesis/                   # Obsidian-uyumlu tema sentezleri, kaynak notları ve concept_map.json
├── analysis/                        # Tekrarlanabilir Python analiz betikleri, veri sözlüğü, loglar
├── outputs/                         # Taslaklar, tablolar, şekiller, DOCX/LaTeX/PDF, tek yönlü XLSX export
├── logs/
│   ├── provenance.jsonl             # Git-izlenen, düz PROV-O uyumlu arındırılmış olay günlüğü -> oto ÜYZ/AI beyanı
│   ├── decisions.md                 # İnsan/ekip mimari ve metodolojik karar günlüğü
│   └── open-questions.md            # Açık araştırma ve danışman soruları (`- [ ]`)
└── .research/                       # (.gitignore'da — tek kullanımlık, yeniden üretilebilir)
    ├── cache/                       # Anahtarsız/arındırılmış HTTP API, Retraction Watch CSV & belge önbelleği
    ├── entailment/                  # `ri audit prepare-entailment` geçici bağlam-yalıtımlı paketleri
    ├── traces/                      # Ham oturum/eval izleri (Git'e girmez; ADR-012)
    ├── index.db                     # (Faz 2, >500 kaynak) SQLite + FTS5 [+ Faz 2B/3 opt-in sqlite-vec]
    └── tmp/                         # Geçici derleme ve görsel doğrulama artıkları
```

---

## 3. Kanonik Veri Standartları, Dil Parametrizasyonu ve Göç Köprüsü

| Veri Katmanı | v2.0 Kanonik Standart | Türetilmiş / İkincil Çıktılar | Mühendislik Gerekçesi (`[CONFIRMED]` + `[RECOMMENDATION]`) |
| :--- | :--- | :--- | :--- |
| **Çalışma Alanı & Dil (`workspace.json`)** | `locale: "tr" \| "en"` (zorunlu) | Aktif kural seçimi: `rules/writing-{tr,en}.json`, `references/style-{tr,en}.md` | Çekirdek Türkçe-sabit kilitlenmez (`ADR-003`); uluslararası İngilizce makale ile TÜBİTAK Türkçe öneri aynı çekirdeği paylaşır. |
| **Bibliyografi (`sources/catalog.json`)** | **CSL-JSON (`csl-data.json`)** gömülü `csl` + **`evidence_tier`** (`L1`/`L2`/`L3`) | `sources/library.bib`, RIS, TÜBİTAK/APA formatlı satırlar | Zotero, Better BibTeX ve Pandoc `--citeproc`'un ortak JSON standardı; kademeli kanıt modeli paywall/kitap/tez gerçekliğini şeffaf biçimde taşır. |
| **Kanıt ve İddia Defteri (`knowledge/*.jsonl`)** | **CESA (Claim-Evidence-Source-Artifact) + Discourse Graph** | `outputs/literature-matrix.xlsx` (tek yönlü insan inceleme export'u) | İkili kanonik `literature-matrix.xlsx` darboğazını kaldırır; satır-bazlı eklemeli JSONL ile paralel yazım ve temiz `git diff` sağlar. |
| **Köken İzlemesi (`logs/provenance.jsonl`)** | **Düz (*Flat*) W3C PROV-O Uyumlu JSONL** (zorunlu JSON-LD `@context` kalabalığı YOK) | `ri export prov-jsonld` (isteğe bağlı Linked Data), `ri export ai-disclosure --format tubitak-uyz\|ieee\|elsevier\|generic` | Her alan 1-e-1 W3C PROV-O kavramına (`Entity`, `Activity`, `Agent`, `used`, `wasGeneratedBy`, `wasDerivedFrom`) eşlenir; satır başı gereksiz `@context` yükü olmadan Git'te sade okunur (`ADR-008`, `ADR-012`). |
| **Yetenek Kapıları (`state/workflow.json`)** | Doğrusal-olmayan **Çekirdek Yetenek Kapıları (`CG1`–`CG5`)** + opsiyonel `pack_stage` | `ri status --json` | Çekirdek asla doğrusal alana özgü aşamalara (ör. 2209-A danışman/TYBS adımları) kilitlenmez; her Domain Pack kendi doğrusal veya döngüsel iş akışını bildirir (`ADR-001`, `ADR-003`). |
| **Şema Sözleşmesi** | **Pydantic v2 → JSON Schema Draft 2020-12** (`schema_version: "2.0.0"`) | `docs/architecture/json/data-model-schemas.json` | CLI (`--input`/`stdin` PowerShell 5.1 UTF-8 güvenli), L1 testler ve Domain Pack doğrulayıcıları tek şemadan beslenir; `BUG-06` mimari olarak kapanır. |

### 3.1 `ri migrate-legacy` Geriye Uyumluluk Köprüsü (`ADR-014` / `GAP-02`)
Mevcut `tubitak-2209a-kit` (`v0.1-tubitak-2026` LTS) kullanıcı çalışma alanları `uv run ri migrate-legacy --dry-run` → `--apply` ile yeni `research-intel` şemasına kayıpsız taşınır:
1. `project.json` → `workspace.json` (`locale: "tr"`, `active_pack: "tubitak-2209a"`, `pack_config` altında 2209-A alanları).
2. `sources/references.json` + `sources/verification/*.json` → `sources/catalog.json` (CSL-JSON + mevcut `VERIFIED`/`PARTIAL` geçmişi korunur; tam metin PDF yoksa `evidence_tier: "L2_ABSTRACT_ONLY"` veya `"L3_METADATA_CITED"`, retraction/VoR `pending_recheck` işaretlenir).
3. `sources/matrix-rows/*.json` (veya `literature-matrix.xlsx`) → `knowledge/evidence.jsonl` (eski satırlar `anchor_status: "legacy_unanchored"` etiketiyle korunur; yeni tam metin okununca `L1_FULLTEXT_SPAN` yükseltilir).
4. `logs/ai-use-log.md` → düz `logs/provenance.jsonl` özet girdilerine dönüştürülür; özgün dosya `legacy_backup/` altında saklanır.

---

## 4. Kademeli Kanıt Modeli ve Uçtan Uca Doğrulama Zinciri (`ADR-009`)

### 4.1 Kademeli Kanıt Modeli (*Tiered Evidence Model*) ve Fail-Closed Sınırları

Gerçek akademik çalışmalarda her kaynak açık erişimli tam metin PDF olarak elde edilemez (ödeme duvarlı makaleler, basılı kitaplar, mevzuat/standartlar, henüz indirilmemiş YÖK tezleri). v2.0 sözleşmesi bu gerçekliği halüsinasyona kapı açmadan **iki sert blok + üç şeffaf doğrulanmış katman** ile modeller:

| Durum / Katman (`evidence_tier`) | Anlamı ve Koşulu | Kapı Davranışı | İzin Verilen İddia Düzeyi |
| :--- | :--- | :--- | :--- |
| **`RETRACTED_BLOCKED`** | Çevrimdışı Retraction Watch CSV, Crossref `update-to` veya OpenAlex `is_retracted` tarafından geri çekilmiş işaretlenen kaynak. | **FAIL-CLOSED (çıkış kodu `4`)** — senteze/atıfa giriş kesin yasak *(yalnız meta-araştırma için `--allow-retracted-as-subject` insan onayıyla istisna)*. | Yok. |
| **`UNVERIFIED_BLOCKED`** | Varlığı hiçbir otorite API'de veya insan künye doğrulamasında teyit edilememiş, uydurma/çelişkili DOI veya çözümlenemeyen kaynak. | **FAIL-CLOSED (çıkış kodu `4`)** — kataloğa doğrulanmış olarak giremez. | Yok. |
| **`L1_FULLTEXT_SPAN`** | Doğrulanmış gerçek kaynak + yerel tam metin (Tier 0 JATS XML veya Tier 1/2 PDF) içinde `doc_sha256`, `page_no`, `bbox`/`xpath` ve `verbatim_quote` ile deterministik çıpalanmış kanıt. | **Geçer (`CG2` + `CG3`)** | Tam kapsamlı yöntem, istatistik, tablo, sınırlılık ve karşılaştırmalı sentez iddiaları. |
| **`L2_ABSTRACT_ONLY`** | Doğrulanmış gerçek DOI/kayıt + yalnız API/yayıncı özeti okunmuş (tam metin henüz işlenmemiş). | **Geçer (Aşırı-İddia Korumalı)** | Yalnız özet düzeyinde genel amaç/ana bulgu iddiası; tam metin gerektiren ayrıntılı yöntem/örneklem/alt-grup iddiası yazılırsa `tier_overclaim` uyarısı/engeli tetiklenir. |
| **`L3_METADATA_CITED`** | Doğrulanmış gerçek ödeme duvarlı makale, basılı kitap, resmî mevzuat/standart veya PDF bekleyen YÖK tezi; kullanıcı tarafından açıkça onaylanmış (`user_attestation`). | **Geçer (Şeffaf Etiketli — Asla `L1` ile Karıştırılmaz)** | Yalnız kavramsal/bağlamsal veya insanın bizzat doğruladığı atıf; otomatik PDF/pasaj çıpası varmış gibi raporlanamaz. |

### 4.2 Uçtan Uca Kanıt, Kapı ve Köken Akışı

```mermaid
flowchart LR
    S["Source (sources/catalog.json) · CSL-JSON + DOI/IDs"] --> V1["Katman A: Deterministik Kapı · Uzlaştırma + Preprint→VoR + Retraction"]
    V1 -->|RETRACTED veya UNVERIFIED| BLK["FAIL-CLOSED Çıkış 4 · Senteze Giriş Yasak"]
    V1 -->|L1 Tam Metin Mevcut| D["CanonicalDocument · Tier 0 JATS / Tier 1 pypdfium2+pdfplumber / Faz 2 Docling"]
    V1 -->|L2 Özet veya L3 İnsan Onaylı| E23["EvidenceUnit · L2_ABSTRACT_ONLY veya L3_METADATA_CITED"]
    D --> E1["EvidenceUnit (knowledge/evidence.jsonl) · L1_FULLTEXT_SPAN + doc_sha256 + page_no + bbox/xpath"]
    E1 --> A1["Deterministik Çıpa ve Sayı Kontrolü · 0 LLM: Alt-dizi + n/p/%/CI"]
    E23 --> A1
    A1 -->|CG2 + CG3 Geçti| C["Claim (knowledge/claims.jsonl) · statement + modality + caveats + tier"]
    C --> B1["Katman B: İzole Host Alt-Ajan · ri audit prepare-entailment → record-entailment"]
    B1 -->|SUPPORTED · CG4 Geçti| ART["Artifact (outputs/*) · Öneri / Makale / Tablo / Şekil"]
    B1 -->|OVERREACH / CONTRADICTED / NEI| REV["Revizyon veya Çıkarma Kapısı"]
    E1 -.-> P["logs/provenance.jsonl · Düz PROV-O Olay Defteri"]
    B1 -.-> P
    ART -.-> P
```

### 4.3 Katman A (Deterministik, 0 LLM) ve Katman B (İzole Host Entailment, `C-10`)

- **Katman A (`ri verify source` / `ri audit check-anchors`):**
  1. **Çok Kaynaklı Uzlaştırma (Zero-Key Day-1 + Anahtar Hijyeni):** Crossref Polite (`mailto`) + OpenAlex tekil lookup (`$0`; ücretsiz anahtarla tam keşif) + Europe PMC + arXiv + DataCite (+ Faz 2 Semantic Scholar, PubMed, TR Dizin, DergiPark OAI). Ağ hatası asla `CONFLICT` sayılmaz (`BUG-03` çözümü → `network_unavailable`).
  2. **Preprint ↔ VoR Çözümleme:** Crossref `relation["is-preprint-of"]` / `has-preprint` + OpenAlex `locations`/`ids` (`[CONFIRMED]`). Hakemli VoR varsa `superseded_by_vor` uyarısı ve yükseltme; bilinçli preprint kullanımında `peer_reviewed: false` zorunludur.
  3. **Çevrimdışı Retraction Watch + Canlı Çapraz Kontrol:** Crossref GitLab açık kamusal CSV (`gitlab.com/crossref/retraction-watch-data`; Crossref ve Retraction Watch / Center for Scientific Integrity atfıyla `[CORRECTED: EXT-06]`) yerel önbellekte tutulur; Crossref `update-to` ve OpenAlex `is_retracted` (`include_pulled=true`) ile çaprazlanır.
  4. **Pasaj, Sayı ve Sentetik Veri Çıpalaması:** `L1_FULLTEXT_SPAN` birimlerinde `verbatim_quote` metni, `n`/`p`/`%`/`CI` değerleri ve `data_origin == "synthetic_demo"` izolasyonu 0 LLM ile doğrulanır.
- **Katman B (`ri audit prepare-entailment` → İzole Host Alt-Ajan → `ri audit record-entailment`):**
  - Python CLI içinde **sıfır LLM API çağrısı** (`ADR-001`, `C-10`). CLI, yazım sohbet geçmişinden yalıtılmış minimal JSON görev paketini `.research/entailment/batch-<id>.json` dosyasına yazar (her iddia için `statement`, `modality`, `scope_caveats`, `strongest_evidence_tier`, `verbatim_quote`, `surrounding_context`, `source_limitations`).
  - Ev sahibi platformun taze bağlamlı denetçi oturumu/alt-ajanı yalnız bu paketi değerlendirir (`SUPPORTED`, `PARTIALLY_SUPPORTED`, `OVERREACH`, `UNSUPPORTED_NEI`, `CONTRADICTED`; `L2`/`L3` kaynakla aşırı ayrıntı iddia edilmişse `tier_overclaim` bayrağı).
  - `ri audit record-entailment` sonucu Pydantic v2 ile doğrular, `knowledge/claims.jsonl` ve `logs/provenance.jsonl` kayıtlarını günceller ve `CG4_CLAIMS_AUDITED` kapısını hesaplar.

---

## 5. Düz PROV-O Köken Defteri, Gizlilik ve Çok-Formatlı AI/ÜYZ Beyanı (`ADR-012` / `C-11` / `GAP-01`)

### 5.1 Çift Gizlilik Sınırı ve `BUG-02` Kök Çözümü

| Veri Akışı | Konum | Git Durumu | İçerebileceği Alanlar | Kesin Yasaklar (CI + Runtime Kapısı) |
| :--- | :--- | :---: | :--- | :--- |
| **Kanonik Düz Köken Defteri** | `logs/provenance.jsonl` | **Git-İzlenen** | `prov_id`, `timestamp`, `activity_type`, `tool_name`, `tool_version`, `agent_kind`, `agent_id`, `host_platform`, `model_id`, `used_entity_ids`, `generated_entity_ids`, `was_derived_from`, `input_sha256`, `output_sha256`, `llm_involved`, `disclosure_category`, `human_verified`, `privacy_scrubbed: true` | **ASLA:** Ham kullanıcı promptları, API anahtarları (`OPENALEX_API_KEY`, `S2_API_KEY`, `NCBI_API_KEY`), e-posta/TCKN/KVKK kişisel verisi, makale tam metni, zorunlu JSON-LD `@context` kalabalığı. |
| **Çalışma Önbelleği & İzler** | `.research/{cache,traces,entailment}/` | **Git-Dışı (`.gitignore`)** | Anahtardan arındırılmış HTTP yanıt JSON'ları, ayrıştırılmış belge önbelleği, geçici entailment paketleri, ham L2/L3 eval izleri. | **ASLA (diskte bile!):** Ham `api_key=...`, `Authorization: Bearer ...` veya `x-api-key` başlıkları (`BUG-02` çözümü: `SecretStr` + anahtardan bağımsız önbellek SHA-256 + `stderr` maskelemesi). |

### 5.2 W3C PROV-O 1-e-1 Eşlemesi ve Dışa Aktarım Komutları
- Her düz JSONL satırı W3C PROV-O kavramlarıyla birebir eşlenir (`activity_type` → `prov:Activity`, `agent_kind`/`agent_id` → `prov:Agent`, `used_entity_ids` → `prov:used`, `generated_entity_ids` → `prov:wasGeneratedBy`, `was_derived_from` → `prov:wasDerivedFrom`). Linked Data / semantik web dışa aktarımı gerektiğinde `uv run ri export prov-jsonld` deterministik olarak `@context` sarmalayıcısını üretir.
- **Çok-Formatlı AI / ÜYZ Beyan Üreticisi:** `uv run ri export ai-disclosure --format tubitak-uyz|ieee|elsevier|generic` komutu `logs/provenance.jsonl` defterinden hangi aşamalarda hangi modelin hangi kategoride kullanıldığını ve insan doğrulama durumunu deterministik olarak derler; yasaklı kullanım (uydurma veri/kaynak, insan onaysız sentez) tespitinde hata verir.

---

## 6. Aşamalı Arama ve Türetilmiş Yerel İndeks (`ADR-008`)

1. **Faz 1 — Bellek-İçi Python Arama (`<500` kaynak, `<5 ms`):**
   - `src/research_intel/core/text_tr.py` tek kanonik `fold_tr()` işlevi (`İ→i`, `I→ı`, ardından `.lower()` + Unicode NFC + isteğe bağlı ASCII katlama `ç/ğ/ı/ö/ş/ü → c/g/i/o/s/u`) ile `sources/catalog.json`, `knowledge/evidence.jsonl` ve `knowledge/claims.jsonl` üzerinde anında arama ve alan/katman filtrelemesi yapar. Ek veritabanı dosyası ve senkronizasyon yükü yoktur.
2. **Faz 2 — Tek Kullanımlık SQLite + FTS5 İndeksi (`.research/index.db`, `>500` kaynak):**
   - `uv run ri index rebuild` kanonik dosyalardan tek dosyalı ACID SQLite + FTS5 veritabanını (Python `sqlite3` stdlib, sıfır ek kurulum) kurar:

```sql
CREATE TABLE sources (
    source_id TEXT PRIMARY KEY,
    citekey TEXT UNIQUE NOT NULL,
    doi TEXT,
    title TEXT NOT NULL,
    title_tr_fold TEXT NOT NULL,
    year INTEGER,
    doc_type TEXT,
    evidence_tier TEXT NOT NULL,       -- L1_FULLTEXT_SPAN | L2_ABSTRACT_ONLY | L3_METADATA_CITED | UNVERIFIED_BLOCKED | RETRACTED_BLOCKED
    verification_status TEXT NOT NULL,
    retraction_status TEXT NOT NULL,
    vor_status TEXT NOT NULL
);

CREATE TABLE retraction_watch (
    record_id TEXT PRIMARY KEY,
    original_paper_doi TEXT,
    retraction_doi TEXT,
    title_norm TEXT NOT NULL,
    retraction_nature TEXT NOT NULL,
    reason TEXT,
    retraction_date TEXT
);
CREATE INDEX idx_rw_doi ON retraction_watch(original_paper_doi);

CREATE VIRTUAL TABLE passages_fts USING fts5(
    entity_kind,
    entity_id UNINDEXED,
    source_id UNINDEXED,
    evidence_tier UNINDEXED,
    page_no UNINDEXED,
    text_tr_norm,
    text_ascii_fold,
    tokenize = 'unicode61 remove_diacritics 2'
);
```

3. **Faz 2B/3 — İsteğe Bağlı `sqlite-vec` (`--extra semantic`):** Yalnız `>2.000` belge veya TR↔EN kavramsal açık eşiğinde `vec0` sanal tablosu + Reciprocal Rank Fusion (RRF) açılır.

---

## 7. Araştırmacı Araçları ile Birlikte Çalışabilirlik (`[CONFIRMED]` — Faz 2 Genişlemesi)

1. **Zotero (7–9 vs. 10+) & Better BibTeX:** Zotero 7–9 yerel API (`http://localhost:23119/api/`) kesinlikle **salt-okunurdur (`GET`)**; **Zotero 10+** çalışma zamanı onaylı yerel anahtarla (`POST /api/local/authorize`) yazma destekler `[CONFIRMED: EXT-07]`. Better BibTeX `json-rpc` ve pull-export canlı CSL-JSON/`citekey` sağlar.
2. **Obsidian:** `knowledge/synthesis/*.md` ve kaynak notları YAML frontmatter + `[@citekey]` + `zotero://open-pdf/...` ile doğrudan vault olarak açılır.
3. **Pandoc (`--citeproc`) & `docxkit`:** Genel çıktılar (makale/tez/tarama) Faz 2'de Pandoc `--citeproc` + kanonik CSL-JSON ile DOCX/LaTeX/PDF üretir; TÜBİTAK 2209-A T07 gibi kilitli resmî Word şablonları Faz 1'den itibaren çekirdek `docxkit` OOXML motorunu aynı CSL-JSON kaynağından besler (`BUG-01` & `BUG-04` kalıcı kapanır).

---

## 8. Çekirdek Yetenek Kapıları ve Bildirimci Domain Pack Sözleşmesi (`ADR-001`, `ADR-003`, `ADR-005`)

### 8.1 Doğrusal-Olmayan Çekirdek Yetenek Kapıları (`state/workflow.json`)
Çekirdek durum makinesi doğrusal bir 2209-A başvuru zinciri DEĞİL, her araştırma türünde (doğrusal hibe, döngüsel PRISMA taraması, hakem-revizyonlu makale) geçerli **5 alan-bağımsız Yetenek Kapısı (*Capability Gates*)** izler:
- **`CG1_WORKSPACE_VALID`:** `workspace.json` şema + `locale` + aktif pack + gizlilik politikası geçerli.
- **`CG2_SOURCES_VERIFIED`:** Kullanılan tüm kaynaklar doğrulanmış, `RETRACTED_BLOCKED` ve `UNVERIFIED_BLOCKED` sayısı `0`, her kaynağın `evidence_tier` (`L1`/`L2`/`L3`) açık.
- **`CG3_EVIDENCE_LINKED`:** `L1_FULLTEXT_SPAN` birimleri deterministik çıpalı (`doc_sha256` + `page_no` + `bbox`/`xpath`), `L2`/`L3` birimleri şeffaf işaretli, `synthetic_demo` verisi izole.
- **`CG4_CLAIMS_AUDITED`:** İddiaların sayısal kontrolü + Katman B bağlam-yalıtımlı entailment denetimi geçmiş; çözülmemiş `OVERREACH` / `CONTRADICTED` / `UNSUPPORTED_NEI` / `tier_overclaim` sayısı `0`.
- **`CG5_PACK_VALIDATED`:** Aktif Domain Pack doğrulayıcıları (`rules/`, `validators/`, zorunlu AI/ÜYZ beyanı) geçmiş.

### 8.2 Bildirimci Domain Pack Düzeni ve 12 Odaklanmış Skill (`ADR-005`)

```text
packs/tubitak-2209a/
├── pack.json              # Kimlik, sürüm, optional workflow_stages, 3 skill, kurallar, şablonlar, doğrulayıcılar
├── rules/                 # 2209a-2026.json, writing-lint-2209a.json
├── templates/             # proposal.md, tybs-application.md, official-report-template.docx (T07), kvkk-onam.md
├── skills/                # 3 odaklanmış Pack #1 skill'i (+ references/*.md) -> global/local düz materyalizasyon:
│   ├── tubitak-2209a-prepare-proposal/        (references/tybs-rules.md, references/budget-timeline.md)
│   ├── tubitak-2209a-prepare-final-report/    (references/t07-template.md)
│   └── tubitak-2209a-sync-call-rules/         (references/call-update-guide.md)
├── checklists/            # A1-A31 / B1-B9 gereksinim listeleri, 2209-A hakem rubriği (%35/%25/%20/%20)
└── validators/            # TYBS biçim/karakter/katkı=%100/Başlık marka denetimi
```

| Domain Pack (`pack_id`) | İş Akışı Biçimi (`workflow_stages`) | Pack-Özel Kurallar, Şablonlar ve Kapılar | Faz |
| :--- | :--- | :--- | :---: |
| **`tubitak-2209a`** *(Pack #1)* | Doğrusal: `scoping → discovery → proposal → tybs_check → advisor_review → execution → final_report` | 3 Pack skill'i, çağrı yılı JSON kuralları, TYBS biçim/`Başlık` marka denetimi, T07 DOCX adaptörü, `--format tubitak-uyz` beyanı, 2209-A hakem rubriği. | **Faz 1 (MVP)** |
| **`literature-review`** | Döngüsel: PRISMA 2020 (`identification ↔ screening ↔ eligibility ↔ synthesis`) | PRISMA akış sayı tutarlılığı, dahil/hariç tutma gerekçe defteri, Risk of Bias matrisi. | **Faz 2** |
| **`journal-article`** | Döngüsel: IMRaD + `revise_and_resubmit` | Hedef dergi CSL/kelime/şekil kotası, CONSORT/STROBE/PRISMA listesi, hakem yanıtı (*rebuttal*), `--format ieee\|elsevier`. | **Faz 2** |
| **`thesis`** | Çok-bölümlü iteratif (`proposal → chapters → committee_revision → defense`) | Enstitü/YÖK tez biçimi, bölüm arası iddia-bulgu tutarlılığı, TR/EN özet eşliği. | **Faz 2** |
| **`grant-proposal`** | Doğrusal-aşamalı (`concept → work_packages → budget_risk → panel_review`) | TÜBİTAK 1001/1002/3501 veya Horizon Europe iş paketi–çıktı–Gantt–risk–B planı–bütçe tutarlılığı. | **Faz 2** |
