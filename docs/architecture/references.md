# Ana Kaynakça ve Doğrulama Kaydı (Master Reference Register — v2.0)

> **Belge Kodu:** `references` (Birleşik & Tekilleştirilmiş Ana Kaynak Kaydı · Sözleşme Sürümü: **v2.0**)  
> **Kapsam:** Faz 1 araştırma raporları (`01-repo-audit`, `02-platform-portability`, `03-orchestration-eval`, `04-evidence-knowledge`) ve bağımsız çapraz doğrulama raporu (`05-verification-audit`) genelindeki tüm birincil depo dosyaları, yerel Antigravity dokümanları, 2025–2026 resmî API/platform dokümanları, açık standartlar ve bilimsel yayınların tekilleştirilmiş ana envanteri.  
> **Eşlenik Makine-Okunur Çıktı:** [`json/references.json`](json/references.json)

---

## 1. Doğrulama Özeti ve Etiket Sözleşmesi

- **`CONFIRMED`:** 2025–2026 birincil kaynak, yerel doküman veya doğrudan depo incelemesi ile doğrulanmış kaynak.
- **`CORRECTED`:** Faz 1 taslağındaki ikincil/eksik detay bağımsız doğrulayıcı (`05-verification-audit`) tarafından birincil kaynağa göre düzeltilmiştir (düzeltme kodu ve notu satırda verilir).
- **`UNVERIFIABLE`:** İlgili alt-iddia birincil resmî dokümanda doğrulanamamıştır; mimari dayanaklardan çıkarılmıştır (`EXT-22`).

---

## 2. Depo Birincil Kanıtları (`01-repo-audit` & `05-verification-audit`)

