<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/brand/wordmark-dark.svg">
    <img src="docs/brand/wordmark-light.svg" alt="bloodtype" width="260">
  </picture>
</p>

<p align="center">
  <a href="https://thefreeintelligencecompany.github.io/typo/">Website</a> ·
  <a href="https://thefreeintelligencecompany.github.io/typo/docs/">Docs</a>
</p>

# BloodType

**BloodType** is a fast, lightweight, standalone coding-agent harness written in [Blood](https://blood-lang.org/) (MIT licensed) with built-in **confidential, hardware-verified private models (TIMP on Base mainnet)** alongside your own provider API keys. It is a Blood port of [typo](https://github.com/TheFreeIntelligenceCompany/typo) with a `blood` default theme and zero ad-supported or training-on-chats providers.

> **Origin & Attribution:** BloodType started as an independent Rust port of [Pi 1.0.0](https://github.com/earendil-works/pi/tree/v1.0.0) by Mario Zechner and the Pi contributors — in our view, the best harness design in the TypeScript ecosystem. We used Pi's battle-tested session format, provider adapters, RPC protocol, and compatibility surface as the v1 foundation for a new Rust harness built for speed, portability, and massive concurrency. See [LICENSE](LICENSE) and upstream notices under `vendor/`, `assets/`, and `tests/reference/LICENSE`.

---

## Vision & Purpose

The future of AI software engineering doesn't match the harnesses we have today. Tomorrow's machines and clusters will run **thousands of subagents simultaneously at extreme speeds**, powered by models serving **thousands of tokens per second**.

Today's agent harnesses are not built for that world:
- They are too heavy on their own, consuming hundreds of megabytes of RAM and hundreds of milliseconds just to boot.
- They aren't engineered for ultra-low-latency, high-throughput inference loops or ephemeral harnesses spun up per micro-task.

People often argue that harness speed doesn't matter because LLM latency dominates. **We believe that assumption is temporary.** As inference speeds approach ordinary API latency and models emit dense, rapid decision streams, harness overhead becomes the bottleneck — especially when spinning up ephemeral agents across embedded devices, cloud sandboxes, and high-density servers.

**BloodType is built for that future:**
- **v1 (Now):** A complete, fast, low-memory coding agent in Blood, compatible with Pi 1.0.0 — for macOS and Linux, with ~3 ms startup, full-screen themed TUI (`blood` default + `obsidian`, `ember`, `nord`, `paper`, `dark`, `light`, `system`), built-in **BloodType Private Models** (`/private-setup` + `/proof` on Base mainnet Intel TDX + NVIDIA H200 Confidential Computing enclaves), interactive `/provider` setup for API keys, custom endpoints and models, several keys per provider, plus guided key repair, and an **embeddable in-process Blood SDK** (`bloodtype.sdk.AgentBuilder`, `bloodtype.sdk.AgentSession`, `bloodtype.sdk.CustomTool`).
- **Next on the Roadmap:**
  - **Native peer-to-peer harness messaging:** Transparent harness-to-harness communication across sandbox infrastructure and separate machines so swarms of BloodType instances can coordinate large bodies of work directly.
  - **Cross-language native bindings:** Thin `napi-rs` (Node/Bun/TS), `PyO3` (Python), and C FFI bindings alongside today's `--mode rpc` process embedding.
  - **Lean sandbox builds & native Blood extensions:** Make the Node.js/JS compatibility layer optional and grow a native Blood tool and extension ecosystem.

---

## Key Capabilities

- **Single native binary:** Written in Blood. 31 MB on disk, 2.9 ms from start to exit for `bloodtype --version`, 4.7 MiB of memory.
- **Five execution modes + MCP server:** Fullscreen & regular interactive TUI, single-shot `-p` print mode, `--mode json` event stream, `--mode rpc` duplex JSONL server, **`bloodtype acp` / `--mode acp`** (inbound Agent Client Protocol JSON-RPC 2.0 server for Zed/JetBrains/Neovim), and **`bloodtype mcp serve`** (general-purpose inbound stdio MCP server).
- **Confidential Private Models + Multi-provider out of the box:** Built-in **BloodType Private Models (TIMP on Base mainnet)** with local Intel TDX + NVIDIA Confidential Computing verification, per-response USDC cost & job/channel receipt details, and `/proof` inspection — plus OpenAI Responses & Codex WebSocket, OpenAI-compatible Chat Completions, Anthropic Messages, Google Gemini & Vertex AI, Amazon Bedrock ConverseStream, Azure OpenAI Responses, Mistral, OpenRouter, Cloudflare Workers AI, OpenCode, GitHub Copilot, Kimi, xAI, Meta, and Radius.
- **[Terminal media](docs/GETTING_STARTED.md#in-terminal-media-preview)** lets you compare images, inspect video frames, play audio with a waveform and rotate OBJ or STL models. Run `bloodtype preview` on a project file or use `/preview` in chat.
- **Skills & session review:** Load local skills with `/skill:<id>` and review past sessions with `/dream`.
- **Built-in coding tools + MCP + Code Mode:** `read`, `write`, `edit` (jsdiff-aligned), `bash`/`powershell`, `grep`/`find`/`ls`, stdio & Streamable HTTP MCP with OAuth and `tool_search`, plus sandboxed QuickJS WASM Code Mode, whose scripts the agent can save and reuse as tools (`/codemode`).
- **Response stats & live account model discovery:** Displays tokens/sec (`tok/s`), elapsed duration, and local finish timestamp under completed responses (`showResponseStats`), and queries authenticated provider endpoints via `/model refresh [provider]` or `bloodtype update --models` so your picker reflects exact account entitlements.
- **Task tracking, verified goals & in-session loops:** Native `todo` tool & `/todo` checklist persisted in Pi v3 sessions, `/goal [--max N] <objective>` autonomous completion + verification loops, and `/loop` + `cron_create`/`cron_list`/`cron_update`/`cron_delete` interval and 5-field cron scheduling.
- **One control panel:** `/panel`, `Ctrl+R` or `bloodtype panel` shows what needs you, agents, git changes, scheduled prompts, MCP servers, skills, permissions and usage on one screen, with keys or the mouse, also while BloodType is answering.
- **First-class decision models & 3-layer permissions:** Native `classify` tool and `bloodtype classify` batch JSONL CLI powered by System-1 classifiers (`typesafe/jev-latest`, Cloudflare System One, or local `llama-cpp-classify`), plus `/permissions` (`unrestricted`, `ask`, `auto`, `read-only`; a new install asks once which way to start) combining deterministic rules (`permissions.json`), hard safety floors, and fail-closed System-1 auto-approval.
- [Idle compaction](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/docs/CONFIGURATION.md#idle-compaction) saves a local work log and reduces large terminal sessions before a known prompt cache expiry. It is on by default and can be disabled in `/settings`.
- **Tree-structured JSONL sessions:** Persistent branching, `/fork`, `/clone`, `/tree`, automatic & manual context compaction, and self-contained HTML transcript export.
- **Optional spending limit:** set **Spending limit per session** in `/settings`, or pass `--spend-limit 5`. BloodType pauses and asks when a session has spent that much. There is no limit unless you set one ([details](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/docs/CONFIGURATION.md#spending-limit-sessionspendlimit)).
- **Minimal Freehand mode (`--freehand` / `/freehand`):** Inspired by Microsoft Research's *Freehand* (`arXiv:2612.02442`) — toggles BloodType into a minimal harness with a ~160-word runtime-only prompt, a single shell tool (`bash`/`powershell`), self-managed editable `<session>.freehand.json` context with automatic rollback on API rejection, and a one-line per-turn `[harness]` token/cost meter.

---

## Quick Start

### 1. Build & Install from Source

Prerequisites: [Blood](https://blood-lang.org/) 0.0.24, **`curl`** on `PATH`, about 34 GB of free memory for the compiler, and *(optional)* **Node.js 24+** only if running JS/TS extensions or Code Mode scripts.

```sh
git clone https://github.com/TheFreeIntelligenceCompany/typo-blood.git
cd typo-blood
blood pkg fetch
blood build --release
cp ./bloodtype ~/.local/bin/bloodtype
bloodtype --version
```

### 2. Test Private Confidential Models (Zero Env Vars Needed)

BloodType ships with Base mainnet TIMP defaults built in—no environment variables required.

**Option A — Inside BloodType (guided setup):**
```sh
bloodtype
```
On first launch choose **BloodType Private Models (TIMP)**—or run `/private-setup` anytime inside BloodType. It installs the hardware verifier, shows your Base wallet address + QR code (`Tab` copies), polls every 5 seconds until USDC + ETH arrive, and activates the private model automatically.

Once funded, ask any question:
- Every reply shows elapsed time, `tok/s`, exact **USDC cost**, `job` ID, and `channel` ID.
- Run **`/proof`** to inspect the verified Intel TDX DCAP quote, pinned TLS SPKI, active channel, and enclave-signed receipt.
- Run **`/timp status`**, **`/timp limit 5`**, or **`/timp withdraw <0xDest>`** to manage your wallet inside BloodType.

**Option B — From the command line:**
```sh
bloodtype timp setup                  # installs verifier, shows QR, waits for funds
bloodtype --provider bloodtype -p "Explain hardware attestation in one sentence."
bloodtype timp proof                  # inspect latest verified receipt
bloodtype timp status                 # check Base ETH/USDC balances
bloodtype timp withdraw 0xYourAddress # reclaim expired channels & withdraw free USDC
```

### 3. Or Use Your Own Provider API Key

```sh
export OPENROUTER_API_KEY="your-key"

# Interactive fullscreen TUI
bloodtype

# Single-shot print mode
bloodtype -p --provider openrouter --model openai/gpt-4o-mini "Summarize this repository"

# Streaming JSONL events
bloodtype --mode json --no-session @README.md "List the main CLI modes"

# Duplex RPC mode (for orchestrators / sandboxes)
bloodtype --mode rpc --subagents --peer-bus
```

You can also use `OPENAI_API_KEY` (`--model openai/gpt-5.5`), `ANTHROPIC_API_KEY` (`--model anthropic/claude-opus-4-8`), `GEMINI_API_KEY` (`--model google/gemini-3.1-pro-preview`), `MISTRAL_API_KEY`, or configure any custom OpenAI-compatible endpoint in `~/.bloodtype/agent/models.json`.

To use Claude on your Claude subscription, install Claude Code, run `claude auth login` and choose one of its models in `/model` (`--model claude-code/opus`), where `Shift+Tab` sets how much it thinks. BloodType keeps its own prompt, tools and permissions. BloodType starts `claude` only when it is installed and you have chosen a Claude Code model and sent a message; it never picks Claude Code by itself.

---

## Native Subagents & Secure Inter-Agent Messaging

BloodType ships with a native subagent runtime (`src/subagent.blood`), a cryptographically authenticated messaging bus (`src/bus.blood`), and the Agents section of `/panel` (`/tasks`, alias `/subagents`) for watching and controlling agents.

- **Built-in orchestration tools** (enabled by default in interactive TUI; opt-in via `--subagents` / `--peer-bus` in headless `--mode rpc`, `--mode json`, `-p`):
  - `subagent` — spawn focused child agents concurrently in parallel (`parallel_tool_batch`) or asynchronously (`background: true`), with real-time `tool_execution_update` & `subagent_update` streaming.
  - [Delegate a group](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/docs/FREEPI.md#subagent-delegation) with up to 100 parallel tasks or eight chained ones. For a larger goal, let a planner divide the work and a reviewer check the results. The parent controls permissions and can cancel the group.
  - `send_message` — send authenticated messages to another subagent (`handle` / `id`), `"coordinator"`, `"siblings"`, `"tree"`, `"session:<id>"` (same-folder peer session), or `"workspace"`.
  - `list_peers` — inspect active/completed subagents in the tree plus discovered same-folder peer sessions.
  - `wait_subagent` — await, inspect, or abort background subagents.
- **Dual transports (`SubagentTransportKind`)**:
  - `LocalRpcProcess` (default): spawns isolated `bloodtype --mode rpc --no-extensions` children over an authenticated Unix Domain Socket Tree Bus (`0700` UID-verified runtime dir, `0600` sockets). Capability tokens and inherited API keys are passed strictly via private environment variables — never on CLI argv. While agents are running, in the turn or in the background, one `Esc` only asks: BloodType shows `Press Esc again to stop 3 agents` and the turn goes on. A second `Esc` within five seconds stops the turn and the agents; after that the offer is withdrawn. With no agents running, one `Esc` stops the turn. `X` inside `/tasks` stops one, and RPC `abort` stops them all at once. When the last background agent finishes, BloodType says so; the main agent reads results when it calls `wait_subagent`.
  - `InProcess`: runs child agents directly in-process over `InProcessBus` for the lowest latency.
- **Recursion depth & monotonic safety budgets**:
  - Enforces `--max-subagent-depth` (default `3`), max concurrency (`maxSubagents`, `100`), and tree-wide spawn caps (`maxSubagentsTotal`, `1000`) to prevent fork bombs.
  - Every subagent starts with the rights of its parent session unless the parent restricts it. Native children inherit the active permission mode, tool exclusions and `--no-context-files`. A read-only parent cannot start a coding child. Leaf agents can only use messaging tools that the parent permits. The built-in coordinator may delegate tools enabled for its session, while custom agents are limited to their own tool list.
- **Two local security domains + network-ready seam (`MessageTransport` / `RemoteStreamCodec`)**:
  - **Tree Bus**: ephemeral `0600` UDS + 256-bit random capability token + RFC 2104 HMAC-SHA256 envelopes + `ReplayGuard` + `RateLimiter` + 256 KiB payload cap + sender-identity binding.
  - **Same-Folder Workspace Peer Bus** (`--peer-bus` or `/peers on`): scoped to `ws-<sha256(canonical_cwd)>` with atomic `0600` `workspace.key` and `flock`-locked, stale-PID-pruned `peers.json`. Incoming peer-session messages are forcefully tagged `trust_tier = "workspace_peer"` and wrapped in untrusted-peer framing before LLM injection.
- **Kimi-inspired Visual TUI**:
  - `/tasks` (alias `/subagents`): one row per agent in start order (number, short task name, `working` / `finished` / `stopped` / `failed`, current step or first line of the answer, time) and the selected agent's task, your messages (`waiting, read after this step`, `read`, or `not read: …` with why: `stopped first`, `it failed first` or `it finished first`), recent steps and answer. `Enter` shows everything, `M` messages, `X` stops one and `Shift+X` (or `S`) stops all working agents, both after a confirmation; `PgUp`/`PgDn` or the mouse wheel scroll it, `i` shows internals, `F` filters and `Esc` goes back one step. A message to a finished agent continues its conversation. Side by side from 100 columns, stacked below that.
  - A live panel above the prompt with one row per agent (five, then `+N more · /panel`, working ones first), using the same counts as the footer. Press `Esc` twice to stop all agents. Stopping all agents also stops a running workflow. Rows lead with the agent's given name or role. Asking to start agents shows one line per task, and a finished group shows one line per agent. It stays for a few seconds after the last agent ends. Inline agent cards remain in the transcript (`Ctrl+O` expand).
  - `/peers [on|off|ui]` to inspect or toggle same-folder peer session discovery.
  - `/shells [start <cmd>|stop <id|all>]` — `/shells` opens the panel's Now section: running commands with their output (`X` stops one, after asking), and ended ones below. Output that is not valid UTF-8 is shown with replacement characters. A background command keeps its last 2000 lines and at most 1 MiB, and the last 16 KiB of a longer line; the `background_shell` tool returns at most the last 50 KB. Models can also launch background shell jobs directly via `bash`/`powershell` with `background: true` and optional `label`; running shells surface as `· N background commands still running` in turn summaries and in the footer. When one ends while you are at the prompt, the footer updates and BloodType prints its status and last line of output. A subagent cannot leave a background command behind: commands still running when it finishes are ended, and its answer lists them.
- **Provider Fast & Ultrafast Modes (`/fast`, `--fast`, `--service-tier`)**:
  - **OpenAI & Codex (`openai-responses` / `openai-codex-responses`)**: supports `service_tier` values `fast`, `ultrafast`, `priority`, and `flex`, plus `/fast spark` to quick-switch to `gpt-5.3-codex-spark`.
  - **Anthropic (`anthropic-messages`)**: enables Fast Mode (`"speed": "fast"` + `anthropic-beta: fast-mode-2026-02-01`) when set to `fast`/`priority`/`ultrafast`.
  - Configurable live via `/fast [off|fast|ultrafast|priority|flex|spark]`, `/settings` (`Service tier / Fast mode`), CLI `--fast` / `--service-tier`, or per-child `subagent` tool `service_tier` parameter, with a live `⚡ fast` / `⚡⚡ ultrafast` status-bar badge.

```sh
# Node.js orchestrator driving BloodType --mode rpc --subagents with live nested streaming
node examples/07_subagents_streaming.mjs

# Two independent BloodType sessions in the same folder discovering & messaging each other
python3 examples/08_same_folder_peers.py

```

---

## Extensions

Add your own tools, slash commands and checks in TypeScript or JavaScript. The API is Pi 1.0.0's, and Node.js 24 or newer runs them.

```sh
bloodtype extension new hello     # a working starter
bloodtype extension check hello   # what it registers, or why it fails
```

See [docs/EXTENSIONS.md](docs/EXTENSIONS.md).

---

## Documentation

| Guide | What It Covers |
|---|---|
| [Getting Started](docs/GETTING_STARTED.md) | Installing, authenticating providers (`/login` & API keys), interactive shortcuts, slash commands, and sessions |
| [Extensions](docs/EXTENSIONS.md) | Write your own tools, slash commands and tool-call checks in TypeScript: `bloodtype extension new NAME`, the full API, recipes and troubleshooting |
| [Configuration Reference](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/docs/CONFIGURATION.md) | `BLOODTYPE_AGENT_DIR` (`~/.bloodtype/agent`), `settings.json`, `models.json`, `mcp.json`, `keybindings.json`, project trust, context files, prompts, and skills |
| [RPC & Embedding Guide](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/docs/RPC_AND_EMBEDDING.md) | Driving BloodType programmatically via `--mode rpc` and `--mode json` for automation and cloud sandboxes |
| [Cloud Testing](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/docs/CLOUD_TESTING.md) | The cloud environment and the scheduled tasks that test each release and fuzz one part a week |
| [Architecture Overview](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/docs/ARCHITECTURE.md) | Rust module layout, tool scheduler, session tree, provider transports, and the current JS extension boundary |
| [Runnable Examples](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/examples/README.md) | Self-contained offline & live examples covering print mode, tools, JSON streaming, RPC, sessions, HTML export, MCP, and extensions |
| [BloodType Chromatic](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/examples/chromatic/README.md) | Game Boy Color ROM and Apple silicon Mac app with local dictation, editable prompts and FreePi QR sign-in |

For historical Pi 1.0.0 parity tracking and verification evidence, see [HANDOFF.md](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/HANDOFF.md), [RELEASE_AUDIT.md](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/RELEASE_AUDIT.md), and [docs/upstream-case-reconciliation.md](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/docs/upstream-case-reconciliation.md).

---

## Performance

Release builds of the same version in Blood and in Rust, alternating runs on an Apple M4 Max that was also doing other work. Medians.

| Workload | Runs | Blood | Rust |
|---|---:|---:|---:|
| `--version` | 40 | **2.86 ms** | 5.21 ms |
| `--help` | 40 | **2.92 ms** | 5.09 ms |
| `--describe` | 40 | **3.13 ms** | 5.35 ms |
| `--list-models` (no accounts set up) | 40 | **3.24 ms** | 5.55 ms |
| Open the interface | 20 | 119.5 ms | **113.1 ms** |
| Export a 12 MB session to HTML | 20 | **64.7 ms** | 94.2 ms |
| Open a 12 MB session | 20 | **261 ms** | 266 ms |
| Memory with that session open | 20 | 125 MB | **114 MB** |
| Binary size | | **31 MB** | 42 MB |

---

## Testing & Verification

```sh
# Unit and integration tests in Blood
blood test

# BloodType's original Rust integration tests, run against the Blood binary: see .github/workflows/test.yml
```

---

## Attribution & Licenses

- **BloodType** is © 2026 `dennisonbertram`, licensed under the [MIT License](LICENSE).
- Originally ported from **Pi 1.0.0** (`@earendil-works/pi-coding-agent`, `@earendil-works/pi-ai`, `@earendil-works/pi-tui`, MIT License) by Mario Zechner and the Pi contributors.
- Edit diff alignment adapts `jsdiff` 8.0.4 (BSD 3-Clause, [src/edit/JSDIFF-LICENSE](https://github.com/TheFreeIntelligenceCompany/typo/blob/main/src/edit/JSDIFF-LICENSE)).
- HTML export viewer bundles Marked and Highlight.js under their respective licenses in `assets/export/vendor/`.
- Vendored Rust crates in `vendor/` retain their upstream licenses.
