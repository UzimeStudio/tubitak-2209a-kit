# 05 — Ajan, Skill ve Araç Orkestrasyon Mimarisi (v2.0)

> **Belge Rolü:** Teslimat 5 (`docs/architecture/05-agent-skill-tool-orchestration.md`) · **Mimari Sözleşme:** `v2.0`  
> **İlişkili ADR'ler:** `ADR-001`, `ADR-002`, `ADR-003`, `ADR-004`, `ADR-005`, `ADR-006`, `ADR-007`, `ADR-008`, `ADR-009`, `ADR-012`, `ADR-014`  
> **Bağlayıcı v2.0 Sözleşmesi:** Yeni temiz bağımsız motor deposu `research-intel` (`src/research_intel/`, CLI `ri`, `requires-python = ">=3.11"`) · **5 Doğrusal Olmayan Çekirdek Yetenek Kapısı (`CG1`–`CG5`)** + Pack-tanımlı iş akışı · **12 Odaklanmış Skill (9 Çekirdek + 3 `tubitak-2209a`)** · Varsayılan Global Skill Dağıtımı (`ri install-skills --global` → `~/.agents/skills/` + `~/.claude/skills/`, opsiyonel `--local`, 0 symlink) · Kademeli Kanıt Modeli (`L1`/`L2`/`L3`, `RETRACTED`/`UNVERIFIED` fail-closed) · Faz 2 opsiyonel 3-hedefli rol derleyicisi.  
> **Kanıt Disiplini:** Doğrulanmış 2025–2026 olgular **`[VERIFIED]`**, mevcut `tubitak-2209a-kit` bulguları **`[REPO-FACT]`**, v2.0 mimari kararları **`[DESIGN]`** etiketiyle ayrılmıştır.

---

## 1. İki Katmanlı Hibrit Orkestrasyon İlkesi (`ADR-001`, `ADR-002`)

Akademik ve kanıt-tabanlı **Research Intelligence Operating System** (`keşif → doğrulama → kanıt/analiz → yazım`), tek bir ev sahibi platforma veya ağır bir Python ajan çerçevesine kilitlenmeden **Claude Code**, **OpenAI Codex** ve **Google Antigravity** üzerinde eşdeğer bilimsel güvenilirlikle çalışmak üzere **İki Katmanlı Hibrit Mimari** (`ADR-001`) üzerine kuruludur:

1. **Katman 1 — Deterministik Python Çekirdeği (`research-intel`, `src/research_intel/`, CLI `ri`) `[DESIGN]`:**
   - **Sıfır LLM API çağrısı (`llm_calls_inside_layer_1 = false`):** Bu katman yalnızca deterministik çekirdek işlevlerini yürütür: Zero-Key Day-1 uyumlu akademik API keşfi ve bütçe/hız yönetimi (`ADR-010`), Katman A çok kaynaklı bibliyografik uzlaştırma, Preprint→VoR ve çevrimdışı Retraction Watch kapısı (`ADR-009`), JATS XML + `pypdfium2`/`pdfplumber` (Faz 2 opsiyonel `--extra parse` IBM Docling ONNX) belge ayrıştırması (`ADR-011`), Pydantic v2 şema ve CESA provenance denetimi (`ADR-008`), Faz 1 bellek-içi Türkçe katlamalı arama (Faz 2 SQLite+FTS5), **5 çekirdek yetenek kapısı (`CG1`–`CG5`)**, dil-parametrik (`locale: "tr" | "en"`) Domain Pack kural doğrulayıcıları (`ADR-003`) ve deterministik dışa aktarımlar.
   - **Mühendislik gerekçesi `[VERIFIED]`:** UC Berkeley **MAST** çalışması (`arXiv:2503.13657`, 7 çerçeve, 1.600+ iz, $\kappa = 0.88$) çoklu-ajan sistemlerinde **%41–%86+** başarısızlık oranı ölçmüş ve hataların **~%44,2 sistem tasarımı**, **~%32,4 ajanlar-arası uyumsuzluk** ve **~%23,5 görev doğrulama** kaynaklı olduğunu göstermiştir. Durum/yetenek kapılarını ve bilimsel doğrulamayı deterministik Python çekirdeğine almak MAST'taki ~%68 tasarım+doğrulama başarısızlığını yapısal olarak kapatır.
