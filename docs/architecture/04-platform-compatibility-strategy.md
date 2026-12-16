# 04 — Çoklu Platform Uyumluluk ve Taşınabilirlik Stratejisi (v2.0: Claude Code, OpenAI Codex, Google Antigravity)

> **Belge Rolü:** Teslimat 4 — Platform Uyumluluk Stratejisi (Platform Compatibility Strategy)  
> **Sözleşme Sürümü:** **v2.0** (Bağlayıcı Mühendislik Spesifikasyonu) · **Tarih:** 2026-12-15  
> **Hedef Platformlar:** **Claude Code** · **OpenAI Codex** · **Google Antigravity** (Windows 11 CPU-Öncelikli, macOS, Linux)  
> **İlişkili Belgeler:** [`03-target-architecture.md`](03-target-architecture.md) · [`adrs.md`](adrs.md) (`ADR-004`..`ADR-007`) · [`json/target-architecture.json`](json/target-architecture.json)  
> **Doğrulama Disiplini:** Tüm platform ve protokol olguları 2025–2026 birincil yerel dokümanları ile resmî çevrimiçi spesifikasyonlara dayanır (**`[DOĞRULANMIŞ]`**); Faz 1 doğrulama denetimindeki `AGY-07`, `AGY-08` düzeltmeleri ile v2.0 kararları birebir uygulanmıştır. Hedef strateji hükümleri **`[MİMARİ KARAR]`** ile işaretlenmiştir.

---

## 1. Stratejik Amaç ve v2.0 Taşınabilirlik İlkesi

**Research Intelligence Kit** tek bir ajan ekosistemine kilitlenmeden (**zero vendor lock-in**) aynı çalışma alanı ve aynı bilimsel doğrulama garantileriyle **Claude Code**, **OpenAI Codex** ve **Google Antigravity** üzerinde çalışır. 2025–2026 birincil dokümantasyon analizi kritik bir ayrımı kanıtlamıştır `[DOĞRULANMIŞ]`:

- **Yakınsayan Katmanlar:** Proje talimatları (`AGENTS.md`), beceri paketleri (`agentskills.io` `SKILL.md` 5 çekirdek alanı), kullanıcı-global `~/.agents/skills/` kökü (Antigravity + Codex), kabuk tabanlı Python CLI (`uv run ri <cmd> --json`) ve Antigravity + Codex arasında **Agent Plugins v1.0.0** (`agent-plugins.org`).
- **Tamamen Ayrışan Katmanlar:** Claude Code'un `.agents/` körlüğü (yalnız `.claude/skills/` ve `~/.claude/skills/` okur), özel alt-ajan formatları (`.claude/agents/*.md` vs `.agents/agents/*.md` vs `.codex/agents/*.toml`), yaşam döngüsü hook'ları, MCP yapılandırma dosyaları ve Claude Code'a özgü 14 skill uzantısı.