| Ref ID | Başlık / Kapsam | Konum (`c:\Users\bilal\projects\tubitak-2209a-kit`) | Doğrulama | Verifier Notu |
| :--- | :--- | :--- | :---: | :--- |
| `ref_repo_pyproject` | Paketleme, bağımlılıklar ve `package = false` durumu | `pyproject.toml:1-31` | `CONFIRMED` | `REPO-01`: MIT, `>=3.11`, sıfır CLI entry point. |
| `ref_repo_ci` | 3-OS GitHub Actions CI matrisi | `.github/workflows/ci.yml:1-40` | `CONFIRMED` | `REPO-01`: Ubuntu/macOS/Windows, `ruff`, `sync_skills`, `pytest`. |
| `ref_repo_rules_2209a` | 2026 TÜBİTAK 2209-A resmî çağrı kuralları ve T01–T09 SHA-256 | `rules/2209a-2026.json:1-196` | `CONFIRMED` | `REPO-08`: Satır 43 `"Başlık ve öneride"` vs satır 47 `tybs_sections` eksikliği (`BUG-05`). |
| `ref_repo_verify_source` | Çok-kaynaklı DOI doğrulama istemcisi ve önbellek | `tools/verify_source.py:114-316` | `CONFIRMED` | `REPO-05`/`06`: `BUG-02` (`OPENALEX_API_KEY` cache + `stderr:137,140` sızıntısı + cache hash kırılması) & `BUG-03` (timeout→`CONFLICT`). |
| `ref_repo_check_application` | TYBS başvuru biçim ve DOI denetçisi | `tools/check_application.py:132-240` | `CONFIRMED` | `REPO-04`/`08`: `BUG-01` (`_doi_check` hem TÜBİTAK hem APA'da %100 ölü kod) & `BUG-05`. |
| `ref_repo_check_consistency` | Belgeler arası tutarlılık ve bölüm eşleyici | `tools/check_consistency.py:50-195` | `CONFIRMED` | `REPO-10`: `BUG-07` (`"1.1." != "1.1"` + 4 alakasız bölüm çiftinde yanlış-pozitif). |
| `ref_repo_sync_skills` | `.claude/skills` → `.agents/skills` senkron betiği | `tools/sync_skills.py:24-50` | `CONFIRMED` | `REPO-02`: 25 skill eşleşik; hedef mimaride yön ters çevrilir (`C-01`/`ADR-004`). |
| `ref_repo_bibkit` | Kaynakça biçimlendirme ve BibTeX üreticisi | `tools/bibkit.py:91-294` | `CONFIRMED` | `REPO-03`/`04`/`11`: Parantezsiz TÜBİTAK yıl biçimi; `format_entry_apa()` CLI'sız (`BUG-12`). |
| `ref_repo_md2docx` | Markdown → DOCX derleyicisi | `tools/md2docx.py:196,334-335` | `CONFIRMED` | `REPO-07`/`11`: `BUG-04` (`institution_aliases` eksik) & `BUG-11`. |
| `ref_repo_init_project` | Proje başlatma ve `--set-json` işleyicisi | `tools/init_project.py:120-214` | `CONFIRMED` | `REPO-09`: `BUG-06` (`--set-json` tip korumasını atlayıp çıkış 0 verir). |

---

## 3. Ajan Platformları ve Açık Standartlar (`02-platform-portability` & `05-verification-audit`)

### 3.1 Google Antigravity (Yerel Built-in Dokümanlar & Resmî Web Dokümanları)

| Ref ID | Başlık | Konum / URL | Doğrulama | Verifier Notu |
| :--- | :--- | :--- | :---: | :--- |
| `ref_agy_custom_local` | Built-in Skill: `agy-customizations` (+ `docs/{rules,skills,plugins,mcp_servers,json_configs}.md`) | `C:\Users\bilal\.gemini\antigravity\builtin\skills\agy-customizations\SKILL.md` | `CORRECTED` | `AGY-01`,`02`,`04`,`07`: Yerel `json_configs.md:37` regex örneği verirken çevrimiçi doküman wildcard yok der → yalnız tam dizin adı kullan. |
| `ref_agy_hooks_local` | Built-in Skill Docs: Lifecycle Hooks (`hooks.json`) | `C:\Users\bilal\.gemini\antigravity\builtin\skills\agy-customizations\docs\hooks.md` | `CONFIRMED` | `AGY-05`: 6 olay, senkron `command`, katı camelCase protojson. |
| `ref_agy_guide_local` | Built-in Skill: `antigravity_guide` (+ `references/{cli,ide,app,sdk}.md`) | `C:\Users\bilal\.gemini\antigravity\builtin\skills\antigravity_guide\SKILL.md` | `CORRECTED` | `AGY-08`: Yerel `references/sdk.md` temel `Agent`/`LocalAgentConfig` kapsar; ileri SDK özellikleri `ref_agy_llms`'dedir. |
| `ref_agy_plugin_local` | Built-in Skill: `plugin` | `C:\Users\bilal\.gemini\antigravity\builtin\skills\plugin\SKILL.md` | `CONFIRMED` | `AGY-05`: Native plugin yapısı. |
| `ref_agy_workflow_local` | Built-in Skill: `run-workflow` | `C:\Users\bilal\.gemini\antigravity\builtin\skills\run-workflow\SKILL.md` | `CONFIRMED` | `AGY-06`: Python 3.8+, üst düzey `await`, `agent`/`parallel`/`pipeline`/`phase`. |
| `ref_agy_migrate_local` | Built-in Skill: `migrate-agent-settings` | `C:\Users\bilal\.gemini\antigravity\builtin\skills\migrate-agent-settings\SKILL.md` | `CONFIRMED` | `AGY-03`/`04`: Alt-ajan araç adları ve plugin `mcp_config.json` OS env kuralı. |
| `ref_agy_discovery` | Antigravity Docs: Customization Discovery | `https://antigravity.google/docs/customization-discovery.md` | `CONFIRMED` | `AGY-01`/`04`/`07`: 1-düzey tarama, `.agents/mcp_config.json`. |
| `ref_agy_skills` | Antigravity Docs: Agent Skills | `https://antigravity.google/docs/skills.md` | `CONFIRMED` | `AGY-02`: 24.000 bayt ön-yükleme, 800 satır / 46.080 bayt okuma tavanı. |
| `ref_agy_rules` | Antigravity Docs: Rules | `https://antigravity.google/docs/rules.md` | `CONFIRMED` | `AGY-02`: 24.000 bayt kural + 20.000 token bütçe. |
| `ref_agy_subagents` | Antigravity Docs: Custom Subagents | `https://antigravity.google/docs/subagents.md` | `CONFIRMED` | `AGY-03`: `.agents/agents/<name>.md`. |
| `ref_agy_swarm` | Antigravity Docs: Swarm (`/swarm`) | `https://antigravity.google/docs/swarm.md` | `CONFIRMED` | Paylaşılan mesaj panosu & sıfır-token `swarm_wait`. |
| `ref_agy_mcp` | Antigravity Docs: MCP | `https://antigravity.google/docs/mcp.md` | `CONFIRMED` | `AGY-04`: `stdio` + Streamable HTTP, lazy loading, MCP Apps `ui://`. |
| `ref_agy_plugins` | Antigravity Docs: Build Plugins | `https://antigravity.google/docs/build-plugins.md` | `CONFIRMED` | `EXT-15`: Agent Plugins v1.0/1.1 uyumu. |
| `ref_agy_sandbox` | Antigravity Docs: Terminal Sandbox | `https://antigravity.google/docs/sandbox.md` | `CONFIRMED` | Windows AppContainer (Win 11 24H2 + Ağu 2026+). |
| `ref_agy_llms` | Antigravity Online Docs Index (`llms.txt` — Python SDK ileri özellikleri) | `https://antigravity.google/docs/llms.txt` | `CONFIRMED` | `AGY-08`: Gemma 4/LiteRT/Ollama/vLLM, 10 hook, OpenTelemetry SDK atfı. |

### 3.2 Claude Code (Anthropic Resmî Dokümantasyonu)

| Ref ID | Başlık | URL | Doğrulama | Verifier Notu |
| :--- | :--- | :--- | :---: | :--- |
| `ref_claude_memory` | How Claude Remembers Your Project (`CLAUDE.md`, `AGENTS.md`, `.claude/rules`) | `https://code.claude.com/docs/en/memory.md` | `CONFIRMED` | `EXT-09`/`10`: `v2.1.277+` `AGENTS.md` fallback; `@AGENTS.md` Windows önerisi. |
| `ref_claude_skills` | Extend Claude with Skills | `https://code.claude.com/docs/en/skills.md` | `CONFIRMED` | `EXT-10`: `.agents/skills/` okunmaz; 6 alan dışı upload hatası. |
| `ref_claude_subagents` | Create Custom Subagents | `https://code.claude.com/docs/en/sub-agents.md` | `CONFIRMED` | `.claude/agents/**/*.md` camelCase YAML. |
| `ref_claude_dir` | Explore the `.claude` Directory | `https://code.claude.com/docs/en/claude-directory.md` | `CONFIRMED` | Kapsam ve öncelik kuralları. |
| `ref_claude_hooks` | Hooks Reference | `https://code.claude.com/docs/en/hooks.md` | `CONFIRMED` | ~35 olay, 6 işleyici türü, `Bash\|PowerShell`. |
| `ref_claude_mcp` | Connect Claude Code to Tools via MCP | `https://code.claude.com/docs/en/mcp.md` | `CONFIRMED` | `.mcp.json`, MCP Tool Search, v2 runtime. |
| `ref_claude_agent_teams` | Orchestrate Teams of Claude Code Sessions | `https://code.claude.com/docs/en/agent-teams.md` | `CONFIRMED` | Deneysel Agent Teams (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`). |
| `ref_claude_plugins` | Plugin Manifest Reference | `https://code.claude.com/docs/en/plugins/manifest-reference.md` | `CONFIRMED` | `EXT-15`: `.claude-plugin/plugin.json`. |

### 3.3 OpenAI Codex (OpenAI Resmî Dokümantasyonu)

| Ref ID | Başlık | URL | Doğrulama | Verifier Notu |
| :--- | :--- | :--- | :---: | :--- |
| `ref_codex_overview` | Codex Customization Overview | `https://learn.chatgpt.com/docs/customization/overview.md` | `CONFIRMED` | Özelleştirme yüzeyi genel bakış. |
| `ref_codex_agents_md` | Custom Instructions with `AGENTS.md` | `https://learn.chatgpt.com/docs/agent-configuration/agents-md.md` | `CONFIRMED` | 32 KiB bütçe, kökten CWD'ye birleştirme. |
| `ref_codex_skills` | Build Skills (`v0.176.0+`) | `https://learn.chatgpt.com/docs/build-skills.md` | `CONFIRMED` | `EXT-11`: `omit_skill_descriptions = true` varsayılanı. |
| `ref_codex_subagents` | Subagents & Custom Agents (`.codex/agents/*.toml`) | `https://learn.chatgpt.com/docs/agent-configuration/subagents.md` | `CONFIRMED` | `EXT-12`: TOML şeması + üst oturum `sandbox_mode`/`mcp_servers` mirası. |
| `ref_codex_mcp` | Model Context Protocol in Codex | `https://learn.chatgpt.com/docs/extend/mcp.md` | `CONFIRMED` | Güvenilen `.codex/config.toml`, `codex mcp-server` kaldırıldı. |
| `ref_codex_config` | Config Basics (`config.toml`) | `https://learn.chatgpt.com/docs/config-file/config-basic.md` | `CONFIRMED` | Yapılandırma öncelik sırası. |
| `ref_codex_hooks` | Codex Hooks | `https://learn.chatgpt.com/docs/hooks.md` | `CONFIRMED` | 14 olay, hash bazlı kullanıcı onayı. |
| `ref_codex_sandboxing` | Codex Sandbox | `https://learn.chatgpt.com/docs/sandboxing.md` | `CONFIRMED` | `read-only`, `workspace-write`, `danger-full-access`. |
| `ref_codex_win_sandbox` | Codex Windows Sandbox (`mxc`) | `https://learn.chatgpt.com/docs/windows/windows-sandbox.md` | `CONFIRMED` | `EXT-13`: MXC Win 11 24H2 `26100.9278+` / 25H2 `26200.9278+`. |
| `ref_codex_sdk` | Codex SDK (TypeScript & Python) | `https://learn.chatgpt.com/docs/codex-sdk.md` | `CONFIRMED` | `@openai/codex-sdk` & `openai-codex`. |
| `ref_codex_plugins` | OpenAI Developers: Package Your Plugin | `https://developers.openai.com/plugins/build/plugins.md` | `CONFIRMED` | `EXT-15`: Agent Plugins v1.0 + `extensions.com.openai`. |

### 3.4 Açık Ajan Standartları

| Ref ID | Başlık | URL | Doğrulama | Verifier Notu |
| :--- | :--- | :--- | :---: | :--- |
| `ref_std_agentskills` | Agent Skills Open Specification (`SKILL.md`) | `https://agentskills.io/specification.md` | `CONFIRMED` | 02 & 03 tekilleştirildi; 6-alan spec (taşınabilir 5 alan). |
| `ref_std_mcp_versioning` | MCP `2026-07-28`: Versioning | `https://modelcontextprotocol.io/docs/2026-07-28/learn/versioning.md` | `CONFIRMED` | `EXT-14`: Sürüm geçmişi ve `2026-07-28`. |
| `ref_std_mcp_arch` | MCP `2026-07-28`: Architecture Overview | `https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture.md` | `CONFIRMED` | `EXT-14`: Durumsuz `_meta`, `server/discover`. |
| `ref_std_mcp_server` | MCP `2026-07-28`: Server Concepts | `https://modelcontextprotocol.io/docs/2026-07-28/learn/server-concepts.md` | `CONFIRMED` | `tools`, `resources`, `prompts`. |
| `ref_std_mcp_client` | MCP `2026-07-28`: Client Concepts | `https://modelcontextprotocol.io/docs/2026-07-28/learn/client-concepts.md` | `CONFIRMED` | `EXT-14`: `Roots`/`Sampling`/`Logging` DEPRECATED; `Elicitation` aktif. |
| `ref_std_mcp_security` | MCP `2026-07-28`: Local Server Security | `https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/local-server-security.md` | `CONFIRMED` | Yerel `stdio`'da protokol sandbox'ı yok. |
| `ref_std_mcp_best_practices` | MCP `2026-07-28`: Client Best Practices | `https://modelcontextprotocol.io/docs/2026-07-28/develop/clients/client-best-practices.md` | `CONFIRMED` | Araç bütçesi ve güvenlik pratikleri. |
| `ref_std_agents_md` | `AGENTS.md` Official Specification | `https://agents.md/` | `CONFIRMED` | Linux Foundation / AAIF; 60.000+ depo. |
| `ref_std_agent_plugins` | Agent Plugins Specification `v1.0.0` | `https://agent-plugins.org/` | `CONFIRMED` | `EXT-15`: Kök `plugin.json` + reverse-domain `extensions`. |
| `ref_std_a2a` | Agent2Agent (A2A) Protocol `v1.0.0` | `https://a2a-protocol.org/` | `CONFIRMED` | `EXT-16`: Linux Foundation / AAIF; yerel kit için YAGNI. |

---

## 4. Orkestrasyon, OSS Araştırma Sistemleri ve Değerlendirme (`03-orchestration-eval` & `05-verification-audit`)

### 4.1 Orkestrasyon Bilimsel Dayanakları ve Çerçeveler

| Ref ID | Başlık & Yazar/Kurum | URL | Doğrulama | Verifier Notu |
| :--- | :--- | :--- | :---: | :--- |
| `ref_orch_anthropic_effective` | Building Effective Agents (Anthropic, 2024) | `https://www.anthropic.com/engineering/building-effective-agents` | `CONFIRMED` | İş akışı vs. ajan ayrımı. |
| `ref_orch_anthropic_multi` | How We Built Our Multi-Agent Research System (Anthropic, 2025) | `https://www.anthropic.com/engineering/multi-agent-research-system` | `CONFIRMED` | `EXT-23`: +%90,2; %80 token varyansı; ~4× / ~15× token. |
| `ref_orch_anthropic_context` | Effective Context Engineering for AI Agents (Anthropic, 2025) | `https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents` | `CONFIRMED` | Sıkıştırma ve bağlam izolasyonu. |
| `ref_orch_mast` | Why Do Multi-Agent LLM Systems Fail? — MAST (Cemri et al., UC Berkeley, 2025) | `https://arxiv.org/abs/2503.13657` | `CONFIRMED` | `EXT-18`: 1.600+ iz, %41–%86+ hata, ~%44,2 / ~%32,4 / ~%23,5, $\kappa = 0.88$. |
| `ref_orch_chroma_rot` | Context Rot: How Increasing Input Tokens Impacts LLM Performance (Chroma, Jul 2025) | `https://research.trychroma.com/context-rot` | `CONFIRMED` | `EXT-24`: 18 modelde bağlam bozulması. |
| `ref_orch_openai_agents_sdk` | OpenAI Agents Python SDK Documentation | `https://openai.github.io/openai-agents-python/` | `CONFIRMED` | Manager Pattern vs. Handoffs. |
| `ref_orch_langgraph` | LangGraph Documentation (LangChain) | `https://langchain-ai.github.io/langgraph/` | `CONFIRMED` | Faz 1'de çifte-orkestrasyon nedeniyle reddedildi. |
| `ref_orch_pydantic_ai` | PydanticAI Documentation (Pydantic) | `https://ai.pydantic.dev/` | `CONFIRMED` | Faz 2 headless/eval adayı. |
| `ref_orch_crewai` | CrewAI Documentation | `https://docs.crewai.com/` | `CONFIRMED` | Faz 1 reddedildi. |
| `ref_orch_maf` | Microsoft Agent Framework (AutoGen + Semantic Kernel Convergence) | `https://github.com/microsoft/agent-framework` | `CONFIRMED` | `EXT-21` doğrulandı (Python & .NET, MCP+A2A). **`EXT-22`: Go SDK alt-iddiası `UNVERIFIABLE` olarak dışlandı.** |
| `ref_orch_temporal` | Temporal Durable Execution & AI Cookbook | `https://temporal.io/` | `CONFIRMED` | Faz 1–2 overkill. |
| `ref_orch_prefect` | Prefect 3.0 Workflows & Result Caching | `https://www.prefect.io/` | `CONFIRMED` | Faz 2 headless batch adayı. |

### 4.2 9 Açık Kaynak Research Intelligence Sistemi

| Ref ID | Sistem & Yazar/Kurum | URL | Doğrulama | Verifier Notu |
| :--- | :--- | :--- | :---: | :--- |
| `ref_oss_paperqa2` | PaperQA2 (Skarlinski et al., FutureHouse / Edison Scientific, 2024) | `https://arxiv.org/abs/2409.13740` | `CONFIRMED` | RCS + `github.com/Future-House/paper-qa`. |
| `ref_oss_kosmos` | Kosmos: An AI Scientist for Autonomous Discovery (Edison Scientific, 2025) | `https://arxiv.org/abs/2511.02824` | `CONFIRMED` | `EXT-24`: ~1.500 makale yapısal dünya modeli. |
| `ref_oss_storm` | STORM (Shao et al., Stanford OVAL, 2024) | `https://arxiv.org/abs/2402.14207` | `CONFIRMED` | Perspektif-güdümlü sorgulama (`github.com/stanford-oval/storm`). |
| `ref_oss_costorm` | Co-STORM (Jiang et al., Stanford OVAL, 2024) | `https://arxiv.org/abs/2408.15232` | `CONFIRMED` | Yuvarlak masa + dinamik zihin haritası. |
| `ref_oss_openscholar` | OpenScholar & ScholarQABench (Asai et al., Ai2/UW, *Nature* Vol. 650, Feb 2026) | `https://arxiv.org/abs/2411.14199` | `CONFIRMED` | `EXT-17`: 45M OSDS, %78–90 halüsinasyon azaltımı. |
| `ref_oss_deerflow` | DeerFlow 2.0 SuperAgent Harness (ByteDance, 2026) | `https://github.com/bytedance/deer-flow` | `CONFIRMED` | `EXT-19`: İlerleyici `SKILL.md` yükleme. |
| `ref_oss_open_deep_research` | Open Deep Research (LangChain) | `https://github.com/langchain-ai/open_deep_research` | `CONFIRMED` | Netleştirme + sınırlı paralel alt-ajan + sıkıştırma. |
| `ref_oss_gpt_researcher` | GPT Researcher (Assaf Elovic) | `https://github.com/assafelovic/gpt-researcher` | `CONFIRMED` | Breadth×Depth tam içerik çıkarımı. |
| `ref_oss_ai_scientist_v1` | The AI Scientist (Lu et al., Sakana AI, 2024) | `https://arxiv.org/abs/2408.06292` | `CONFIRMED` | Şablonlu uçtan-uca araştırma deneyimi. |
| `ref_oss_ai_scientist_v2` | The AI Scientist-v2 (Yamada et al., Sakana AI et al., 2025) | `https://arxiv.org/abs/2504.08066` | `CONFIRMED` | `EXT-24`: ICLR 2025 workshop 1/3; VLM görsel denetim + doğrulama darboğazı. |
| `ref_oss_sciagents` | SciAgents (Ghafarollahi & Buehler, MIT, 2024) | `https://arxiv.org/abs/2409.05556` | `CONFIRMED` | Kavram grafı + bağımsız Critic rolü. |

### 4.3 Değerlendirme Kıyaslamaları ve Araçları

| Ref ID | Başlık & Kurum | URL | Doğrulama | Verifier Notu |
| :--- | :--- | :--- | :---: | :--- |
| `ref_eval_anthropic_2026` | Demystifying Evals for AI Agents (Anthropic, Jan 2026) | `https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents` | `CONFIRMED` | `EXT-23`: Code+Model+Human grader, `pass@k` vs `pass^k`. |
| `ref_eval_lab_bench` | LAB-Bench / LitQA2 (Laurent et al., FutureHouse, 2024) | `https://arxiv.org/abs/2407.10362` | `CONFIRMED` | Tam-metin bilimsel okuma kıyaslaması. |
| `ref_eval_deepresearch_bench` | DeepResearch Bench — RACE & FACT (Du et al., 2025) | `https://arxiv.org/abs/2506.11763` | `CONFIRMED` | `EXT-24`: 22 alanda 100 doktora-düzeyi görev. |
| `ref_eval_astabench` | AstaBench (Allen Institute for AI, 2025) | `https://arxiv.org/abs/2510.21652` | `CONFIRMED` | `EXT-24`: Inspect AI uyumlu maliyet/araç muhasebesi. |
| `ref_eval_factscore` | FActScore (Min et al., 2023) | `https://arxiv.org/abs/2305.14251` | `CONFIRMED` | Atomik olgusallık ayrıştırma. |
| `ref_eval_alce` | ALCE: Enabling LLMs to Generate Text with Citations (Gao et al., 2023) | `https://arxiv.org/abs/2305.14627` | `CONFIRMED` | Citation Precision / Recall / Entailment. |
| `ref_eval_veriscore` | VeriScore (Song et al., 2024) | `https://arxiv.org/abs/2406.19276` | `CONFIRMED` | Doğrulanabilir/doğrulanamaz iddia ayrımı. |
| `ref_eval_claim_benchmarks` | Scientific Claim Verification & Grounding Literatürü (SciFact, SciCiteVal, CiteEval) | `https://aclanthology.org/` | `CONFIRMED` | Bilimsel entailment & aşırı-iddia taksonomisi. |
| `ref_eval_tau_bench` | $\tau$-bench & `pass^k` Reliability Metric (Yao et al., 2024) | `https://arxiv.org/abs/2406.12045` | `CONFIRMED` | Çok-denemeli tutarlılık metriği. |
| `ref_eval_inspect_ai` | Inspect AI (UK AI Security Institute) | `https://inspect.aisi.org.uk/` | `CONFIRMED` | Faz 2 L3 yörünge/parite çerçevesi (`github.com/UKGovernmentBEIS/inspect_ai`). |
| `ref_eval_promptfoo` | Promptfoo (OpenAI acquired Mar 9, 2026; OSS CLI active) | `https://www.promptfoo.dev/` | `CONFIRMED` | `EXT-20` doğrulandı (Faz 2 semantik L2). **`EXT-22`: "OpenAI yerel Evals yerine öneriyor" alt-iddiası `UNVERIFIABLE` olarak dışlandı.** |

---

## 5. Akademik API'ler, Türkiye Ekosistemi, Belge Ayrıştırma, Veri Modeli & Depolama (`04-evidence-knowledge` & `05-verification-audit`)

### 5.1 Uluslararası API'ler ve Türkiye Ekosistemi

| Ref ID | Başlık & Kurum | URL | Doğrulama | Verifier Notu |
| :--- | :--- | :--- | :---: | :--- |
| `ref_api_openalex_dev` | OpenAlex Developers Documentation | `https://developers.openalex.org/` | `CONFIRMED` | `EXT-01`: API anahtarı, RPS 10/30/50, `abstract_inverted_index`, `is_retracted`. |
| `ref_api_openalex_pricing` | OpenAlex Pricing & Usage-Based Credits | `https://openalex.org/pricing` | `CONFIRMED` | `EXT-01`: $1,01/gün ücretsiz anahtar, tekil lookup $0. |
| `ref_api_openalex_blog` | OpenAlex Blog: Usage-Based Pricing (Feb 24, 2026) | `https://blog.openalex.org/` | `CONFIRMED` | `EXT-01`: 2026 politika geçişi. |
| `ref_api_crossref` | Crossref REST API Documentation | `https://www.crossref.org/documentation/retrieve-metadata/rest-api/` | `CONFIRMED` | Polite Pool (10/3 rps) ve filtreler. |
| `ref_api_crossref_relations` | Crossref Metadata Relationships (`is-preprint-of`, `update-to`) | `https://www.crossref.org/documentation/schema-library/markup-guide-metadata-segments/relationships/` | `CONFIRMED` | Preprint↔VoR ve retraction/EoC ilişkileri. |
| `ref_api_retraction_watch` | Crossref Retraction Watch Open Dataset (GitLab CSV) | `https://gitlab.com/crossref/retraction-watch-data` | `CORRECTED` | `EXT-06`: Günlük açık kamusal CSV doğrulandı; depoda bağımsız `CC BY 4.0` LICENSE dosyası yok (Crossref + RW/CSI atfı zorunlu). |
| `ref_api_crossref_rw_blog` | Crossref & Retraction Watch Open Data Partnership | `https://www.crossref.org/blog/news-crossref-and-retraction-watch/` | `CONFIRMED` | `EXT-06`: Açık kamusal veri seti atıf ve erişim koşulları. |
| `ref_api_semantic_scholar` | Semantic Scholar Academic Graph API (AI2) | `https://www.semanticscholar.org/product/api` | `CONFIRMED` | `x-api-key` 1 rps, `paper/batch`, özel API lisansı. |
| `ref_api_europe_pmc` | Europe PMC RESTful Web Services & Annotations API | `https://europepmc.org/RestfulWebService` | `CONFIRMED` | JATS XML (`fullTextXML`), anahtarsız; sayısal rate-limit cap yayımlanmamış. |
| `ref_api_ncbi_eutils` | NCBI E-utilities Help (PubMed / PMC) | `https://www.ncbi.nlm.nih.gov/books/NBK25497/` | `CONFIRMED` | 3 rps anahtarsız, 10 rps anahtarla. |
| `ref_api_arxiv` | arXiv API Terms of Use | `https://info.arxiv.org/help/api/tou.html` | `CONFIRMED` | 1 req/3 sn, tek bağlantı, CC0 üstveri, mirroring yasak. |
| `ref_api_unpaywall` | Unpaywall REST API Documentation | `https://unpaywall.org/products/api` | `CONFIRMED` | `EXT-02`: `GET /v2/search` 18 Eyl 2026'da `410 Gone`; DOI lookup 100k/gün. |
| `ref_api_unpaywall_snapshot` | Unpaywall Database Snapshots (Retired Notice) | `https://unpaywall.org/products/snapshot` | `CORRECTED` | `EXT-03`: Ücretsiz 6 aylık database snapshots emekliye ayrıldı (OpenAlex aylık anlık görüntüleri veya ücretli Data Feed kullanılır). |
| `ref_api_datacite` | DataCite REST API Documentation | `https://support.datacite.org/docs/api` | `CONFIRMED` | 3.000/1.000/500 istek / 5 dk kademeleri. |
| `ref_api_core` | CORE API v3 Documentation | `https://core.ac.uk/documentation/api` | `CONFIRMED` | Bearer anahtar, dinamik token-bucket (`X-RateLimit-Limit`). |
| `ref_api_orcid` | ORCID Public API Documentation | `https://info.orcid.org/documentation/features/public-api/` | `CONFIRMED` | 12 rps, 25k/100k gün, kesinlikle non-commercial. |
| `ref_tr_dizin` | TÜBİTAK ULAKBİM TR Dizin Geliştirme Portalı | `https://development.trdizin.gov.tr/` | `CONFIRMED` | `EXT-08`: Resmî JSON Search API + IP-ban uyarısı. |
| `ref_tr_dergipark` | TÜBİTAK ULAKBİM DergiPark (OAI-PMH v2.0) | `https://dergipark.org.tr/` | `CONFIRMED` | Dergi bazlı `api/public/oai/{dergi}/` (`oai_dc`). |
| `ref_tr_harman` | ULAKBİM Harman — Türkiye Akademik Arşivi | `https://harman.ulakbim.gov.tr/` | `CONFIRMED` | Kurumsal arşiv OAI-PMH harmanlaması. |
| `ref_tr_yok_tez` | YÖK Ulusal Tez Merkezi | `https://tez.yok.gov.tr/` | `CONFIRMED` | Resmî API yok; CAPTCHA/e-Devlet/telif → sıkı HITL. |

### 5.2 Belge Ayrıştırıcılar, Veri Standartları, İndeksleme & Araç Entegrasyonu

| Ref ID | Başlık & Kurum | URL | Doğrulama | Verifier Notu |
| :--- | :--- | :--- | :---: | :--- |
| `ref_parse_docling` | IBM Docling (LF AI & Data, MIT) | `https://github.com/docling-project/docling` | `CONFIRMED` | `EXT-04`: MIT, Windows CPU + ONNX, `DoclingDocument.prov` (Faz 2 opsiyonel `--extra parse`, `<3.14` kısıtı yalnız bu extra'da). |
| `ref_parse_pypdfium2` | `pypdfium2` (Apache-2.0 / PDFium BSD-3) | `https://pypi.org/project/pypdfium2/` | `CONFIRMED` | `EXT-04`: Hızlı MIT-uyumlu Tier 1 motor. |
| `ref_parse_pdfplumber` | `pdfplumber` (MIT) | `https://github.com/jsvine/pdfplumber` | `CONFIRMED` | `EXT-04`: Koordinatlı karakter/tablo çıkarımı. |
| `ref_parse_pymupdf` | PyMuPDF / PyMuPDF4LLM (GNU AGPL-3.0) | `https://pymupdf.readthedocs.io/` | `CONFIRMED` | `EXT-04`: AGPL-3.0 nedeniyle MIT çekirdekten dışlandı. |
| `ref_parse_grobid` | GROBID Documentation (Apache-2.0) | `https://grobid.readthedocs.io/` | `CONFIRMED` | TEI XML + `teiCoordinates`; Docker/4–8 GB RAM. |
| `ref_parse_marker` | Marker PDF Converter (Datalab) | `https://github.com/datalab-to/marker` | `CONFIRMED` | `EXT-04`: Apache-2.0 kod, Modified Open RAIL-M ağırlıklar. |
| `ref_parse_mineru` | MinerU PDF Toolkit (OpenDataLab) | `https://github.com/opendatalab/MinerU` | `CORRECTED` | `EXT-05`: Saf Apache-2.0 değil; ticari-koşullu özel lisans. |
| `ref_parse_mineru_license` | MinerU Open Source License (`LICENSE.md`) | `https://github.com/opendatalab/MinerU/blob/master/LICENSE.md` | `CONFIRMED` | `EXT-05`: >100M MAU / >$20M/ay gelir ticari lisans + zorunlu atıf + fesih → çekirdekten dışlandı. |
| `ref_data_csl_json` | CSL-JSON Official Schema (`csl-data.json`) | `https://github.com/citation-style-language/schema` | `CONFIRMED` | Kanonik bibliyografi standardı. |
| `ref_data_w3c_prov_o` | W3C PROV-O: The PROV Ontology | `https://www.w3.org/TR/prov-o/` | `CONFIRMED` | Düz JSONL köken şeması 1-e-1 PROV-O eşlemesi (+ opsiyonel `ri export prov-jsonld`). |
| `ref_data_pydantic_v2` | Pydantic v2 JSON Schema (Draft 2020-12) | `https://docs.pydantic.dev/latest/concepts/json_schema/` | `CONFIRMED` | `model_json_schema()` tek sözleşme üreticisi. |
| `ref_data_discourse_graphs` | Discourse Graphs for Scientific Synthesis | `https://discoursegraphs.com/` | `CONFIRMED` | Question–Claim–Evidence–Source düğüm modeli. |
| `ref_store_sqlite_fts5` | SQLite FTS5 Extension (`bm25()`, `unicode61`) | `https://www.sqlite.org/fts5.html` | `CONFIRMED` | Faz 2 türetilmiş yerel indeks (`>500` kaynak; Faz 1 bellek-içi `fold_tr()`). |
| `ref_store_sqlite_vec` | `sqlite-vec` Vector Search Extension | `https://github.com/asg017/sqlite-vec` | `CONFIRMED` | Faz 2B/3 isteğe bağlı hibrit uzantı (`>2.000` belge veya TR↔EN boşluk). |
| `ref_store_duckdb_vss` | DuckDB VSS & FTS Extensions | `https://duckdb.org/docs/stable/extensions/vss.html` | `CONFIRMED` | Yalnız büyük bibliyometri OLAP için opsiyonel. |
| `ref_store_lancedb` | LanceDB Serverless Local Vector DB | `https://lancedb.com/` | `CONFIRMED` | Faz 1–2 için overkill. |
| `ref_interop_zotero` | Zotero Web API v3 & Local API (`localhost:23119`) | `https://www.zotero.org/support/dev/web_api/v3/start` | `CONFIRMED` | `EXT-07`: Zotero 7–9 salt-okunur; Zotero 10+ yazma destekli. |
| `ref_interop_bbt` | Better BibTeX for Zotero (JSON-RPC & Pull Export) | `https://retorque.re/zotero-better-bibtex/` | `CONFIRMED` | Canlı CSL-JSON/BibLaTeX & kararlı `citekey`. |
| `ref_interop_pandoc` | Pandoc User's Guide: Citation Rendering (`--citeproc`) | `https://pandoc.org/MANUAL.html#citation-rendering` | `CONFIRMED` | CSL-JSON → DOCX/LaTeX/PDF derleme. |

---

## 6. Doğrulanamayan ve Mimari Dayanaklardan Çıkarılan Alt-İddialar (`UNVERIFIABLE`)

| Kod | Köken Rapor | Doğrulanamayan Alt-İddia | Mimari İşlem |
| :--- | :---: | :--- | :--- |
| **`EXT-22a`** | `03-orchestration-eval` | Microsoft Agent Framework (MAF) için resmî **Go** SDK desteği olduğu iddiası. | Çıkarıldı; MAF yalnız doğrulanmış Python & .NET SDK'ları ile anılır (ve Faz 1'de zaten reddedilmiştir). |
| **`EXT-22b`** | `03-orchestration-eval` | OpenAI'ın Promptfoo satın almasından sonra kendi yerel Evals ürünü yerine Promptfoo'yu önerdiği iddiası. | Çıkarıldı; yalnızca doğrulanmış 9 Mart 2026 satın alması, OpenAI Frontier entegrasyonu ve açık kaynak CLI devamlılığı (`EXT-20`) kullanıldı. |