2. **Katman 2 — Taşınabilir Host-Yerli Ajanik Katman (`AGENTS.md` + 12 `SKILL.md` + Host Subagents) `[DESIGN]`:**
   - Araştırma tasarımı, çok-perspektifli sorgu üretimi (STORM), tam metinden bağlamsal özetleme (PaperQA2 RCS), iteratif öz-geri bildirimli sentez (OpenScholar), bağlam-yalıtımlı Katman B entailment (`ADR-009`), bağımsız hakem simülasyonu ve insan-döngüde (HITL) etkileşim **ev sahibi ajanın** kendi akıl yürütme ve paralel alt-ajan mekanizmasında yürütülür.
   - **Neden Faz 1–2'de LangGraph / CrewAI / MAF / OpenAI Agents SDK / Temporal YOK? `[DESIGN + VERIFIED]`:** Aktif Claude Code, Codex veya Antigravity oturumu içinde Python CLI'dan ikinci bir LLM orkestratörü çalıştırmak **"çifte orkestrasyon" (double-orchestration)** anti-pattern'i yaratır (çift API anahtarı, çift maliyet, host sandbox/HITL kırılması, bağlam kopması, $0 L1 test kaybı). Anthropic'in *Building Effective Agents* rehberi de ağır çerçeve yerine yalın, birleştirilebilir desenleri önerir `[VERIFIED]`.

```mermaid
flowchart TB
    subgraph HOST["KATMAN 2: Taşınabilir Host-Yerli Ajanik Katman (Akıl Yürütme ve Paralel Keşif)"]
        direction LR
        CC["Claude Code\nCLAUDE.md (@AGENTS.md)\n~/.claude/skills/ (varsayılan global)"]
        CX["OpenAI Codex\nAGENTS.md\n~/.agents/skills/ (varsayılan global)"]
        AG["Google Antigravity\nAGENTS.md\n~/.agents/skills/ (varsayılan global)"]
    end

    subgraph SURFACE["Taşınabilir Ara Yüzey (ADR-004, ADR-005, ADR-006)"]
        SK["12 Odaklanmış Skill (9 Çekirdek + 3 Pack #1)\nagentskills.io · 1-düzey düz · 5 güvenli alan · en fazla 24 KB"]
        CLI["CLI-First: uv run ri cmd --json (--input / stdin UTF-8)\nFaz 1-2 tek arayüz · Faz 3 koşullu ince MCP 2026-07-28"]
    end

    subgraph BB["DOSYA-TABANLI BLACKBOARD ve PROVENANCE (Temiz Kullanıcı Çalışma Alanı)"]
        WS["workspace.json (locale) · state/workflow.json (CG1-CG5 + pack_stage)\nsources/catalog.json · knowledge/{evidence,claims}.jsonl\noutputs/ · logs/provenance.jsonl (düz PROV-O, gizlilik-temiz)"]
        TMP[".research/ (Git-Dışı)\ncache/ · entailment/ · traces/ · (Faz 2: index.db FTS5)"]
    end

    subgraph KERNEL["KATMAN 1: Deterministik Python Çekirdeği (src/research_intel/ — SIFIR LLM)"]
        CG["5 Doğrusal Olmayan Yetenek Kapısı (CG1-CG5) + Pack Aşamaları"]
        DV["Zero-Key Day-1 Keşif + Katman A (Retraction/VoR/Tier L1-L3)"]
        IN["Ingestion: JATS → pypdfium2 + pdfplumber (Faz 2: --extra parse Docling)"]
        AU["Pydantic v2 Şema, CESA Provenance, Bellek-İçi TR Arama ve Pack Kuralları"]
    end

    HOST --> SK --> CLI
    CLI --> KERNEL
    KERNEL <--> BB
    HOST -.->|"Yalnız yapısal özet + dosya yolu"| BB
```

---

## 2. Doğrusal Olmayan Çekirdek Yetenek Kapıları (`CG1`–`CG5`) ve Pack İş Akışları (`ADR-001`, `ADR-003`)

### 2.1 Neden Doğrusal FSM Yerine Yetenek Kapıları (Capability Gates)? `[DESIGN]`

Tek tip doğrusal bir durum makinesi (ör. yalnızca danışman teslimiyle biten 8 adımlı sabit boru hattı) TÜBİTAK 2209-A başvurusuna aşırı bağlanmakta; sistematik derleme (döngüsel PRISMA), dergi makalesi (döngüsel IMRaD + *revise-and-resubmit*) veya mevcut taslak revizyonu gibi doğrusal olmayan gerçek araştırma akışlarını yapay biçimde zorlamaktadır.

