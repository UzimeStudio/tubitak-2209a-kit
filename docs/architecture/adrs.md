# Mimari Karar Kayıtları (v2.0 Architecture Decision Records — `ADR-001`..`ADR-014`)

> **Belge Rolü:** Research Intelligence Kit v2.0 Bağlayıcı Mimari Karar Kayıtları  
> **Sözleşme Sürümü:** **v2.0** (`Accepted`) · **Tarih:** 2026-12-15  
> **Makine-Okunur Eşlenik:** [`json/adrs.json`](json/adrs.json) (`schema_version: "2.0.0"`) · **İlişkili Belgeler:** [`03-target-architecture.md`](03-target-architecture.md) · [`04-platform-compatibility-strategy.md`](04-platform-compatibility-strategy.md)  
> **Mühendislik Standardı:** Her karar 2025–2026 doğrulanmış olgularına, bağımsız Faz 1 doğrulama denetimine (`05-verification-audit`) ve 4 turluk mimari eleştirel incelemeyle kilitlenen v2.0 yalınlık/ölçek sınırlarına dayanır; popülerlik gerekçe olarak kullanılmaz.

---

## Karar Özeti Dizini (v2.0)

| ID | Başlık (v2.0) | Durum | Çözdüğü Çelişki / Boşluk |
| :--- | :--- | :---: | :--- |
| **`ADR-001`** | İki Katmanlı Hibrit Orkestrasyon ve Doğrusal Olmayan Çekirdek Yetenek Kapıları (`CG1`–`CG5`) | Accepted | `C-10`, doğrusal şelale kilidi |
| **`ADR-002`** | İki-Depolu Ayrım (`tubitak-2209a-kit` LTS vs. Yeni `research-intel` Motor Paketi) ve Temiz Çalışma Alanları | Accepted | `C-05`, `C-06` |
| **`ADR-003`** | Bildirimci Domain Pack Mimarisi (`packs/<id>/`, Pack-Tanımlı İş Akışları) ve Dil-Parametreli Çekirdek (`locale: tr\|en`) | Accepted | `C-02`, `BUG-05`, `BUG-07`, TR-kilidi |
| **`ADR-004`** | Kanonik `AGENTS.md` + `@AGENTS.md`, Global-Varsayılan Skill Dağıtımı (`--global` / ops. `--local`) ve Sıfır-Symlink Ayna | Accepted | `C-01`, proje kopya şişmesi |
| **`ADR-005`** | 12 Birleştirilmiş Odaklı Yaşam Döngüsü Skill'i (9 Çekirdek + 3 Pack #1, `references/*.md`) ve Sıkı 5-Alan Frontmatter | Accepted | `C-02`, `C-03`, `AGY-07` |
| **`ADR-006`** | Faz 1–2 CLI-First (`ri <cmd> --json`, `--input`/`stdin`); Koşullu Faz 3 İnce MCP `2026-07-28`; A2A Kalıcı Red | Accepted | `C-07`, `GAP-01`, PS 5.1 UTF-8 |
| **`ADR-007`** | Faz 2 Opsiyonel Üç-Hedefli Rol Derleyicisi (`specs/roles/*.yaml` → 3 Host; `CI-G7` Faz 2 Kapısı) | Accepted | `C-04`, Faz 1 yalınlığı |
| **`ADR-008`** | Yalın Dosya-Öncelikli Kanonik Depo + Faz 1 Bellek-İçi TR Arama (`<5 ms`) → Faz 2 SQLite+FTS5 (`>500`) → `sqlite-vec` | Accepted | `C-05`, `C-09`, gereksiz DB yükü |
| **`ADR-009`** | İki Katmanlı Doğrulama ve Kademeli Kanıt Modeli (`RETRACTED`/`UNVERIFIED` exit 4 + `L1`/`L2`/`L3` + İzole Katman B) | Accepted | `C-10`, `BUG-01`, `BUG-03`, paywall/kitap |
| **`ADR-010`** | Zero-Key Day-1 Keşif (Faz 1: Crossref/EPMC/arXiv/Offline RW + ops. OpenAlex) ve Faz 2 TR Ekosistemi + S2 Politikası | Accepted | `EXT-03`, `EXT-06`, `BUG-02` |
| **`ADR-011`** | MIT-Temiz Python `>=3.11` (3.14 Uyumlu) Belge Ayrıştırma (F1: JATS+`pypdfium2`+`pdfplumber`; F2 `--extra parse`: Docling `<3.14`; `PyMuPDF`/`MinerU` Dışlı) | Accepted | `C-08`, `C-09`, `EXT-05` |
| **`ADR-012`** | Çift Akışlı Gizlilik/Denetim Ayrımı (Git Düz PROV-O `logs/provenance.jsonl` + Çok-Biçimli `ai-disclosure` vs. Git-Dışı `.research/`) | Accepted | `C-11`, `GAP-01`, `BUG-02` |
| **`ADR-013`** | Aşamalı Değerlendirme Piramidi (F1: `pytest`+VCR L1 + Pure-`pytest` Adversarial; F2: Promptfoo L2 + 3-Host Parite + Inspect AI L3) | Accepted | `EXT-22` (dışlandı), Faz 1 hızı |
| **`ADR-014`** | Kontrollü Aşamalı Evrim: Faz 0 LTS Hotfix (`2-3 gün`) → Faz 1 Yalın MVP (`research-intel`, `2-3 hafta`) + `ri migrate-legacy` → Faz 2 → Koşullu Faz 3 | Accepted | `GAP-02`, `BUG-01..12` |

---

