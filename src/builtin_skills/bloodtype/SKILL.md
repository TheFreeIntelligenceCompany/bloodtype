---
name: bloodtype
description: Complete self-knowledge about BloodType — what BloodType is, how it works, its architecture, built-in hardware-verified Private Models (TIMP on Base mainnet), CLI/TUI commands, performance, and how to use, configure, or extend BloodType itself. Load this whenever the user asks about BloodType ("tell me about BloodType", "what can you do", "how does BloodType work"), asks to change settings, model, theme, or permissions, wants to add an MCP server, hook, skill, schedule, or webhook, wants to store a secret, or when BloodType is misbehaving.
---

# About BloodType

**BloodType** is a fast, standalone terminal coding-agent harness written in **Blood** (MIT License).
- **Source:** `https://github.com/TheFreeIntelligenceCompany/bloodtype`
- **Homepage & Docs:** `https://thefreeintelligencecompany.github.io/bloodtype/`
- **Install / Upgrade:** `brew install TheFreeIntelligenceCompany/tap/bloodtype` (upgrade with `brew update && brew upgrade bloodtype`), or the SHA-256 verified script `install.sh`.
- **Performance:** ~2.9 ms native startup (vs ~5.2 ms in Rust), ~31 MB single self-contained binary, ~4.7 MiB idle RSS.

## Built-in Hardware-Verified Private Models (TIMP on Base Mainnet)
BloodType ships with built-in confidential AI on **Intel TDX + NVIDIA H200 Confidential Computing** enclaves settled on **Base mainnet (`chain_id: 8453`)** — with zero environment variables and zero ad-supported providers:
- **Guided setup inside BloodType:** Run `/private-setup` (or `bloodtype timp setup`) to install the local hardware verifier (`timp` + NVIDIA `nvattest`), generate a local `0600` Base wallet (`~/.bloodtype/timp/wallet.key`), display a QR code, and auto-activate `BloodType/Jaython/Qwen4-35B-A3B-FP8-Uncensored` once funds arrive.
- **How verification works:** Before any prompt leaves the machine, the local verifying proxy checks the enclave's Intel TDX v4 DCAP quote against Intel PCS, enforces pinned `MRTD`/`RTMR0–3` measurements via bundled Base mainnet policy, appraises raw NVIDIA H200 CC evidence locally with `nvattest`, and pins the enclave's ephemeral TLS SPKI key (L4 TLS passthrough).
- **Receipts & proof:** Every private answer displays exact **USDC cost**, `job` ID, and `ch` (channel) ID inline. Run `/proof` (or `bloodtype timp proof`) for the full hardware verdict, pinned measurements, active channel, and enclave-signed receipt.
- **Wallet & limits:** `/timp status`, `/timp add`, `/timp limit <usd>`, `/timp reclaim`, `/timp withdraw <0xDest>`. See the built-in `timp` skill for full details and security rules.
- **Bring your own keys too:** Connect Anthropic, OpenAI, Google, OpenRouter, Ollama, vLLM, or any OpenAI/Anthropic-compatible endpoint via `/provider` or `/login`.

## Detailed Topic Guides

BloodType's own documentation is a set of short topic files in the `guide/` folder beside this file. They always match the running version, so read them with the read tool instead of relying on memory:

- `guide/settings.md`, `models.md`, `tools.md`, `mcp.md`, `skills.md`, `secrets.md`, `subagents.md`, `hooks.md`, `extensions.md`, `extensions-reference.md`, `schedule.md`, `statusline.md`, `permissions.md`, `automation.md`, and `index.md` for the layout of the agent folder.
- `bloodtype guide <topic>` prints the same text, but the `bloodtype` on the PATH may be an older version, so prefer the files.
- `bloodtype --help` lists every flag and `bloodtype --describe` outputs the full machine-readable JSON schema.

## Change a setting

1. Read `guide/settings.md` for the keys and the file's location (`~/.bloodtype/agent/settings.json`; a trusted project may add `.pi/settings.json`). Use a documented key: do not invent files or settings that BloodType does not read.
2. Read the file, change only the key you need, and keep it valid JSON. A syntax error makes BloodType ignore the whole file.
3. Tell the user to type `/reload` so it takes effect. If they would rather click through it, `/settings` changes the same file.

## Pick the smallest mechanism

When asked to make BloodType do something new, use the first of these that fits:

| The user wants | Use |
|---|---|
| Hardware-verified private models, Base wallet, or receipts | `/private-setup`, `/proof`, `/timp` (and the built-in `timp` skill) |
| Connect an external provider API key or inspect usage | `/provider`, `/login`, `/usage` (`guide/models.md`) |
| A different model, theme, mode or screen layout | a setting (`guide/settings.md`) |
| Minimal bash-only harness with self-managed context | Freehand mode: `/freehand [on\|off\|status]` or `--freehand` (`guide/tools.md`) |
| Savable, reusable multi-agent DAG workflows | `/workflow` (`/wf`) or `load_tools("workflow")` (`guide/subagents.md`) |
| Interactive hands-on walkthrough of BloodType features | Tutorial mode: `/tutorial [topic\|off]` or `--tutorial` (`guide/skills.md`) |
| Optional periodic or on-demand session summary & visual dashboard | `/journal [now\|on\|off\|15m\|model <p/m>\|html]` or `bloodtype journal` (`guide/settings.md`) |
| Pure orchestrator delegating to persistent worker sessions | `/agent coordinator` or `--agent coordinator` (`guide/subagents.md`) |
| A custom agent with its own system prompt and toolset | `save_capability(kind: "agent")` or `agents/<name>.md` (`replace_system_prompt: true`, `tools:`), then hot-load with `/agent <name>` (`guide/skills.md`) |
| Inspect, tail, or stop background shell tasks | `/shells` (`guide/tools.md`) |
| Drive a headless browser against a page or dev server | the built-in `browser` skill (`agent-browser`) |
| A tool or data source BloodType does not have | an MCP server (`guide/mcp.md`) |
| Instructions for a kind of task, loaded when relevant | a skill (`guide/skills.md`) |
| A command to run before or after tools, or when the agent stops | a hook (`guide/hooks.md`) |
| Work on a schedule, or when another app calls in | `bloodtype cron` or `bloodtype trigger` (`guide/schedule.md`) |
| A token or password kept for use by commands | the vault (`guide/secrets.md`) |
| Changed behavior that none of these can express | an extension: `bloodtype extension new NAME`, then `bloodtype extension check NAME` (`guide/extensions.md`) |

Write global things under `~/.bloodtype/agent/` and project-only things under `<project>/.pi/`. After creating one, run it once to prove it works, then tell the user to `/reload`.

## Review how agents have been doing

The user can type `/dream` to have an agent read a digest of recent sessions (`bloodtype dream`) and suggest better prompts, skills or scripts. Offer it when the user complains that BloodType is slow, costly or keeps repeating a mistake.

## Rules that always apply

- Never ask the user to paste a password, token or API key into the chat, and never write one into a file or command line. Read `guide/secrets.md`.
- Do not read or edit `auth.json`, `secrets.json`, or `~/.bloodtype/timp/wallet.key`.
- Do not widen permissions (`permissionMode`, `permissions.json`) unless the user asked for that.
- Say what you changed and where, so the user can undo it.

## When the current folder is the BloodType source repository

Read its `AGENTS.md` first. Build and test with `blood build --release` and `blood test`, change docs together with code, and never add simulated or mock modes: test with the real binary.