**v2.0 Bağlayıcı Tasarım (`state/workflow.json`, `workspace.json` referanslı):**
- **Çekirdek Motor (`src/research_intel/`):** Alan-bağımsız, doğrusal olmayan **5 Yetenek Kapısını (`CG1`–`CG5`)** bağımsız boolean/durum kontrolleri olarak değerlendirir ve `state/workflow.json` içindeki `capability_gates` nesnesine yazar. Araştırmacı istediği aşamada yeni kaynak ekleyebilir, eski iddiayı güncelleyebilir veya taslağı revize edebilir — ancak bir değişiklik ilgili kapıyı geçersiz kıldığında (ör. yeni doğrulanmamış kaynak eklendiğinde `CG2` otomatik `stale/failed` olur) alt kapılar deterministik olarak yeniden doğrulanmadan kapanmaz.
- **Domain Pack İş Akış Aşamaları (`pack.json` → `pack_stage`):** Her alan paketi kendi isteğe bağlı aşama grafını bildirir (`state/workflow.json` içinde `pack_stage` olarak izlenir) ve hangi aşamanın hangi `CG*` kapılarını zorunlu kıldığını tanımlar:
  - `packs/tubitak-2209a/` (Pack #1): `scoping → discovery → proposal → tybs_check → advisor_review → execution → final_report`
  - `packs/literature-review/` (Faz 2): döngüsel PRISMA (`protocol ⇄ search ⇄ screening ⇄ extraction ⇄ synthesis`)
  - `packs/journal-article/` (Faz 2): döngüsel IMRaD + hakem revizyonu (`framing ⇄ evidence ⇄ analysis ⇄ drafting ⇄ revise_and_resubmit`)

```mermaid
flowchart LR
    CG1["CG1_WORKSPACE_VALID\nworkspace.json (locale) +\npack.json + state şeması"]
    CG2["CG2_SOURCES_VERIFIED\nKatman A uzlaştırma +\nRetraction/VoR + L1/L2/L3"]
    CG3["CG3_EVIDENCE_LINKED\nevidence.jsonl ↔ catalog\nL1 SourceSpan + L2/L3 etiketi"]
    CG4["CG4_CLAIMS_AUDITED\nclaims.jsonl + Katman B\nEntailment + 0 Synthetic Leak"]
    CG5["CG5_PACK_VALIDATED\nDomain Pack kuralları +\nai-disclosure + çıktı kontrolü"]

    CG1 --> CG2 --> CG3 --> CG4 --> CG5
    CG4 -.->|"Boşluk / revizyon döngüsü"| CG2
    CG5 -.->|"Pack / hakem revizyonu"| CG3
```

### 2.2 Beş Çekirdek Yetenek Kapısı ve Kademeli Kanıt Sözleşmesi (`ADR-009`)

Her kapı `uv run ri check gate --gate <CG_ID> --json` (veya `ri check all --strict --json`) ile deterministik Python çekirdeğinde hesaplanır. LLM'in *"denetledim"* beyanı (Anthropic *Outcome-First* `[VERIFIED]`) **asla kapı kanıtı sayılmaz**:

| Kapı Kimliği | Durum Hesaplama Kaynağı | Fail-Closed Bloklama Koşulları (Biri Bile Varsa `exit_code != 0`) | Kademeli Kanıt (`L1`/`L2`/`L3`) ve İnsan Onayı (HITL) |
| :--- | :--- | :--- | :--- |
| **`CG1_WORKSPACE_VALID`** | `workspace.json`, `state/workflow.json`, etkin `pack.json` | Pydantic v2 şema hatası; geçersiz `locale` (`"tr"` \| `"en"`); eksik/uyumsuz pack manifesti; proje tanımında çözülmemiş zorunlu `TBD`. | Proje kapsamı ve yöntem yönü kullanıcı/HITL onaylıdır. |
| **`CG2_SOURCES_VERIFIED`** | `sources/catalog.json` + yerel Retraction Watch + API doğrulama | Aktif havuzda `UNVERIFIED_BLOCKED` veya `RETRACTED_BLOCKED` (`--allow-retracted-as-subject` istisnası hariç) kaynak bulunması (`exit_code=4`); çözülmemiş `metadata_conflict`; geçici ağ hatasının `transient_error` (`exit_code=3`) olarak ayrılmamış olması (`BUG-03`). | Doğrulanmış her kaynağa şeffaf düzey atanır: **`L1_FULLTEXT_SPAN`**, **`L2_ABSTRACT_ONLY`** veya **`L3_METADATA_CITED`** (`ADR-009`). |
| **`CG3_EVIDENCE_LINKED`** | `knowledge/evidence.jsonl` ↔ `sources/catalog.json` | `catalog.json`'da doğrulanmış `source_id` karşılığı olmayan kanıt kaydı; `L1_FULLTEXT_SPAN` kaydında `anchor_verified != true` (alıntının belge sayfası/JATS düğümünde doğrulanamaması); `L2_ABSTRACT_ONLY` veya `L3_METADATA_CITED` kaynağın sahte biçimde `L1` işaretlenmesi. | `L3_METADATA_CITED` (paywalled makale, basılı kitap, mevzuat, PDF bekleyen YÖK tezi) açık kullanıcı onayı (`user_attested: true`) taşır ve asla tam metin gibi sunulmaz. |
| **`CG4_CLAIMS_AUDITED`** | `knowledge/claims.jsonl` + `.research/entailment/` + taslaklar | Yetim atomik iddia (`evidence_links` boş); Katman B entailment sonucu `CONTRADICTED`, `OVERREACH` veya `UNSUPPORTED_NEI` kalan iddia (`exit_code=4`); `L2_ABSTRACT_ONLY` kaynağa dayalı derin metodolojik/sayısal genelleme; `data_origin == "synthetic_demo"` sızıntısı (`SYNTHETIC_LEAK`); çapraz-belge sayı/atıf tutarsızlığı (`BUG-01`, `BUG-04`, `BUG-07`). | Katman B değerlendirmesi taze bağlamlı izole doğrulayıcı alt-ajanda yapılır. |
| **`CG5_PACK_VALIDATED`** | Etkin `packs/<id>/rules/` + `validators/` + `logs/provenance.jsonl` + `outputs/` | Etkin Domain Pack kural veya biçim hatası (`exit_code=2`, ör. 2209-A başlık marka `BUG-05`, TÜBİTAK/APA DOI `BUG-01`, takvim %100, yasak adım); `ri check privacy` gizli anahtar/PII ihlali; `ri export ai-disclosure` üretilmemiş olması; PDF/görsel denetim hatası. | Pack'in belirlediği son durakta (ör. `tubitak-2209a` `advisor_review`) HITL onayı. |

*(Not: Depo/adaptör CI taşınabilirlik kapıları `CG1`–`CG5`'ten tamamen ayrı olarak **`CI-G1`..`CI-G8`** kimliklerini taşır — bkz. `04-platform-compatibility-strategy.md`.)*

---

## 3. 12 Odaklanmış Yaşam Döngüsü Skill'i ve Global-Varsayılan Dağıtım (`ADR-004`, `ADR-005`)

### 3.1 Skill Dağıtım Modeli ve Platform Güvenlik Sınırları `[VERIFIED + DESIGN]`

v2.0'da kullanıcı araştırma depolarını temiz tutmak ve güncelleme sürtünmesini ortadan kaldırmak için **Global-Varsayılan Dağıtım (`ADR-004`)** benimsenmiştir:

| Boyut | Bağlayıcı v2.0 Kuralı | Mühendislik Dayanağı (`VERIFIED` + `DESIGN`) |
| :--- | :--- | :--- |
| **Kullanıcı Çalışma Alanı Varsayılanı** | **`ri install-skills --global`** → `~/.agents/skills/` (Antigravity + Codex) + fiziksel ayna `~/.claude/skills/` (Claude Code), **0 symlink**. | Kullanıcı proje deposunda **0 yinelenen motor skill'i** kalır; depo yalnız araştırma verisi + `AGENTS.md` + ince `CLAUDE.md` (`@AGENTS.md`) içerir. |
| **İsteğe Bağlı Proje-İçi Materyalizasyon** | **`ri sync-adapters --local`** → çalışma alanı `.agents/skills/` + fiziksel ayna `.claude/skills/`. | Kendi kendine yeten takım depoları veya kurumsal çevrimdışı ortamlar için opt-in destek. |
| **Motor Deposu (`research-intel`)** | `.agents/skills/` kanonik + CI-kapılı fiziksel ayna `.claude/skills/` (0 symlink). | Claude Code `.agents/` altını okumaz (`EXT-10`); Windows `core.symlinks=false` committed symlink'leri bozar (`ADR-004`). |
| **1-Düzey Düz Yapı & İsimlendirme** | Yalnız **1 düzey düz** `<skill-name>/SKILL.md` (`references/*.md` 1 düzey altta); kendi kendini anlatan kebab-case (`<verb-noun>` / `<pack>-<verb-noun>`). | Antigravity 1-düzey tarama (`AGY-01`), Codex CLI `v0.176.0+` `omit_skill_descriptions = true` (`EXT-11`), `AGY-07` manifest wildcard/regex yasağı. |
| **5 Güvenli Frontmatter Alanı & Boyut** | Yalnız `name`, `description` (zorunlu) + isteğe bağlı `license`, `compatibility`, `metadata`. `allowed-tools`, `context: fork`, `` !`cmd` ``, `${CLAUDE_*}` **YASAK**. `SKILL.md <= 500 satır / <= 24 KB`; `AGENTS.md <= 200 satır / <= 16 KB`. | Agent Skills kesişimi (`C-03`), Antigravity 24 KB gövde tavanı (`AGY-02`), Codex 32 KiB proje belgesi bütçesi. |
| **Dil-Parametrik Çekirdek** | `workspace.json` → `locale: "tr" | "en"`; yazım/stil kuralları `rules/writing-{tr,en}.json` ve `references/style-{tr,en}.md` üzerinden yüklenir. | Çekirdek motorun yalnızca Türkçe'ye kilitlenmesini önler (`ADR-003`). |

### 3.2 Kanonik 12 Skill Kataloğu ve Eski 25 Skill'den Konsolidasyon Haritası (`ADR-005`)

Mevcut `tubitak-2209a-kit` içindeki 25 parçalı skill (`01-repo-audit §5`), bağlam penceresi verimliliği, bakım kolaylığı (tek geliştirici/küçük ekip ölçeği) ve Codex `v0.176+` seçiciliği için **9 Çekirdek + 3 Pack #1 = 12 odaklanmış yaşam döngüsü skill'ine** konsolide edilmiştir; detaylı prosedürler her skill'in `references/*.md` dosyalarında kademeli açıklama (*progressive disclosure*) ile yüklenir:

| # | Kanonik Skill Adı (v2.0) | Katman | Kademeli `references/` Dosyaları | Konsolide Edilen Eski Skill'ler (`tubitak-2209a-kit`) | Birincil `ri` CLI & Kapı |
| --: | :--- | :--- | :--- | :--- | :--- |
| 1 | **`init-research-workspace`** | Çekirdek | `references/workspace-layout.md` | `onboarding`, `project-context` | `ri init`, `ri status`, `ri install-skills`, `ri migrate-legacy` (`CG1`) |
| 2 | **`design-research-study`** | Çekirdek | `references/methodology-checklists.md` | `idea-refinement`, `methodology-review` | `ri status`, `ri check gate --gate CG1_WORKSPACE_VALID` |
| 3 | **`discover-academic-sources`** | Çekirdek | `references/search-databases.md` | `academic-research` | `ri discover search`, `ri discover snowball`, `ri discover import` (`REPO-14` ham `curl` kaldırılır) |
| 4 | **`verify-academic-sources`** | Çekirdek | `references/evidence-tiers.md` | `source-verification`, `citation-management` | `ri verify source\|catalog\|retractions`, `ri export bib\|csl` (`CG2`, `L1`/`L2`/`L3`) |
| 5 | **`extract-paper-evidence`** | Çekirdek | `references/rcs-rubric.md` | `literature-review` | `ri ingest jats\|pdf`, `ri evidence add\|verify-spans` (`CG3`) |
| 6 | **`synthesize-literature-claims`** | Çekirdek | `references/synthesis-patterns.md` | `literature-synthesis` | `ri search`, `ri claim add\|link` (OpenScholar self-feedback döngüsü) |
| 7 | **`analyze-and-visualize-data`** | Çekirdek | `references/stats-and-plots.md` | `data-analysis`, `scientific-visualization` | `ri analysis run` (`stats` + `figstyle` 4'lü çıktı, `SENTETİK` işaretleme) |
| 8 | **`write-and-publish-manuscript`** | Çekirdek | `references/style-tr.md`, `references/style-en.md`, `references/docx-pdf-rules.md` | `academic-turkish`, `academic-tables`, `docx-engineering`, `draft-revision` | `ri ingest draft`, `ri check writing`, `ri export docx\|pdf`, `ri check pdf` |
| 9 | **`audit-and-review-research`** | Çekirdek | `references/audit-checklist.md`, `references/reviewer-rubric.md`, `references/ai-disclosure.md` | `consistency-hunt`, `report-consistency`, `reviewer-simulation`, `ai-research-compliance`, `academic-audit` | `ri audit prepare-entailment\|record-entailment`, `ri check all --strict`, `ri export ai-disclosure` (`CG4`, `CG5`) |
| 10 | **`tubitak-2209a-prepare-proposal`** | Pack #1 | `references/tybs-rules.md`, `references/budget-timeline.md` | `proposal-writing`, `budget-timeline`, `tybs-application-check` | `ri check pack --stage proposal\|tybs --strict` (`CG5`) |
| 11 | **`tubitak-2209a-prepare-final-report`** | Pack #1 | `references/t07-template.md` | `final-report` | `ri export docx --template t07`, `ri check report` (`CG5`) |
| 12 | **`tubitak-2209a-sync-call-rules`** | Pack #1 | `references/call-update-guide.md` | `call-update` | `ri pack watch tubitak-2209a` |

---

## 4. Deterministik CLI `ri` Komut Sözleşmeleri ve PowerShell 5.1 Güvenliği (`ADR-006`)

Tüm deterministik mantık yeni `research-intel` paketinin **`ri`** CLI'ı (`uv run ri <cmd> --json`) üzerinden sunulur.

### 4.1 PowerShell 5.1 UTF-8 Girdi Güvenliği ve Standart JSON Zarfı `[DESIGN]`

Mevcut `tubitak-2209a-kit` denetiminde PowerShell 5.1'in satır içi JSON tırnaklarını yutması (`init_project.py:79-83`) ve `cp1254` kodlama kırılmaları saptanmıştır `[REPO-FACT: 01-repo-audit §9.2]`. Bağlayıcı v2.0 CLI kuralı:
- **Yapısal Veri Girdisi:** Her yazma/güncelleme komutu (`ri init`, `ri evidence add`, `ri claim add`, `ri audit record-entailment`) satır içi JSON argümanı yerine zorunlu olarak **`--input <dosya.json>`** veya **`--stdin`** (UTF-8) kabul eder.
- **Tek Seferlik UTF-8 Çıktı & Çıkış Zarfı:** Her komut tek noktada `stdout`/`stderr`'i UTF-8'e yapılandırır (`BUG-11` tekilleştirilir) ve aşağıdaki Pydantic v2 doğrulamalı zarfı döner:

```json
{
  "schema_version": "2.0.0",
  "command": "ri verify catalog",
  "ok": false,
  "exit_code": 4,
  "workspace_id": "ws_2026_2209a_demo",
  "locale": "tr",
  "capability_gates": {
    "CG1_WORKSPACE_VALID": "passed",
    "CG2_SOURCES_VERIFIED": "failed",
    "CG3_EVIDENCE_LINKED": "stale",
    "CG4_CLAIMS_AUDITED": "stale",
    "CG5_PACK_VALIDATED": "stale"
  },
  "data": {
    "verified_l1_fulltext": 12,
    "verified_l2_abstract": 4,
    "verified_l3_metadata": 2,
    "retracted_blocked": 1,
    "unverified_blocked": 0,
    "transient_error": 0
  },
  "warnings": [
    {
      "code": "VOR_AVAILABLE",
      "source_id": "src_arxiv_2409_13740",
      "message": "Hakemli nihai sürüm (VoR) adayı Crossref is-preprint-of ilişkisiyle bulundu."
    }
  ],
  "errors": [
    {
      "code": "RETRACTED_BLOCKED",
      "source_id": "src_doi_10_1234_bad",
      "message": "Kaynak yerel Retraction Watch önbelleğinde geri çekilmiş olarak işaretli.",
      "remediation": "Kaynağı çıkarın veya meta-bilimsel inceleme ise --allow-retracted-as-subject kullanın."
    }
  ],
  "provenance_event_id": "prov_01J...",
  "telemetry": {
    "duration_ms": 284,
    "api_calls": { "openalex_lookup_usd": 0.0, "crossref": 2 },
    "cache_hits": 17
  }
}
```

**Standart Çıkış Kodları:** `0` Başarılı · `1` Beklenmeyen çalışma zamanı hatası · `2` Şema / giriş / Domain Pack kural hatası (`fail-closed`) · `3` Geçici ağ / timeout / `429` / circuit-breaker hatası (asla `CONFLICT` sayılmaz — `BUG-03`) · `4` Bilimsel bütünlük bloğu (`RETRACTED_BLOCKED`, `UNVERIFIED_BLOCKED`, `METADATA_CONFLICT`, `SYNTHETIC_LEAK`, `ENTAILMENT_CONTRADICTED`).

### 4.2 Aşamalı `ri` Komut Ağacı (Faz 1 MVP vs. Faz 2 Genişleme)

| Komut Grubu | Faz 1 Lean Core MVP (`v1.0.0`) | Faz 2 Genişleme (`v1.1`–`v1.2`) |
| :--- | :--- | :--- |
| **Çalışma Alanı & Kurulum** | `ri init --pack <id> --locale tr\|en`, `ri status --json`, `ri install-skills --global`, `ri sync-adapters [--local\|--check]`, `ri migrate-legacy` | `ri upgrade-workspace`, 3-hedefli `specs/roles/*.yaml` derleme (`ADR-007`), Agent Plugins v1.0.0 paketleme |
| **Keşif & Doğrulama** | `ri discover search\|snowball\|import` (Zero-Key Day-1: OpenAlex, Crossref, Europe PMC, arXiv), `ri verify source\|catalog\|retractions` (Offline Retraction Watch + VoR + `L1/L2/L3`) | TR Dizin (paced API + CSV/XLS), DergiPark OAI-PMH, YÖK Tez HITL import, Semantic Scholar (`paper/batch`), Zotero/Obsidian |
| **Belge & Bilgi Deposu** | `ri ingest jats\|pdf\|draft` (`pypdfium2` + `pdfplumber`), `ri search` (bellek-içi TR katlamalı arama `<5 ms`), `ri evidence add\|verify-spans`, `ri claim add\|link` | `--extra parse` IBM Docling ONNX (`<3.14` kısıtı yalnız extra'da), `ri index rebuild\|query` (SQLite+FTS5 `>500` kaynak), opt-in `--extra semantic` `sqlite-vec` |
| **Denetim & Kapılar** | `ri audit prepare-entailment\|record-entailment`, `ri check gate\|consistency\|writing\|citations\|report\|pdf\|privacy\|pack\|all --strict` | Promptfoo L2 semantik koşum, Inspect AI L3 + 3-host parite koşucusu |
| **Dışa Aktarım & Pack** | `ri export bib\|csl\|docx\|pdf\|xlsx-matrix\|prov-jsonld\|ai-disclosure --format tubitak-uyz\|ieee\|elsevier\|generic`, `ri pack list\|enable\|watch` | Yeni Domain Pack'ler (`literature-review`, `journal-article`, `thesis`, `grant-proposal`), Pandoc `--citeproc` köprüsü |

---

## 5. Katman B İddia-Kanıt Gerektirim Döngüsü (`ADR-009`, `C-10`)

Katman 1 Python çekirdeğinde **sıfır LLM çağrısı** kuralı korunurken, atıf kayması (*attribution drift*) ve aşırı genellemeyi (*claim overreach*) yakalayan **Katman B anlamsal doğrulama** iki uçlu dosya-tabanlı köprüyle yürütülür:

```mermaid
sequenceDiagram
    autonumber
    participant Lead as Katman 2: Lider Host Ajanı
    participant CLI as Katman 1: ri CLI (Sıfır LLM)
    participant Disk as .research/entailment/ ve knowledge/
    participant Verifier as Katman 2: İzole Doğrulayıcı Alt-Ajan (Taze Bağlam)

    Lead->>CLI: uv run ri audit prepare-entailment --batch-size 10 --json
    CLI->>Disk: CG2/CG3 geçmiş (verified + L1/L2/L3 etiketli) çiftleri seç
    CLI->>Disk: .research/entailment/batch_ID.json yaz — yalnız claim_text, evidence_tier, verbatim_quote, surrounding_paragraph, limitations_excerpt
    CLI-->>Lead: batch_path + batch_sha256 + rubric_version
    Note over Lead,Verifier: Lider sohbet geçmişini veya taslak anlatısını ASLA aktarmaz.
    Lead->>Verifier: İzole alt-ajanı çağır (yalnız batch_ID.json + entailment rubriği)
    Verifier->>Disk: .research/entailment/batch_ID.verdict.json yaz — SUPPORTED / PARTIALLY_SUPPORTED / OVERREACH / UNSUPPORTED_NEI / CONTRADICTED
    Verifier-->>Lead: Yalnız sonuç dosya yolu + kısa özet
    Lead->>CLI: uv run ri audit record-entailment --input batch_ID.verdict.json --json
    CLI->>CLI: Pydantic v2 şema + batch_sha256 + claim_id eksiksizlik + L2/L3 aşırı-iddia kontrolü
    CLI->>Disk: knowledge/claims.jsonl güncelle + logs/provenance.jsonl (düz PROV-O) ekle
    CLI-->>Lead: exit_code=0 (CG4 geçer) veya exit_code=4 (OVERREACH/CONTRADICTED → CG4 bloke)
```

**Kademeli Kanıt (`L1`/`L2`/`L3`) Etkileşimi `[DESIGN]`:** `prepare-entailment` her pakete kaynağın kanıt düzeyini (`evidence_tier`) açıkça yazar. `L2_ABSTRACT_ONLY` kaynağa dayalı bir iddia makalenin özetinde yer almayan metodolojik ayrıntı veya kesin nedensellik ileri sürüyorsa `evidence-verifier` bunu otomatik `OVERREACH` işaretler; `L3_METADATA_CITED` kaynaklar ise tam metin bulgusu gibi sentezlenemez.

---

## 6. Alt-Ajan Devri, Dosya Blackboard, Çaba Ölçekleme ve Faz 2 Rol Derleyicisi (`ADR-007`)

### 6.1 Dosya-Tabanlı Blackboard Devir Protokolü (Faz 1'den İtibaren)
1. **Ham Veri Sohbete Dönmez:** Paralel çalışan keşif veya okuma işçileri tam çıktıyı `.research/tmp/worker_<id>.json` dosyasına yazar; lider ajan deterministik CLI ile (`ri evidence add --input ...` / `--from-dir`) tek atomik işlemde kanonik dosyalara birleştirir.
2. **Koordinatöre Yalnız Sıkıştırılmış Özet:** Alt-ajan koordinatöre en fazla **10 satır** döner: üretilen dosya yolu, `ri` çıkış kodu, sayaçlar (`l1=5, l2=2, retracted=1`) ve varsa bloklayıcı uyarı.
3. **Host-Bağımsız Graceful Fallback:** Faz 1'de 3-hedefli rol derleyicisi zorunlu değildir — 12 skill içindeki açık rol protokolleri host paralel subagent destekliyorsa paralel, desteklemiyorsa sıralı fallback ile eksiksiz çalışır.

### 6.2 Faz 2 İsteğe Bağlı 3-Hedefli Rol Derleyicisi (`ADR-007`, `C-04`)
Üç platformun dosya-tabanlı alt-ajan formatları ayrışır (Claude Code `.claude/agents/*.md`, Antigravity `.agents/agents/*.md`, Codex `.codex/agents/*.toml` — `EXT-12`, `AGY-03`) `[VERIFIED]`. Faz 2'de (`v1.1`–`v1.2`) opsiyonel olarak `specs/roles/*.yaml` içindeki 5 ince rol kabuğundan (`literature-scout`, `paper-reader-rcs`, `evidence-verifier`, `methodology-critic`, `final-auditor`) üç hedefe deterministik üretim (`ri sync-adapters`) ve `CI-G7` kapısı devreye alınır.

### 6.3 Çaba Ölçekleme (Effort Scaling) ve Token Bütçesi Matrisi `[VERIFIED + DESIGN]`
Anthropic ölçümlerinde tek ajan ~4×, çoklu ajan ~15× sohbet token'ı tüketir (`EXT-23`) `[VERIFIED]`:
- **Seviye 1 — Doğrudan Deterministik (0 alt-ajan):** Tek DOI doğrulama, `ri status`, `ri check writing`, kaynakça üretimi → doğrudan `ri` CLI.
- **Seviye 2 — Odaklı Paralel (2–3 izole alt-ajan, maks 2 tur):** 5–15 makalelik hedefli tarama, Katman B entailment partisi, bağımsız hakem simülasyonu.
- **Seviye 3 — Derin Sistematik Araştırma (maks 5 paralel işçi, maks 2 derinlik + 1 OpenScholar self-feedback turu):** 25–60 tam-metin makale matrisi, çoklu perspektif sentezi + HITL onay durakları.

---

## 7. Faz 3 Koşullu İnce MCP `2026-07-28` ve Headless Kabuk (`ADR-006`, `C-07`)

Faz 1 ve Faz 2 **%100 CLI-First** (`uv run ri <cmd> --json`) olarak yürütülür (sıfır şema token vergisi, 3 hostta sıfır MCP config borcu, host terminal sandbox uyumu — yerel stdio MCP sandbox sağlamaz `[VERIFIED: mcp-local-security]`).

**Faz 3 (`v2.0.0`) Yalnız Somut Tetikleyicilerle Açılır `[DESIGN]`:**
- **İnce MCP `2026-07-28` (`src/research_intel/mcp_server.py`):** Yalnız kabuksuz istemci, uzak OAuth 2.1 Streamable HTTP servisi veya Antigravity MCP Apps (`ui://`) gerekirse açılır; durumsuz `_meta` + `server/discover` + `outputSchema` kullanır; kullanımdan kaldırılan `Roots`/`Sampling`/`Logging` (`EXT-14`) yasaktır; yalnız 3–5 kaba taneli araç sunar.
- **Opsiyonel Headless Yürütücü:** Gece boyu toplu/CI otonom koşum gerekirse Katman 1 çekirdek değiştirilmeden dış kabuk olarak `PydanticAI` + `Prefect 3.0` eklenir.
- **A2A `v1.0.0` Kalıcı Olarak Reddedilmiştir (`ADR-006`):** Yerel çalışma alanı tabanlı araştırma işletim sistemi için YAGNI/overkill.