## `ADR-001`: Two-Layer Hybrid Orchestration & Non-Linear Core Capability Gates (`CG1`–`CG5`)

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** UC Berkeley MAST çalışması (`arXiv:2503.13657`, 7 çerçeve, 1.600+ iz, $\kappa=0.88$) çoklu-ajan başarısızlıklarının %41–%86+ olduğunu ve ~%68'inin sistem tasarımı (~%44,2) ile doğrulama eksikliklerinden (~%23,5) doğduğunu kanıtlamıştır `[DOĞRULANMIŞ]`. Chroma *Context Rot* (2025, 18 model) uzun bağlamda tüm modellerde performans düşüşünü göstermiştir `[DOĞRULANMIŞ]`. Ayrıca v1 tasarımındaki doğrusal 8 aşamalı (`S0`→`S8_READY_FOR_ADVISOR`) çekirdek durum makinesi TÜBİTAK 2209-A şelalesini çekirdeğe gömdüğü için döngüsel PRISMA derlemesi ve hakem revizyonlu (*revise-and-resubmit*) dergi makalesiyle çatışmaktadır.
- **Karar:**
  1. **İki Katmanlı Ayrım:** Katman 1 (`src/research_intel/`, sıfır LLM çağrısı) tüm deterministik veri, doğrulama ve kapı mantığını yürütür; Katman 2 (Claude Code / Codex / Antigravity) akıl yürütme ve sentezi üstlenir. LangGraph, CrewAI, AutoGen/AG2, Microsoft Agent Framework (birincil doğrulanmış SDK'lar Python ve .NET), OpenAI Agents SDK, Temporal ve Prefect Faz 1'den dışlanır (çifte orkestrasyon yasağı).
  2. **Doğrusal Olmayan 5 Çekirdek Yetenek Kapısı (`state/workflow.json`):** Çekirdekte hiçbir 2209-A aşaması veya `S8_READY_FOR_ADVISOR` yer almaz; yalnızca alan-bağımsız 5 kapı izlenir: **`CG1_WORKSPACE_VALID`**, **`CG2_SOURCES_VERIFIED`**, **`CG3_EVIDENCE_LINKED`**, **`CG4_CLAIMS_AUDITED`**, **`CG5_PACK_VALIDATED`**. İş akışı aşamalarını her Domain Pack kendi bildirir (`pack_stage`).
- **Reddedilen Alternatifler:**
  - *Doğrusal 8 Aşamalı Çekirdek FSM (`S0`→`S8`):* Çekirdeği 2209-A şelalesine kilitler, döngüsel literatür/makale akışlarını bozar.
  - *Harici Python Orkestratör Çerçevesi (LangGraph/CrewAI/MAF):* Çifte orkestrasyon, ikinci API faturası ve host sandbox kırılması yaratır.
- **Sonuçlar:** (+) 3 hostta %100 taşınabilirlik, hem doğrusal fon hem döngüsel makale/PRISMA desteği, L1 $0 test hızı. (−) Başsız (*headless*) toplu LLM akışları koşullu Faz 3'e bırakılır.
- **Geri Dönüş Tetikleyicileri:** Faz 3'te gece-boyu etkileşimsiz toplu LLM taraması tetiklenirse Katman 1 çekirdeğinin üstüne opsiyonel `PydanticAI` + `Prefect 3.0` eklenir.

---

## `ADR-002`: Two-Repo Split & Decoupled Engine Package (`tubitak-2209a-kit` LTS vs. New `research-intel` Engine & Clean Workspaces)

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** Mevcut `tubitak-2209a-kit` deposu `[tool.uv] package = false` (`pyproject.toml:22-23`) nedeniyle motor kodu, 25 skill ve proje verisini aynı kökte birleştirmekte; 14 araç `sys.path.insert` yaması ve 4'lü kod tekrarı taşımaktadır `[DOĞRULANMIŞ: 01-repo-audit]`. Aynı repo içinde yıkıcı yeniden düzenleme yapmak mevcut 2209-A kullanıcılarının Git geçmişini ve çalışan akışını riske atar.
- **Karar:** İki-depolu temiz ayrım uygulanır:
  1. **`tubitak-2209a-kit` (Mevcut Repo → LTS):** Faz 0 hotfix paketi (`v0.1.1`) uygulanır ve kararlı **`v0.1-tubitak-2026`** LTS dalında dondurulur.
  2. **`research-intel` (Yeni Temiz Bağımsız Depo → `v1.0.0+`):** Kurulabilir MIT Python paketi (`src/research_intel/`, CLI `ri`), paylaşımlı çekirdek modüller, `rules/writing-{tr,en}.json`, 12 kanonik skill ve `packs/tubitak-2209a/` (Pack #1).
  3. **Temiz Kullanıcı Çalışma Alanları:** `ri init --pack <id>` ile ayrı Git deposu olarak açılır (`workspace.json`, `state/workflow.json`, `sources/`, `knowledge/`, `analysis/`, `outputs/`, `logs/`, `.research/`); motor yükseltmeleri kullanıcı verisine dokunmaz.
- **Reddedilen Alternatifler:**
  - *Mevcut Repo İçinde Yerinde Büyük Yeniden Düzenleme:* Aktif 2209-A kullanıcılarını kırar ve eski Git kalıntılarını yeni motora taşır.
  - *`package = false` Klonlama Modelini Sürdürmek:* Çoklu proje yönetimini ve 4'lü kod tekrarının temizlenmesini engeller.
- **Sonuçlar:** (+) Sıfır kesintili LTS desteği, temiz yeni motor deposu, aynı makinede sınırsız ayrı araştırma projesi. (−) Kısa süreli iki depo bakımı (LTS yalnız kritik hotfix alır).
- **Geri Dönüş Tetikleyicileri:** 2026 çağrı dönemi tamamlanıp kullanıcılar `ri migrate-legacy` ile `research-intel`'e geçtiğinde `tubitak-2209a-kit` salt-okunur arşivlenir.

---

## `ADR-003`: Declarative Domain Pack Architecture (`packs/<id>/`, Pack-Defined Workflows) & Language-Parameterized Core (`locale: "tr" | "en"`)

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** Mevcut 66 varlığın 18'i 2209-A'ya özgüdür; çekirdeğe T07 etiketleri, Türkçe yazım sabitleri ve kişisel kalıntılar (`KL Body`, `N≥450`, `site`) sızmıştır; `BUG-07` sabit bölüm numarası yüzünden 4 çift alakasız bölümü karşılaştırmaktadır `[DOĞRULANMIŞ: 01-repo-audit, 05-verification-audit]`. Ayrıca uluslararası dergi makalesi veya İngilizce literatür derlemesi yürüten kullanıcılar için Türkçe-kilitli çekirdek engel oluşturur.
- **Karar:**
  1. **Bildirimci Domain Pack (`packs/<pack-id>/`):** Her pack `pack.json` üzerinden `rules/`, `templates/`, `skills/`, `checklists/`, `validators/` ve **kendi iş akışı aşamalarını** (`pack_stage` grafı) bildirir. **`packs/tubitak-2209a/`** Pack #1 olarak Faz 1'de (`scoping → discovery → proposal → tybs_check → advisor_review → execution → final_report`, `section_equivalence_map` ile `BUG-07` ve `"Başlık"` marka taramasıyla `BUG-05` çözümü); `literature-review`, `journal-article`, `thesis` ve `grant-proposal` Faz 2'de teslim edilir.
  2. **Dil-Parametreli Çekirdek (`workspace.json:locale`):** `locale: "tr" | "en"` seçimine göre çekirdek kuralları `rules/writing-tr.json` veya `rules/writing-en.json` ve yazım kılavuzu `references/style-tr.md` veya `references/style-en.md` dosyalarından yüklenir.
- **Reddedilen Alternatifler:**
  - *Türkçe-Sabit Çekirdek:* Uluslararası İngilizce makale ve derleme kullanıcılarını dışlar.
  - *Araştırma Türü Başına Ayrı Fork Repo:* Hata düzeltmelerini $N$ depoya çoğaltır.
- **Sonuçlar:** (+) Çekirdekte kod değiştirmeden hem Türkçe hem İngilizce, hem doğrusal hem döngüsel araştırma türleri desteklenir. (−) Çift dilli kural dosyalarının (`writing-tr.json` / `writing-en.json`) paralel test edilmesi gerekir.
- **Geri Dönüş Tetikleyicileri:** Ek diller (ör. Almanca/Fransızca) istenirse yeni bir `rules/writing-<lang>.json` eklenerek genişletilir; mimari değişmez.

---

## `ADR-004`: Canonical `AGENTS.md` + Thin `CLAUDE.md`, Global-Default Skill Distribution (`--global` / Opt-In `--local`), & Engine CI Mirror (Zero Symlinks)

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** Antigravity (`~/.agents/skills/` ve `.agents/skills/`) ile Codex (`$HOME/.agents/skills/` ve `.agents/skills/`) ortak `.agents/skills/` kökünü kullanırken, Claude Code **`.agents/` altını hiç okumaz** (yalnız `~/.claude/skills/` ve `.claude/skills/` okur) ve `CLAUDE.local.md` eklendiğinde `AGENTS.md` yedeğini sessizce kapatır `[DOĞRULANMIŞ: claude-memory, claude-skills, agy-discovery, codex-skills]`. Windows'ta `core.symlinks=false` committed symlink'leri kırar `[DOĞRULANMIŞ]`. Öte yandan her yeni kullanıcı araştırma projesine 25+ skill'in iki kopyasını koymak kullanıcı depolarını şişirir ve güncelleme sürtünmesi yaratır.
- **Karar:**
  1. **Talimat Köprüsü:** Hem motor deposunda hem her kullanıcı çalışma alanında `AGENTS.md` (kanonik, ≤ 200 satır & ≤ 16 KB) + yalnızca `@AGENTS.md` içeren ince `CLAUDE.md` (sıfır symlink).
  2. **Kullanıcı Çalışma Alanları İçin Global-Varsayılan Skill Kurulumu:** **`ri install-skills --global`** 12 düz skill'i `~/.agents/skills/` (Antigravity + Codex) ve fiziksel ayna `~/.claude/skills/` (Claude Code) altına kurar; böylece kullanıcı proje repolarında **0 kopyalanmış motor skill'i** bulunur.
  3. **Kendine Yeten Ekip Deposu Opsiyonu:** **`ri sync-adapters --local`** istendiğinde çalışma alanına `.agents/skills/` + `.claude/skills/` fiziksel kopya olarak materyalize eder.
  4. **Motor Deposu (`research-intel`):** `.agents/skills/` kanonik kaynak ↔ `.claude/skills/` CI-kapılı fiziksel ayna (`CI-G1`..`CI-G8`, sıfır Git symlink).
- **Reddedilen Alternatifler:**
  - *Her Kullanıcı Projesine Zorunlu Yerel Skill Kopyalama:* Araştırmacının proje Git deposunu motor dosyalarıyla kirletir ve sürüm kayması üretir.
  - *Git Symlink Kullanımı:* Windows 11 varsayılan Git klonlarında ve Claude Code `Edit`/`Write` altında kırılır.
- **Sonuçlar:** (+) Tertemiz kullanıcı araştırma repoları, tek komutlu global motor güncellemesi, Windows/macOS/Linux ve 3 hostta %100 deterministik çalışma. (−) Global kurulum yapmamış ekip arkadaşlarının ilk kez `ri install-skills --global` çalıştırması veya ekip liderinin `--local` açması gerekir.
- **Geri Dönüş Tetikleyicileri:** Claude Code `~/.agents/skills/` ve `.agents/skills/` keşfini yerel desteklediğinde `~/.claude/skills/` ve `.claude/skills/` fiziksel aynaları tek adımda kaldırılır.

---

## `ADR-005`: 12 Consolidated Focused Lifecycle Skills (9 Core + 3 Pack #1, Progressive Disclosure) & Strict 5-Field Frontmatter Intersection

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** Mevcut 25 skill'in tamamı tek dosya olup `references/` kademeli yüklemesini hiç kullanmamaktadır `[DOĞRULANMIŞ: 01-repo-audit]`. Codex CLI `v0.176.0+` başlangıç listesinde `description` alanını varsayılan gizler (`omit_skill_descriptions = true`, %2 bağlam sınırı) `[DOĞRULANMIŞ: codex-skills]`; Antigravity `.agents/skills/` altını yalnız **1 düzey** tarar, 24.000 baytta kırpar ve `skills.json` filtrelerinde çevrimiçi/yerel wildcard çelişkisi (`AGY-07`) vardır `[DOĞRULANMIŞ]`. Claude Code dışındaki istemciler 14 Claude uzantısını (`context: fork`, `argument-hint`, `!` enjeksiyonu, `${CLAUDE_*}`) ve uyumsuz `allowed-tools` adlarını reddeder veya yok sayar `[DOĞRULANMIŞ]`. 25 parçalı küçük skill yerine yaşam döngüsüne oturan az sayıda özlü skill hem tetikleme kesinliğini hem bakım hızını dramatik biçimde artırır.
- **Karar:**
  1. **12 Birleştirilmiş Odaklı Skill (9 Çekirdek + 3 Pack #1):**
     - *Çekirdek (9):* `init-research-workspace`, `design-research-study`, `discover-academic-sources`, `verify-academic-sources`, `extract-paper-evidence`, `synthesize-literature-claims`, `analyze-and-visualize-data`, `write-and-publish-manuscript`, `audit-and-review-research`.
     - *Pack #1 `tubitak-2209a` (3):* `tubitak-2209a-prepare-proposal`, `tubitak-2209a-prepare-final-report`, `tubitak-2209a-sync-call-rules`.
  2. **Kademeli Açıklama (`references/*.md`):** Her `SKILL.md` ≤ 500 satır & ≤ 24.000 bayt tutulur; uzun kontrol listeleri, TR/EN stil rehberleri ve T07/TYBS ayrıntıları 1 düzey derinlikteki `references/*.md` dosyalarına alınır.
  3. **Düz 1-Düzey Materyalizasyon & Sıkı 5-Alan Frontmatter:** Yalnızca `name`, `description` (zorunlu) + isteğe bağlı `license`, `compatibility`, `metadata`. `allowed-tools`, `context: fork`, `` !`cmd` ``, `${CLAUDE_*}` ve manifest wildcard/regex (`AGY-07`) CI'da (`CI-G3`/`CI-G4`) engellenir.
- **Reddedilen Alternatifler:**
  - *25 Parçalı Skill Envanterini Birebir Taşımak:* Codex `v0.176+` ad-bazlı yönlendirmede çakışma/gürültü yaratır ve solo geliştiricinin bakım yükünü ikiye katlar.
  - *İç İçe `packs/` Skill Dizinleri veya Claude Uzantı Alanları:* Antigravity'de sessizce atlanır, Codex/API'de kırılır.
- **Sonuçlar:** (+) 3 hostta yüksek tetikleme isabeti, %52 daha az skill bakım yüzeyi, sıfır kırpma. (−) Mevcut 25 skill'in içeriği 12 skill + `references/*.md` altına kayıpsız birleştirilmelidir (`08-migration-plan.md`).
- **Geri Dönüş Tetikleyicileri:** Tek bir skill'in gövdesi + referansları belirgin iki bağımsız uzmanlığa ayrışırsa (ve 24 KB sınırını zorlarsa) yeni bir odaklı skill bölünebilir.

---

## `ADR-006`: CLI-First Tool Surface (`ri <cmd> --json`, PowerShell 5.1 `--input`/`stdin`) in Phases 1–2; Trigger-Gated Phase 3 Thin MCP `2026-07-28`; A2A Permanently Rejected

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** MCP `2026-07-28` durumsuz `_meta`, `server/discover` ve Form+URL Elicitation getirip `Roots`/`Sampling`/`Logging`'i DEPRECATED ilan etmiştir; ancak resmî *Local Server Security* dokümanı yerel `stdio` sunucularında **sandbox olmadığını** (tam kullanıcı OS yetkisi, `~/.ssh`, `.env`, ağ çıkışı) açıkça uyarır `[DOĞRULANMIŞ: mcp-local-security]`. Üç host 3 farklı MCP config şeması (`.mcp.json`, `.agents/mcp_config.json`, trusted `.codex/config.toml`) ister `[DOĞRULANMIŞ]`. Ayrıca mevcut `init_project.py:79-83` Windows PowerShell 5.1'de ham CLI JSON tırnak yutması yaşamaktadır `[DOĞRULANMIŞ]`. A2A `v1.0.0` ise uzak kurumlar-arası opak ajanlar içindir `[DOĞRULANMIŞ: a2a-llms]`.
- **Karar:**
  1. **Faz 1–2 %100 CLI-First:** Tüm yetenekler `uv run ri <cmd> --json` üzerinden sunulur; yapısal veri alan her alt-komut Windows PowerShell 5.1 UTF-8 güvenliği için **`--input <dosya>` ve `stdin`** destekler. Sıfır şema token vergisi, 0 MCP config borcu ve host terminal sandbox (MXC / AppContainer / Claude) uyumu sağlanır.
  2. **Faz 3 (Koşullu — Tetikleyici-Kapılı) İnce MCP `2026-07-28`:** Yalnızca kabuksuz istemci, uzak OAuth 2.1 Streamable HTTP veya Antigravity MCP Apps (`ui://`) gerektiğinde aynı Python çekirdeğini saran 3–5 kaba taneli araçlık `src/research_intel/mcp_server.py` (path-traversal kilidiyle) açılır.
  3. **A2A `v1.0.0` Kalıcı Red:** Yerel-öncelikli Research Intelligence OS için OVERKILL/YAGNI olarak kalıcı reddedilir.
- **Reddedilen Alternatifler:**
  - *Faz 1 MCP-Only:* 3 ayrı config bakımı, Windows `spawn ENOENT`/kapatma yarışları ve yerel stdio sandbox eksikliği.
  - *A2A Sunucu Topolojisi:* Tek kullanıcı/küçük ekip yerel Git çalışma alanında gereksiz ağ sunucusu ve opaklık.
- **Sonuçlar:** (+) En yüksek Windows/CI kararlılığı, en düşük token maliyeti ve geliştirme hızı. (−) Kabuksuz web-only istemciler Faz 3'e kadar kapsam dışıdır.
- **Geri Dönüş Tetikleyicileri:** Kabuksuz masaüstü/web istemcisi veya Antigravity `ui://` etkileşimli kanıt gezgini somut kullanıcı talebi haline geldiğinde Faz 3 ince MCP sarmalayıcısı açılır.

---

## `ADR-007`: Phase 2 Optional Three-Target Role Compiler (`specs/roles/*.yaml` -> `.claude/agents/*.md`, `.agents/agents/*.md`, `.codex/agents/*.toml`)

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** Taslağı yazan bağlam ile doğrulayan/eleştiren bağlamın ayrılması (*self-confirmation bias* kırımı) kritik olmakla birlikte `[DOĞRULANMIŞ]`, üç platformun özel alt-ajan tanımları tamamen uyumsuzdur (Claude `.claude/agents/*.md`, Antigravity `.agents/agents/*.md` [yanlış araç adı takılmaya yol açabilir], Codex `.codex/agents/*.toml` [üst sandbox/MCP'yi ezemez]) `[DOĞRULANMIŞ: 02-platform-portability]`. Faz 1 Yalın MVP'nin 2–3 haftalık hedefine 3-hedefli bir rol derleyicisi eklemek gereksiz teslim riski doğurur; oysa Faz 1'de `ri audit prepare-entailment` zaten herhangi bir taze alt-ajan veya ayrı oturumla eksiksiz çalışır.
- **Karar:** 3-hedefli rol derleyicisi (**`specs/roles/*.yaml` → `.claude/agents/*.md`, `.agents/agents/*.md`, `.codex/agents/*.toml`** + Antigravity araç izin listesi doğrulaması `CI-G7`) **Faz 2'de opsiyonel yetenek** olarak geliştirilir. Faz 1'de çekirdek akışlar ve Katman B entailment, derlenmiş rol dosyaları olmadan host-yerli standart alt-ajan / taze oturum protokolüyle eksiksiz çalışır.
- **Reddedilen Alternatifler:**
  - *Faz 1 MVP'de Zorunlu 3-Hedefli Derleyici:* 2–3 haftalık MVP teslimatını şişirir; derleyici olmadan da Katman B bağlam yalıtımı sağlanabilir.
  - *Yalnız 2 Hedefli (Antigravity Hariç) Derleyici:* Antigravity'nin doğrulanmış `.agents/agents/*.md` desteğini atlar (`C-04`).
- **Sonuçlar:** (+) Faz 1 yalın ve hızlı çıkar; Faz 2'de 3 platformun tamamında tek kaynaklı rol otomasyonu kazanılır. (−) Faz 1'de izole doğrulama çağrısı skill yönergesiyle hostun standart alt-ajan/oturum açmasına güvenir.
- **Geri Dönüş Tetikleyicileri:** Üç platform ortak bir açık alt-ajan manifest standardında birleşirse derleyici tek standart hedefe indirgenir.

---

## `ADR-008`: Lean File-First Canonical Store (CSL-JSON + CESA JSONL + Flat PROV-O) + Phased Search (In-Memory F1 -> SQLite+FTS5 F2 -> Opt-In `sqlite-vec`)

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** Mevcut `literature-matrix.xlsx` ikili kanonik depo olduğundan Git diff/merge imkânsızdır; `references.json` CSL-JSON uyumlu değildir `[DOĞRULANMIŞ: 01-repo-audit]`. Öte yandan ilk 3–6 aydaki tipik 2209-A, makale ve tez projeleri **20–300 kaynak** içerir; `<500` kaynak için Faz 1'de ayrı bir SQLite+FTS5 senkronizasyon/tetikleyici/migrasyon katmanı kurmak ve `logs/provenance.jsonl` her satırına tam JSON-LD `@context` tekrarlamak gereksiz mühendislik yüküdür.
- **Karar:**
  1. **Yalın Git-İzlenen Kanonik Depo:** `workspace.json` (`locale`), `state/workflow.json` (`capability_gates` + `pack_stage`), `sources/catalog.json` (CSL-JSON + doğrulama/retraction/VoR/evidence_tier), `knowledge/evidence.jsonl`, `knowledge/claims.jsonl`, `knowledge/synthesis/` (Obsidian Markdown) ve **`logs/provenance.jsonl`** (W3C PROV-O kavramlarıyla 1-e-1 eşlenen **düz JSONL** — zorunlu JSON-LD `@context` hamallığı YOK; gerektiğinde `ri export prov-jsonld`). Tüm şemalar Pydantic v2 → JSON Schema Draft 2020-12 ile doğrulanır; `library.bib` ve XLSX tek yönlü export olur.
  2. **Aşamalı Arama & İndeksleme:**
     - **Faz 1 (`<500` kaynak):** Saf Python **bellek-içi Türkçe `İ/i/I/ı` katlamalı arama** (`<5 ms`, sıfır indeks senkronizasyon hatası).
     - **Faz 2 (`>500` kaynak):** Atılabilir `.research/index.db` (**SQLite + FTS5** BM25 + SQL JOIN, tek komutla yeniden kurulur).
     - **Faz 2B/3 (Opt-In `--extra semantic`):** **`sqlite-vec`** yalnızca `>2.000` belge veya yoğun TR↔EN kavramsal boşluk eşiğinde açılır; Chroma ve LanceDB dışlanır.
- **Reddedilen Alternatifler:**
  - *Faz 1'de Zorunlu SQLite+FTS5 ve Tam JSON-LD `@context`:* `<500` kaynaklı projelerde gereksiz indeks senkronizasyon kodu ve dosya şişkinliği yaratır.
  - *İkili XLSX Kanonik Depo veya Faz 1 Vektör DB:* Git geçmişini bozar veya Windows CPU'ya 1–2 GB embedding yükü bindirir.
- **Sonuçlar:** (+) Sıfır satıcı kilidi, temiz `git diff`, `<5 ms` sıfır-bakım Faz 1 araması, sorunsuz ölçeklenme yolu. (−) `>500` kaynağa ulaşan kullanıcılar Faz 2 SQLite+FTS5 katmanına geçer.
- **Geri Dönüş Tetikleyicileri:** Tipik kullanıcı projeleri 500 kaynağı geçtiğinde SQLite+FTS5 (`ri index rebuild`) varsayılan açılır; >2.000 belge/TR↔EN eşiğinde `--extra semantic` (`sqlite-vec`) devreye alınır.

---

## `ADR-009`: Two-Layer Verification & Tiered Evidence Model (`RETRACTED`/`UNVERIFIED` Exit 4 + `L1`/`L2`/`L3` + Isolated Layer B Entailment)

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** OpenScholar (*Nature* Şub 2026) ham LLM'lerde %78–90 atıf halüsinasyonu raporlar; mevcut repoda `BUG-01` (hem TÜBİTAK hem APA'da %100 ölü DOI denetimi) ve `BUG-03` (ağ hatasını `CONFLICT` sayma) doğrulanmıştır `[DOĞRULANMIŞ: 05-verification-audit]`. Bununla birlikte gerçek akademik araştırmada her doğrulanmış kaynağın tam metin PDF'i açık erişimli değildir (paywall makaleler, basılı kitaplar, mevzuat/standartlar, indirme bekleyen YÖK tezleri); tüm bu kaynakları "tam metin yok" diye engellemek araştırmacıyı kilitlerken, onları tam metin kanıtıyla aynı kefeye koymak da bilimsel dürüstlüğü bozar.
- **Karar:**
  1. **Sert Fail-Closed Kapı (Çıkış 4):** **`RETRACTED_BLOCKED`** (yalnız meta-araştırma `--allow-retracted-as-subject` istisnasıyla) ve **`UNVERIFIED_BLOCKED`** (var olmayan/uzlaşmayan kaynak) her zaman çıkış kodu `4` ile engellenir. Geçici ağ hataları `NETWORK_UNAVAILABLE` olarak ayrılır (`BUG-03`), çift-biçimli DOI kontrolü zorlanır (`BUG-01`).
  2. **Şeffaf Kademeli Kanıt Modeli (Doğrulanmış Gerçek Kaynaklar İçin):**
     - **`L1_FULLTEXT_SPAN`:** Doğrulanmış JATS XML veya tam metin PDF üzerinde deterministik çıpalı birebir alıntı/sayı.
     - **`L2_ABSTRACT_ONLY`:** Doğrulanmış DOI + yalnız özet (*abstract*); aşırı yöntem/örneklem iddiasına karşı açık uyarı ve sınırlandırma.
     - **`L3_METADATA_CITED`:** Doğrulanmış paywall makale, basılı kitap, yasal standart veya PDF bekleyen YÖK tezi; kullanıcı onaylı (*user-attested*) ve `L1` ile **asla** birleştirilmez/karıştırılmaz.
  3. **Katman B İzole Entailment (Çifte Orkestrasyonsuz):** `ri audit prepare-entailment` bağlam-yalıtımlı minimal JSON paketi üretir (kanıt kademesi ve sınırlılıklar dahil); taze bağlamlı ev sahibi doğrulayıcı alt-ajanı değerlendirip `ri audit record-entailment` ile Pydantic v2 şemasına yazar.
- **Reddedilen Alternatifler:**
  - *Yalnız Tam-Metin PDF Zorunluluğu:* Basılı kitap, paywall temel eser ve mevzuat atfı gereken gerçek akademik çalışmaları bloklar.
  - *Kademesiz "Doğrulandı" Etiketi:* Yalnız özeti okunan kaynağın tam metin kanıtı gibi abartılmasına (overreach) göz yumar.
- **Sonuçlar:** (+) Sıfır uydurma/retracted sızıntısı + gerçekçi akademik kapsama + kademe şeffaflığı. (−) `L2`/`L3` kaynaklara dayanan iddialarda Katman B'nin kesinlik düzeyini daraltma kuralını titizlikle uygulaması gerekir.
- **Geri Dönüş Tetikleyicileri:** Faz 3'te çevrimdışı/CI headless entailment gerekirse opsiyonel yerel NLI veya `PydanticAI` koşucusu eklenir.

---

## `ADR-010`: Zero-Key Day-1 Academic Discovery (Phase 1) & Phase 2 Turkish Ecosystem + Semantic Scholar Policy

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** Şubat 2026 OpenAlex fiyatlandırma değişimiyle anahtarsız kullanım ~$0,10/gün ve 1. sayfa ile sınırlandı (ücretsiz anahtar ~$1,01/gün, tekil lookup $0, veri CC0); mevcut `verify_source.py` (`BUG-02`) anahtarı önbelleğe ve `stderr`'e düz metin sızdırıp cache hash'ini kırıyor `[DOĞRULANMIŞ: 05-verification-audit]`. Unpaywall `/v2/search` 18 Eyl 2026'da `410 Gone` oldu ve **ücretsiz 6 aylık anlık görüntüler emekliye ayrıldı** (`EXT-03`) `[DOĞRULANMIŞ]`. Retraction Watch GitLab deposu günlük açık kamusal CSV sunar ancak bağımsız `CC BY 4.0` LICENSE dosyası içermez (`EXT-06`) `[DOĞRULANMIŞ]`. İlk gün kullanıcıya zorunlu API anahtarı duvarı çıkarmak kurulum sürtünmesini büyütür.
- **Karar:**
  1. **Faz 1 — Zero-Key Day-1 Keşif ve Doğrulama:** İlk kurulumda tek bir API anahtarı almadan anında çalışır: **Crossref Polite (`mailto=`)** + **Europe PMC (JATS XML)** + **arXiv** (1 req/3 sn, zorunlu VoR kontrolü, no-mirroring) + **Offline Retraction Watch CSV** (Crossref & Retraction Watch/CSI atfıyla açık kamusal kaynak — `EXT-06`) + **opsiyonel ücretsiz OpenAlex anahtarı** (`SecretStr` + `sanitize_url()` + `Authorization: Bearer` + bütçe telemetrisi — `BUG-02` tam kapanışı). Unpaywall emekli anlık görüntüleri yerine OpenAlex anlık görüntüleri/verisi referans alınır (`EXT-03`).
  2. **Faz 2 — Türkiye Ekosistemi, Semantic Scholar & Araç Köprüleri:** **TR Dizin** (≥ 2 sn hız limiti, circuit breaker + CSV/XLS offline importer), **DergiPark** (OpenAlex/Crossref/TR Dizin/Harman + dergi OAI-PMH v2.0, HTML scraping YASAK), **YÖK Tez Merkezi** (**kesin HITL:** arama planı → kullanıcı indirir → `ri ingest local`; CAPTCHA/scraping YASAK), **Semantic Scholar** (`x-api-key`, `batch`) ve **Zotero** (7–9 salt-okunur / 10+ yazma + BBT) / **Obsidian** / **Pandoc `--citeproc`** uyumu.
- **Reddedilen Alternatifler:**
  - *İlk Gün Zorunlu OpenAlex + S2 + NCBI Anahtar Duvarı:* Öğrenci ve akademisyenlerin ilk 5 dakikada terk etmesine yol açar.
  - *YÖK Tez / DergiPark HTML Kazıma:* Kırılgan, WAF/CAPTCHA'ya ve etik/ToS kurallarına aykırı.
- **Sonuçlar:** (+) Sıfır sürtünmeli Day-1 deneyimi, `BUG-02` sıfır sızıntı garantisi, Faz 2'de eksiksiz TR + Zotero/Pandoc entegrasyonu. (−) Faz 1'de TR Dizin/YÖK tezleri kullanıcının yerel RIS/BibTeX/PDF içe aktarımıyla (`L3`/`L1`) girer; Faz 2'de otomatik bağlayıcılar eklenir.
- **Geri Dönüş Tetikleyicileri:** YÖK veya DergiPark resmî genel arama API'si yayımlarsa yeni bir keşif adaptörü eklenir.

---

## `ADR-011`: MIT-Clean Python `>=3.11` (3.14-Compatible) Document Ingestion Pipeline (Phase 1 Lightweight -> Phase 2 `--extra parse` Docling ONNX)

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** Mevcut geliştirici ortamı Python 3.14.7 kullanmaktadır `[DOĞRULANMIŞ: 01-repo-audit]`. Bağımsız lisans denetimi `PyMuPDF`'ün **GNU AGPL-3.0**, `Marker` ağırlıklarının **Modified Open RAIL-M** ve `MinerU`'nun saf Apache-2.0 değil özel **MinerU Open Source License** (>100M MAU / >$20M/ay gelir ticari lisans + zorunlu çevrimiçi atıf + otomatik fesih — `EXT-05`) olduğunu doğrulamıştır `[DOĞRULANMIŞ: 05-verification-audit]`. v1'deki çekirdek `requires-python = ">=3.11,<3.14"` kısıtı, yalnızca opsiyonel IBM Docling ONNX tekerleği yüzünden tüm çekirdeği Python 3.14'ten dışlamaktaydı.
- **Karar:**
  1. **Python 3.14 Uyumlu Çekirdek (`requires-python = ">=3.11"`):** Çekirdek paket üst sürüm kilidi taşımaz ve Python `3.11`–`3.14` arasında doğrudan çalışır.
  2. **Faz 1 Yalın MIT-Temiz Ayrıştırma:** Ortak `DocumentParser` → `CanonicalDocument` + `SourceSpan`: **Tier 0 JATS XML** (Europe PMC/PMC) → **Tier 1 `pypdfium2` (Apache-2.0) + `pdfplumber` (MIT)**.
  3. **Faz 2 Opsiyonel `--extra parse` (IBM Docling ONNX, MIT):** Karmaşık çok-sütun/tablo PDF'ler için `docling[onnxruntime]` isteğe bağlı eklenti grubuna alınır; `<3.14` wheel kısıtı **yalnızca `--extra parse` ortam işaretçisine/dokümanına** kapsamlandırılır (Python 3.14 Windows wheel'ları doğrulandığında kaldırılır).
  4. **Kalıcı Lisans Dışlaması:** `PyMuPDF` (AGPL-3.0) ve `MinerU` (non-OSI ticari koşullu lisans — `EXT-05`) çekirdekten ve varsayılan eklentilerden **kalıcı olarak dışlanır**.
- **Reddedilen Alternatifler:**
  - *Tüm Çekirdeği `<3.14` İle Kilitlemek:* Mevcut Python 3.14 kullanıcılarını gereksiz yere engeller.
  - *`PyMuPDF` veya `MinerU` Kullanımı:* MIT lisans hijyenini ve ticari/çevrimiçi kullanım özgürlüğünü bozar.
- **Sonuçlar:** (+) %100 OSI MIT/Apache-2.0 çekirdek, Python 3.14'te kutudan çıktığı gibi çalışma, hafif Faz 1 kurulumu. (−) Çok karmaşık çok-sütun/tablo akademik PDF'lerin üst düzey yapısal çıkarımı Faz 2 `--extra parse` (Docling) ile gelir.
- **Geri Dönüş Tetikleyicileri:** `docling` + `onnxruntime` Python 3.14 Windows wheel'ları CI'da yeşil geçtiğinde `--extra parse` üzerindeki `<3.14` ortam kısıtı kaldırılır.

---

## `ADR-012`: Dual Privacy/Audit Split (Git-Tracked Scrubbed Flat PROV-O `logs/provenance.jsonl` vs. Git-Ignored `.research/`)

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** Mevcut `.gitignore` `logs/ai-use-log.md`'yi dışlayarak ÜYZ geçmişini Git'ten koparırken, `verify_source.py` (`BUG-02`) `OPENALEX_API_KEY`'i önbelleğe ve `stderr`'e sızdırır `[DOĞRULANMIŞ: 05-verification-audit]`. Aynı anda hem 6698 KVKK + gizli anahtar güvenliği, hem de çok-biçimli (TÜBİTAK ÜYZ, IEEE, Elsevier, genel) yapay zekâ beyanı otomasyonu gereklidir.
- **Karar:**
  1. **Git-İzlenen, Gizlilik-Temiz Düz PROV-O Defteri (`logs/provenance.jsonl`):** Her satır W3C PROV-O (`entity`, `activity`, `agent`, `used`, `generated`, `was_derived_from`) kavramlarıyla 1-e-1 eşlenen yalın bir JSON olayıdır (zorunlu JSON-LD `@context` hamallığı yok; isteğe bağlı `ri export prov-jsonld`). Ham prompt, API anahtarı, e-posta ve KVKK katılımcı kişisel verisi Pydantic v2 scrubber tarafından yazım anında reddedilir. **`ri export ai-disclosure --format tubitak-uyz|ieee|elsevier|generic`** deterministik beyan üretir.
  2. **Git-Dışı Özel & Önbellek Katmanı (`.research/{cache,entailment,traces,tmp}/`, `data/raw/`, varsayılan `sources/pdfs/`):** `.gitignore` ile kesin dışlanır; `.research/cache/` dahi `sanitize_url()` ile anahtarsızdır (`BUG-02` tam kapanışı).
- **Reddedilen Alternatifler:**
  - *Ham Sohbet İzlerini Git'e Koymak:* KVKK kişisel verisi ve API anahtarı sızıntısı yaratır.
  - *Her Satırda Zorunlu JSON-LD `@context`:* İnsan okunurluğunu ve dosya boyutunu gereksiz şişirir; isteğe bağlı export yeterli ve temizdir.
- **Sonuçlar:** (+) Hem tam bilimsel soy ağacı hem sıfır KVKK/anahtar sızıntısı; tek defterden 4 farklı kurum/dergi AI beyanı. (−) Tüm CLI yazıcıları `ProvenanceEvent` scrubber sözleşmesine uymak zorundadır.
- **Geri Dönüş Tetikleyicileri:** Harici bir RDF/PROV-O graf arşivine doğrudan akış gerekirse `ri export prov-jsonld` köprüsü kullanılır; kanonik format yalın kalır.

---

## `ADR-013`: Pragmatic Phased Evaluation Pyramid (Phase 1 Pure-`pytest` L1 + Deterministic Adversarial -> Phase 2 Promptfoo L2 + 3-Host Parity + Inspect AI L3)

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** Mevcut 193 test `BUG-01`, API ayrıştırıcıları, PDF yolu ve `sample_report`'u kaçırmıştır `[DOĞRULANMIŞ: 01-repo-audit]`. Anthropic *Demystifying Evals* (Ocak 2026), $\tau$-bench (`pass^k`), DeepResearch Bench (RACE/FACT) ve AstaBench (Inspect AI) çok-turlu değerlendirmenin önemini kanıtlar `[DOĞRULANMIŞ]`. *(Verifier `EXT-22` gereği OpenAI'ın yerel Evals yerine Promptfoo önerdiği doğrulanamadığından karar buna dayanmaz.)* Ancak Faz 1 Yalın MVP'de (2–3 hafta) harici Node/Python eval çerçevelerini (Promptfoo, Inspect AI) baştan zorunlu kılmak geliştirme odağını dağıtır; oysa en kritik güvenlik kapıları (sahte DOI, retracted, Preprint-VoR, sentetik sızıntı, API anahtarı sızıntısı, pack kuralı, prompt-injection zarfı) **saf `pytest` ile %100 deterministik** test edilebilir.
- **Karar:** Pragmatik 2 fazlı değerlendirme piramidi benimsenir:
  - **Faz 1 (Sıfır Harici Eval Çerçevesi, Her PR `<30 sn`, `$0`):**
    1. **L1 Birim/Sözleşme/VCR:** `pytest` + Pydantic v2 + `respx`/VCR.py çevrimdışı HTTP kasetleri + `CI-G1`..`CI-G6`/`CI-G8` (`pass^1 = 1.00`).
    2. **Pure-`pytest` Deterministik Adversarial Paketi:** Uydurma DOI (`ADV-01`), retracted (`ADV-02`), Preprint↔VoR (`ADV-03`), sentetik veri sızıntısı (`ADV-05`), API anahtarı sızıntısı (`BUG-02`), pack kural ihlali (`ADV-07`) ve PDF prompt-injection zarf/izolasyon testi (`ADV-08` deterministik katman) — `%100` yakalama.
  - **Faz 2 (Semantik & Çoklu-Host Olgunlaşma):**
    1. **Promptfoo Semantik L2:** Claim overreach (`ADV-04`), attribution drift (`ADV-06`) ve canlı prompt injection (`ADV-08`, yakalama $\ge \%95$, kritik bypass $= \%0$).
    2. **3-Host Parite Protokolü:** Claude Code, Codex ve Antigravity üzerinde 5 çekirdek altın görev (%100 L1 sözleşme paritesi, $\le 10$ puan sapma bandı).
    3. **Inspect AI L3:** 10–15 altın görevde Citation Precision $\ge \%95$, Recall $\ge \%90$, Hallucination $\le \%2$, MAST $< \%5$, çapraz-aile insan-kalibre ($\kappa \ge 0.80$) hakem ve `pass@3` + `pass^3` ($\ge 0.90$).
- **Reddedilen Alternatifler:**
  - *Faz 1'de Promptfoo + Inspect AI + 3-Host Otomasyonu Zorunluluğu:* 2–3 haftalık solo/küçük ekip MVP'sini boğar.
  - *Yalnız Happy-Path Birim Testleri:* `BUG-01`/`BUG-02` gibi kritik açıkları kaçırır.
- **Sonuçlar:** (+) Faz 1'de sıfır ek altyapı maliyetiyle sert güvenlik/doğruluk koruması; Faz 2'de tam semantik ve çapraz-host kalite garantisi. (−) Semantik overreach/drift otomatik regresyonu Faz 2'de devreye girer (Faz 1'de Katman B izole alt-ajan + insan incelemesiyle karşılanır).
- **Geri Dönüş Tetikleyicileri:** Faz 1 sırasında semantik skill regresyonları sıklaşırsa Promptfoo L2 Faz 2A'nın ilk maddesi olarak öne çekilir.

---

## `ADR-014`: Controlled Phased Evolution — Phase 0 LTS Hotfix (`tubitak-2209a-kit`) -> Phase 1 Lean Core MVP (`research-intel`) + `ri migrate-legacy` -> Phase 2 -> Trigger-Gated Phase 3

- **Durum:** Accepted (v2.0) · **Tarih:** 2026-12-15
- **Bağlam:** Mevcut `tubitak-2209a-kit` aktif kullanılabilen 193 testli bir prototiptir ancak `BUG-01` (%100 ölü DOI denetimi), `BUG-02` (cache+`stderr` API anahtarı sızıntısı) ve ağırlaştırılmış `BUG-07` (4 çift alakasız bölüm karşılaştırması + `1.1`/`1.2` atlama) derhal kapatılmalıdır `[DOĞRULANMIŞ: 01-repo-audit, 05-verification-audit]`. Solo geliştirici + AI ajanları için 6 aylık monolitik bir Faz 1 yerine, 2–3 günlük acil LTS korumasının ardından 2–3 haftada çalışan gerçek bir **Yalın Çekirdek MVP** çıkarmak en yüksek teslim olasılığını verir (`GAP-02`).
- **Karar:** Dört fazlı yalın, ölçülebilir evrim yolu kilitlenir:
  - **Faz 0 (`tubitak-2209a-kit`, `v0.1.1` + `v0.1-tubitak-2026` LTS, 2–3 gün):** `BUG-01..07` + `academic-research:32` ham `curl` + `docx_to_pdf.ps1` CRLF/timeout/`uv` + regresyon testleri → güvenilir LTS dalında dondurma.
  - **Faz 1 — Yalın Çekirdek MVP (`research-intel`, `v1.0.0`, 2–3 hafta):** Yeni temiz repoda yalnız kanıtlanmış çekirdek (`ri` CLI + `--input`/`stdin`, `ri init --pack`, `ri install-skills --global` + ops. `--local`, `ri migrate-legacy`, `CG1`–`CG5`, `packs/tubitak-2209a/` Pack #1, 12 odaklı skill, Zero-Key Day-1 + OpenAlex/Crossref/EPMC/arXiv/Offline RW + Kademeli Kanıt, JATS+`pypdfium2`+`pdfplumber` Python `>=3.11`, yalın JSONL + bellek-içi arama, Katman B entailment köprüsü, `pytest`+VCR + pure-`pytest` Adversarial).
  - **Faz 2 (`v1.1.0`–`v1.2.0`):** Ek Domain Pack'ler (`literature-review`, `journal-article`, `thesis`, `grant-proposal`), TR Ekosistemi (TR Dizin, DergiPark OAI-PMH, YÖK HITL), S2 + Zotero/Obsidian/Pandoc, `--extra parse` Docling ONNX (`<3.14` yalnız extra'da), SQLite+FTS5 (`>500`) + opt-in `sqlite-vec` (`>2.000`), opsiyonel 3-Hedefli Rol Derleyici (`ADR-007`), Agent Plugins v1.0.0 + `.claude-plugin/`, Promptfoo L2 + 3-Host Parite + Inspect AI L3.
  - **Faz 3 (`v2.0.0`, Koşullu — Tetikleyici-Kapılı):** İnce MCP `2026-07-28` + opsiyonel MCP Apps `ui://` + opsiyonel headless `PydanticAI`+`Prefect 3.0`. A2A `v1.0.0` kalıcı red.
- **Reddedilen Alternatifler:**
  - *Aşırı Yüklü Faz 1 (Docling + SQLite + Promptfoo + Inspect AI + 5 Pack Tek Seferde):* Solo/küçük ekipte aylarca çalışan ilk sürümü geciktirir.
  - *Faz 0 Hotfix'i Atlamak:* Mevcut 2209-A kullanıcılarını kritik `BUG-01`/`BUG-02`/`BUG-07` ile baş başa bırakır.
- **Sonuçlar:** (+) 2–3 günde güvenli LTS, 2–3 haftada gerçek kullanıcılarla sınanan yalın `v1.0.0` MVP, `ri migrate-legacy` ile sıfır veri kayıplı geçiş. (−) İleri özellikler (Docling, TR Dizin API, 3-hedefli rol derleyici, L3 Inspect AI) Faz 2'ye disiplinli biçimde ertelenir.
- **Geri Dönüş Tetikleyicileri:** `ri migrate-legacy` mevcut 193+ senaryo paritesini sağlayamazsa `v0.1-tubitak-2026` LTS dalı ek bir çağrı dönemi daha desteklenir.