**v2.0 Temel Strateji `[MİMARİ KARAR]`:** Tüm bilimsel iş mantığı, 5 Çekirdek Yetenek Kapısı (`CG1`–`CG5`) ve doğrulama motoru bağımsız **`research-intel`** deposundaki platformsuz Python çekirdeğinde (`src/research_intel/`, CLI `ri`) yaşar. Kullanıcı araştırma depolarını kopya motor skill'leriyle kirletmemek için **global-varsayılan skill kurulumu (`ri install-skills --global`)** benimsenir; 25 parçalı eski skill seti **12 odaklı yaşam döngüsü skill'ine** (9 Çekirdek + 3 Pack #1) kademeli `references/*.md` açıklamasıyla birleştirilir.

---

## 2. Doğrulanmış Üç-Platform Karşılaştırma Matrisi (2025–2026)

| Boyut | Google Antigravity `[DOĞRULANMIŞ]` | Claude Code `[DOĞRULANMIŞ]` | OpenAI Codex `[DOĞRULANMIŞ]` | v2.0 Bağlayıcı Taşınabilir Kesişim `[MİMARİ KARAR]` |
| :--- | :--- | :--- | :--- | :--- |
| **Proje Talimat Dosyaları** | `AGENTS.md`, `GEMINI.md`, `.agents/rules/*.md` (1-düzey, CWD→repo kökü; alt klasörlere inmez; 24.000 bayt/dosya + 20.000 token bütçe). | `CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md`; `v2.1.277+` yedek `AGENTS.md` (yalnız hiç `CLAUDE*.md` yoksa; `CLAUDE.local.md` yedeği sessizce kapatır; `--add-dir` `AGENTS.md` yüklemez). | `AGENTS.override.md` → `AGENTS.md` → `project_doc_fallback_filenames` (repo kökü→CWD, klasör başına en çok 1 dosya; 32.768 bayt / 32 KiB zincir bütçesi). | **Kanonik kök `AGENTS.md`** (≤ 200 satır & ≤ 16 KB) + yalnızca **`@AGENTS.md`** içeren ince **`CLAUDE.md`** (sıfır symlink). (`ADR-004`) |
| **Skill Keşif Kökleri (Global vs. Proje)** | Global: `~/.gemini/config/skills/` ve **`~/.agents/skills/`** (çakışmada `~/.gemini/config/skills/` kazanır). Proje: `.agents/skills/<name>/SKILL.md` (**1-düzey**). | Global: **`~/.claude/skills/`**. Proje: `.claude/skills/<name>/SKILL.md`. Resmî dokümanda **`.agents/` altındaki hiçbir şeyi okumadığı** açıkça yazılıdır. | Global: **`$HOME/.agents/skills/`**. Proje: `.agents/skills/<name>/SKILL.md` (CWD→repo kökü). `[[skills.config]]` ile kapatılabilir. | **Kullanıcı çalışma alanı varsayılanı:** `ri install-skills --global` → `~/.agents/skills/` + fiziksel ayna `~/.claude/skills/` (0 kopya skill!). **Ekip opsiyonu:** `ri sync-adapters --local`. **Motor deposu:** `.agents/skills/` ↔ CI ayna `.claude/skills/`. (`ADR-004`) |
| **Skill Keşif Tuzakları & Bütçeler** | 1-düzey tarama (iç içe `packs/` sessizce atlanır); ön-yüklü gövde **24.000 bayt** kırpma; tek okuma 800 satır / 46.080 bayt; 20.000 token ortak bütçe. | Alt dizin skill'leri sandbox açıkken otomatik yüklenmez; `description`+`when_to_use` 1.536 kar. kırpma; upload/API 6 standart alan dışında **sert hata** verir. | **Codex CLI `v0.176.0+`:** Başlangıç skill listesinde **`description` alanını varsayılan gizler** (`omit_skill_descriptions = true`), yalnız ad + yol gider (%2 bağlam sınırı). | **12 odaklı düz skill** (9 Çekirdek + 3 Pack #1), kendi kendini anlatan fiil-nesne kebab-case (`verify-academic-sources`, `tubitak-2209a-prepare-proposal`), `SKILL.md` ≤ 500 satır & ≤ 24 KB + `references/*.md` kademeli yükleme. (`ADR-005`) |
| **Skill Frontmatter Şeması** | `name` (yerel kılavuzlar klasör adıyla eşleşmesini zorunlu kılar), `description`, isteğe bağlı `disable-slash-command`. | 20 alan: Agent Skills 6 + 14 Claude uzantısı (`context: fork`, `agent`, `argument-hint`, `shell`, `paths`, `hooks`) + `` !`cmd` `` ve `${CLAUDE_*}` makroları. | `name`, `description` (+ isteğe bağlı `agents/openai.yaml` sidecar; diğer hostlar güvenle yok sayar). | **Sıkı 5-alan kesişimi:** `name`, `description` (zorunlu) + isteğe bağlı `license`, `compatibility`, `metadata`. `allowed-tools`, `context: fork`, `` !`cmd` ``, `${CLAUDE_*}` **YASAK**. (`ADR-005`) |
| **Özel Alt-Ajanlar (Subagents)** | `.agents/agents/<name>.md` (`subagent: true`, `mainAgent: false`, Antigravity yerel araç adları `read_file`, `run_command` — yanlış araç adı takılmaya yol açabilir!), `run_workflow`, `/swarm`. | `.claude/agents/**/*.md` (camelCase YAML: `tools: Read, Grep, Bash`, `disallowedTools`, `permissionMode`, `isolation: worktree`), deneysel Agent Teams. | **`.codex/agents/*.toml`** (TOML: `name`, `description`, `developer_instructions`; üst oturumun `sandbox_mode`, `approval_policy`, `mcp_servers` ayarlarını **ezemez**!). | **Faz 1:** Host-bağımsız protokol + sıralı fallback (derleyici zorunlu değil). **Faz 2 (opsiyonel):** Nötr `specs/roles/*.yaml` → **3-hedefli derleyici** (`.claude/agents/*.md`, `.agents/agents/*.md`, `.codex/agents/*.toml`). (`ADR-007`) |
| **MCP Proje Yapılandırması** | `.agents/mcp_config.json` (`stdio` + Streamable HTTP; eski `2024-11-05` SSE **yok**; varsayılan lazy loading; plugin `mcp_config.json` OS env var genişletmez; MCP Apps `ui://`). | `.mcp.json` (uzak URL'de `"type"` zorunlu; `${VAR:-def}`; varsayılan MCP Tool Search; MCP `2026-07-28`; workspace trust gerekir). | `.codex/config.toml` (`[mcp_servers.*]`, yalnız **trusted** projelerde; `env_vars` allowlist; `mcp_lazy_stdio_startup`; eski `codex mcp-server` kaldırıldı). | **Faz 1–2: %100 CLI-First** (0 MCP config borcu). **Faz 3 (koşullu, tetikleyici-kapılı):** Tek manifestten 3 config üreten ince MCP `2026-07-28` adaptörü. (`ADR-006`) |
| **Yaşam Döngüsü Hook'ları** | `.agents/hooks.json` (6 olay, yalnız senkron `command`, Windows `cmd /c`, katı camelCase protojson; kullanıcı/workspace **fail-open**, org/politika fail-closed). | `.claude/settings.json` (35 olay, 5 işleyici türü `command`/`http`/`mcp_tool`/`prompt`/`agent` + async; `Bash\|PowerShell`). | `.codex/hooks.json` / `config.toml` (14 olay, `command`+`mcp_tool`, `commandWindows`, hash-tabanlı kullanıcı güven onayı `/hooks`). | **İş kuralları asla hook'a gömülmez** (fail-open riski + 3 uyumsuz şema). Tüm kapılar `ri` CLI (`CG1`–`CG5`) + CI (`CI-G1`–`CI-G8`) içinde yaşar. |
| **Plugin Paketleme & Dağıtım** | Native `plugin.json` (JSONC; kök `hooks.json`) + açık **Agent Plugins v1.0.0/1.1.0** (`plugin.json` + `mcp.json` + `com.google.antigravity/`). | `.claude-plugin/plugin.json` + `.claude-plugin/marketplace.json` (`agent-plugins.org` kök şeması desteklenmez; plugin `CLAUDE.md` yüklenmez). | Açık **Agent Plugins v1.0.0** birincil (`plugin.json` + `mcp.json` + `skills/` + `extensions.com.openai`); eski `.codex-plugin/plugin.json` yedek. | **Faz 2 ikili paket export:** **Agent Plugins v1.0.0** (Antigravity + Codex) + **`.claude-plugin/plugin.json`** (Claude Code). |
| **Windows Terminal Sandbox** | AppContainer / process security environments (**Win 11 24H2 + Ağu 2026+**; kullanıcı profili dışı salt-okunur). | Git Bash / PowerShell izin ve çalışma alanı sandbox kuralları. | **`mxc`** (Microsoft Execution Containers, **Win 11 24H2 `26100.9278+` / 25H2 `26200.9278+`**, admin gerektirmez); `elevated` / `unelevated` yedekleri; `.git`, `.agents`, `.codex` yazma korumalı. | Tüm `ri` çalışma zamanı yazımları yalnızca çalışma alanı verisine ve `.research/` altına yapılır; `.agents`/`.codex`/kullanıcı profili dışına izinsiz yazılmaz. |
| **Programatik SDK** | `google-antigravity` Python SDK (yerel `references/sdk.md`: `Agent`, `LocalAgentConfig`, `CapabilitiesConfig`, `run_interactive_loop`; çevrimiçi `antigravity.google/docs/llms.txt`: Gemma 4/LiteRT/Ollama/vLLM, yapısal JSON, 10 hook, OpenTelemetry — *`AGY-08` atıf düzeltmesi*). | TypeScript & Python **Claude Agent SDK** + `.claude/workflows/*.js`. | TypeScript (`@openai/codex-sdk`) & Python (`openai-codex`, app-server JSON-RPC). | Faz 1–2'de hiçbir host SDK'sına bağımlılık alınmaz; tüm etkileşim standart CLI + dosya kara tahtası üzerindendir. |

> **Verifier Düzeltme Notu (`AGY-07` — Antigravity Manifest Filtreleri):** Çevrimiçi `antigravity.google/docs/customization-discovery.md` `skills.json`/`plugins.json` içinde wildcard (`load-*`) desteklenmediğini bildirirken, yerel `agy-customizations/docs/json_configs.md:37` regex örneği (`"exclude": ["experimental-.*"]`) göstermektedir `[DOĞRULANMIŞ: 05-verification-audit]`. Bu çelişki nedeniyle hiçbir manifest dosyasında wildcard veya regex kullanılmaz; tüm aktif skill'ler doğrudan 1-düzey düz köklerde (`~/.agents/skills/` veya `.agents/skills/`) tutulur `[MİMARİ KARAR]`.

---

## 3. Global-Varsayılan Skill Dağıtımı, 12 Odaklı Skill ve Sıfır-Kayma Mimarisi

### 3.1 `AGENTS.md` + İnce `CLAUDE.md` Köprüsü (`ADR-004`)

Claude Code `v2.1.277+` yerel `AGENTS.md` yedeğine sahip olsa da, varsayılan `claude-md-or-agents-md` modunda kullanıcının kişisel bir `CLAUDE.local.md` eklemesi `AGENTS.md` okunmasını **sessizce kapatır** ve `--add-dir` ile eklenen dizinlerdeki `AGENTS.md` dosyaları yüklenmez `[DOĞRULANMIŞ: code.claude.com/docs/en/memory.md]`. Windows'ta Git `core.symlinks` varsayılan kapalı olduğundan ve Claude Code `Edit`/`Write` symlink üzerinden yazmayı reddettiğinden `[DOĞRULANMIŞ]`, hem motor deposunda hem her kullanıcı çalışma alanında şu ikili zorunludur `[MİMARİ KARAR]`:
1. **`AGENTS.md` (Kanonik):** ≤ 200 satır ve ≤ 16 KB (Antigravity 24 KB ve Codex 32 KiB sınırının güvenle altında).
2. **`CLAUDE.md` (İnce Köprü):** Yalnızca `@AGENTS.md` import yönergesi (sıfır içerik tekrarı, sıfır symlink).

### 3.2 Global-Varsayılan Dağıtım vs. Ekip `--local` Modu (`ADR-004`, `ADR-005`)

v1 yaklaşımında her yeni araştırma projesine 24–25 skill dosyasının iki kopya (`.agents/skills/` + `.claude/skills/`) olarak konması kullanıcı projelerini 50+ motor dosyasıyla şişiriyor ve motor güncellemelerinde tekrarlı sürüklenme yaratıyordu. v2.0 sözleşmesi iki temiz dağıtım kipi sunar `[MİMARİ KARAR]`:

```mermaid
flowchart LR
    subgraph SOURCE["research-intel Motor Paketi (12 Kanonik Skill)"]
        CORE["9 Cekirdek Skill\n(SKILL.md <=24KB + references/*.md)"]
        PACK["3 Pack #1 Skill (packs/tubitak-2209a/skills/)\ntubitak-2209a-prepare-proposal\ntubitak-2209a-prepare-final-report\ntubitak-2209a-sync-call-rules"]
    end

    subgraph INSTALL["Deterministik Yukleyici ve Lint (5-Alan · 1-Duzey · Sifir Symlink)"]
        LINT["ri install-skills --global (Varsayilan)\nveya ri sync-adapters --local (Ekip Opsiyonu)"]
    end

    subgraph GLOBAL["Varsayilan: Kullanici Global Kokleri (Temiz Proje Reposu)"]
        G_AG["~/.agents/skills/ (12 Duz Skill)\nAntigravity + Codex Okur"]
        G_CL["~/.claude/skills/ (Fiziksel Ayna)\nClaude Code Okur"]
    end

    subgraph LOCAL["Opsiyonel (--local): Kendine Yeten Ekip Calisma Alani"]
        L_AG[".agents/skills/ (12 Duz Skill)"]
        L_CL[".claude/skills/ (CI Fiziksel Ayna)"]
    end

    CORE --> LINT
    PACK --> LINT
    LINT -- "Varsayilan (--global)" --> G_AG
    LINT -- "Varsayilan (--global)" --> G_CL
    LINT -. "Opsiyonel (--local)" .-> L_AG
    LINT -. "Opsiyonel (--local)" .-> L_CL
```

- **Kullanıcı Çalışma Alanı Varsayılanı (`ri install-skills --global`):** 12 düz skill `~/.agents/skills/` (Antigravity + Codex) ve fiziksel ayna `~/.claude/skills/` (Claude Code) altına tek seferde kurulur; kullanıcı projesi **0 kopya motor skill'i** ile tertemiz kalır (`AGENTS.md` + `CLAUDE.md` + araştırma verileri).
- **Kendine Yeten Ekip Deposu Opsiyonu (`ri sync-adapters --local`):** Birden fazla araştırmacının global kurulum yapmadan aynı Git klonuyla çalışacağı projelerde, 12 düz skill çalışma alanının `.agents/skills/` + `.claude/skills/` dizinlerine fiziksel kopya olarak materyalize edilir.
- **Motor Deposu (`research-intel`):** `.agents/skills/` kanonik kaynak ve `.claude/skills/` CI-kapılı fiziksel ayna olarak tutulur (`CI-G1`..`CI-G8`).

### 3.3 Birleştirilmiş 12 Odaklı Yaşam Döngüsü Skill'i (`ADR-005`)

Mevcut 25 parçalı skill, Codex `v0.176.0+` bağlam penceresi listesi (%2 bütçe, yalnız `name` + yol) ve Antigravity 20.000 token paylaşımlı özelleştirme bütçesini verimli kullanmak için **12 odaklı skill** ve **1 düzey derinlikte `references/*.md` kademeli açıklamasına** (*progressive disclosure*) birleştirilmiştir `[MİMARİ KARAR]`:

| # | Katman | Kanonik Skill Adı (`name == folder_name`) | Kademeli Yüklenen `references/` Dosyaları |
| :-: | :--- | :--- | :--- |
| 1 | Çekirdek | `init-research-workspace` | `references/workspace-layout.md` |
| 2 | Çekirdek | `design-research-study` | `references/methodology-checklists.md` |
| 3 | Çekirdek | `discover-academic-sources` | `references/search-databases.md` |
| 4 | Çekirdek | `verify-academic-sources` | `references/evidence-tiers.md` |
| 5 | Çekirdek | `extract-paper-evidence` | `references/rcs-rubric.md` |
| 6 | Çekirdek | `synthesize-literature-claims` | `references/synthesis-patterns.md` |
| 7 | Çekirdek | `analyze-and-visualize-data` | `references/stats-and-plots.md` |
| 8 | Çekirdek | `write-and-publish-manuscript` | `references/style-tr.md`, `references/style-en.md`, `references/docx-pdf-rules.md` |
| 9 | Çekirdek | `audit-and-review-research` | `references/audit-checklist.md`, `references/reviewer-rubric.md`, `references/ai-disclosure.md` |
| 10 | Pack #1 (`tubitak-2209a`) | `tubitak-2209a-prepare-proposal` | `references/tybs-rules.md`, `references/budget-timeline.md` |
| 11 | Pack #1 (`tubitak-2209a`) | `tubitak-2209a-prepare-final-report` | `references/t07-template.md` |
| 12 | Pack #1 (`tubitak-2209a`) | `tubitak-2209a-sync-call-rules` | `references/call-update-guide.md` |

- **Sıkı 5-Alan Frontmatter Kesişimi:** Her `SKILL.md` yalnızca `name`, `description` (zorunlu) + isteğe bağlı `license`, `compatibility`, `metadata` içerir. `allowed-tools`, `context: fork`, `agent`, `argument-hint`, `disable-slash-command`, `` !`cmd` `` ve `${CLAUDE_*}` yasaktır (`CI-G3`).

---

## 4. Faz 2 Opsiyonel Üç-Hedefli Rol Derleyicisi (`specs/roles/*.yaml` → 3 Host) (`ADR-007`)

Faz 1 Yalın MVP'de bağlam yalıtımlı Katman B entailment (`ri audit prepare-entailment` → host alt-ajanı veya taze oturum → `ri audit record-entailment`) herhangi bir platforma özel rol dosyası gerektirmeden çalışır. **Faz 2'de** isteğe bağlı alt-ajan rol otomasyonu açıldığında, tek bir nötr **`specs/roles/<role>.yaml`** kaynağından 3 hedef üretilir `[MİMARİ KARAR]`:

| Hedef Platform | Üretilen Dosya | Derlenen Biçim ve Güvenlik Koruması |
| :--- | :--- | :--- |
| **Claude Code** | `.claude/agents/<role>.md` | camelCase YAML: `tools: Read, Grep, Glob, Bash`, salt-okunur profilde `disallowedTools: Edit, Write`. |
| **Google Antigravity** | `.agents/agents/<role>.md` | YAML: `subagent: true`, `mainAgent: false`, `tools: [read_file, run_command, send_message]`. **Derleyici Koruması:** Yanlış yazılmış araç adı alt-ajanı kilitleyebildiğinden `[DOĞRULANMIŞ: agy-subagents]`, yalnızca doğrulanmış yerel araç izin listesinden üretim yapılır (`CI-G7`). |
| **OpenAI Codex** | `.codex/agents/<role>.toml` | TOML: `name`, `description`, `developer_instructions`. Üst oturumun `sandbox_mode`, `approval_policy` ve `mcp_servers` ayarlarını ezemez `[DOĞRULANMIŞ: codex-subagents]`; salt-okunur sınırı CLI girdi/çıktı kapısıyla pekiştirilir. |

---

## 5. CLI-First (Faz 1–2) vs. Koşullu Faz 3 MCP `2026-07-28`, Pluginler ve A2A Reddi (`ADR-006`)

| Değerlendirme Ölçütü | Faz 1–2: Python Core + CLI-First (`uv run ri <cmd> --json`) | Saf MCP-Only | Faz 3 (Koşullu): Dual-Surface (CLI + İnce MCP) |
| :--- | :--- | :--- | :--- |
| **3-Platform Kurulum & Bakım** | **Sıfır ek yapılandırma.** Claude Code, Codex, Antigravity, CI ve terminal aynı tek `ri` komutunu çağırır. | `.mcp.json` (`type` zorunlu), `.agents/mcp_config.json` (eski SSE yok) ve trusted `.codex/config.toml` arasında 3 şema bakımı `[DOĞRULANMIŞ]`. | Çekirdek CLI'da kalır; MCP yalnızca tetikleyici doğduğunda eklenir. |
| **Token Ekonomisi** | **0 başlangıç şema token'ı**; talep üzerine `ri <cmd> --help`. | Antigravity lazy loading ve Claude Code Tool Search şema yükünü ~2k token'a indirir `[DOĞRULANMIŞ]`, ancak önbellek yönetimi gerekir. | Faz 1–2'de 0 vergi; Faz 3'te yalnız **3–5 kaba taneli araç**. |
| **Güvenlik & Sandbox** | Host'un yerel terminal sandbox'ı (Codex MXC, Antigravity AppContainer, Claude sandbox) içinde çalışır `[DOĞRULANMIŞ]`. | **Kritik:** MCP `2026-07-28` yerel `stdio` sunucusu **sandbox değildir** (tam kullanıcı OS yetkisi, `~/.ssh`, `.env`, ağ çıkışı) `[DOĞRULANMIŞ: mcp-local-security]`. | Yerel işler sandbox'lı CLI'da; uzak OAuth 2.1 Streamable HTTP servisleri MCP ile izole edilir. |
| **Windows Kararlılığı** | **Mükemmel:** `--input`/`stdin` ile PowerShell 5.1 UTF-8 determinizmi, sıfır stdio süreç yarışı. | Windows `spawn ENOENT`, `cmd.exe` tırnaklama, 300 ms stdin-kapatma yarışları `[DOĞRULANMIŞ: claude-mcp]`. | Tüm çekirdek L1 `pytest`'te korunur. |

- **Faz 3 MCP `2026-07-28` Tetikleyicileri & Kuralları:** Yalnızca kabuksuz istemciler, uzak OAuth 2.1 SaaS entegrasyonu veya Antigravity **MCP Apps (`ui://`)** kanıt gezgini gerektiğinde açılır. Durumsuz `_meta`, zorunlu `server/discover`, Form+URL Elicitation ve `workspace_root` path-traversal kilidi uygulanır; DEPRECATED olan `Roots`, `Sampling` ve protokol `Logging` kullanılmaz `[DOĞRULANMIŞ: modelcontextprotocol.io/docs/2026-07-28/]`.
- **Faz 2 İkili Plugin Paketleme:** **Agent Plugins v1.0.0** (`agent-plugins.org`, kök `plugin.json`) hem Antigravity hem Codex tarafından benimsenmiştir; Claude Code `.claude-plugin/plugin.json` kullanır `[DOĞRULANMIŞ: EXT-15]`. Faz 2'de tek komutla ikili export üretilir.
- **A2A `v1.0.0` Kalıcı Red (`ADR-006`):** Uzak kurumlar-arası opak ajanlar için tasarlanan A2A (`a2a-protocol.org`) `[DOĞRULANMIŞ: EXT-16]`, yerel-öncelikli Research Intelligence OS için **kalıcı olarak OVERKILL / YAGNI** hükmüyle reddedilir.

---

## 6. Zorunlu CI Taşınabilirlik Kapıları (`CI-G1`..`CI-G8`)

> **Kimlik Ayrımı:** Aşağıdaki **`CI-G1`..`CI-G8`** kapıları motor deposu (`research-intel`) ve ekip `--local` depoları için CI taşınabilirlik kapılarıdır; çalışma alanındaki 5 bilimsel Yetenek Kapısı (**`CG1`..`CG5`**) ile karıştırılmaz.

| # | Kapı Adı | Faz | Denetlenen Kural |
| :-: | :--- | :---: | :--- |
| **CI-G1** | **Fiziksel Ayna Paritesi** | F1 | `.agents/skills/` ile `.claude/skills/` bayt-düzeyi özdeşlik; fazla/yetim dosya yok (`ri sync-adapters --check`). |
| **CI-G2** | **Sıfır Symlink Kuralı** | F1 | `git ls-files -s` taramasında mod `120000` (symlink) sayısı `== 0`. |
| **CI-G3** | **5-Alan Frontmatter & Makro Lint** | F1 | Her `SKILL.md` yalnız `name`, `description`, `license`, `compatibility`, `metadata` içerir; `allowed-tools`, `context: fork`, `` !`cmd` ``, `${CLAUDE_*}`, `Bash(` yasak; `name == folder_name`. |
| **CI-G4** | **1-Düzey Düzlük & 12 Skill İsimlendirme** | F1 | `.agents/skills/` tarama derinliği `== 1`; 12 kanonik fiil-nesne kebab-case skill adı; manifestlerde wildcard/regex yok (`AGY-07`); `references/*.md` en fazla 1 düzey derinlikte. |
| **CI-G5** | **Boyut Bütçeleri** | F1 | `AGENTS.md` ≤ 200 satır & ≤ 16.384 bayt; her `SKILL.md` ≤ 500 satır & ≤ 24.000 bayt. |
| **CI-G6** | **Claude Köprü Doğrulaması** | F1 | `CLAUDE.md` dosyası `@AGENTS.md` içerir ve ≤ 15 satırdır. |
| **CI-G7** | **Rol Derleyici & Araç İzin Listesi** | **F2** | Faz 2'de `specs/roles/*.yaml` etkinleştiğinde: 3 hedef günceldir ve Antigravity `tools` adları doğrulanmış yerel izin listesinde yer alır. |
| **CI-G8** | **UTF-8 (BOM'suz), EOL & Lisans Hijyeni** | F1 | `.py`/`.md`/`.json`/`.yaml`/`.toml` saf LF + UTF-8 (BOM yok); yalnız `.ps1` CRLF; çekirdek bağımlılıklarında sıfır AGPL/GPL/ticari koşullu lisans (`PyMuPDF`, `MinerU` engeli). |

---

## 7. Windows Birinci Sınıf Koruma Kuralları (Windows Guardrails — v2.0)

1. **Sıfır Symlink & Kısa Yollar:** Ne global kurulumda (`~/.agents/skills/` ↔ `~/.claude/skills/`) ne de depoda asla symlink kullanılmaz (`core.symlinks=false` güvenli); kısa ASCII/kebab-case dizin adları klasik MAX_PATH sınırından uzak kalır.
2. **PowerShell 5.1 UTF-8 & `--input`/`stdin` Sözleşmesi:** Hiçbir `SKILL.md` gövdesinde `curl -s`, `jq`, `grep`, `sed`, `&&` veya bash-özel sözdizimi bulunmaz. Yapılandırılmış JSON/metin alanları alan tüm `ri` komutları `--input <dosya>` ve `stdin` (UTF-8) kabul ederek Windows PowerShell 5.1'in JSON tırnak yutma (`init_project.py:79-83`) ve `cp1254` kodlama sorunlarını kökten ortadan kaldırır.
3. **Python 3.14 Uyumlu Çekirdek (`requires-python = ">=3.11"`):** v2.0 çekirdeği (`pydantic>=2`, `httpx`, `pypdfium2`, `pdfplumber`, stdlib) Python `3.11`–`3.14` arasında doğrudan çalışır; `<3.14` tekerlek kısıtı yalnızca Faz 2 opsiyonel `--extra parse` (`docling[onnxruntime]`) grubunda ortam işaretçisi/dokümanla sınırlandırılır (Windows CI matrisinde Python `3.11`, `3.13` ve çekirdek `3.14` doğrulanır).
4. **UTF-8 (BOM'suz) ve LF Determinizmi:** Tüm Python dosya I/O'su açık `encoding="utf-8"` ve `newline="\n"` kullanır; CLI girişinde `sys.stdout.reconfigure(encoding="utf-8", errors="replace")` tek noktada çalışır (`BUG-11` düzeltmesi).
5. **Yerel Sandbox Uyumluluğu (Codex MXC & Antigravity AppContainer):** Codex `mxc` (Win 11 24H2 `26100.9278+` / 25H2 `26200.9278+`) `.git`, `.agents`, `.codex` dizinlerini yazma korumalı tutar; Antigravity AppContainer (Win 11 24H2 Ağu 2026+) kullanıcı profili dışını salt-okunur yapar `[DOĞRULANMIŞ]`. Çalışma zamanı yazımları yalnız çalışma alanı verisine ve `.research/` altına yapılır; geçici dosyalar `%TEMP%` yerine `.research/tmp/` altında üretilip temizlenir (`BUG-09` çözümü).
6. **PDF/Word Dönüşüm Dayanıklılığı (`BUG-10`):** `docx_to_pdf.ps1` saf CRLF (`.gitattributes` uyumlu), sıfır iç `uv` çağrısı, tek Word COM oturumu, `timeout=120s` ve Word yoksa temiz LibreOffice `soffice` yedeği ile çalışır.
