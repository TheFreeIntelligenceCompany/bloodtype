<p align="center">
  <img src="docs/brand/hero-banner.svg" alt="BloodType — Standalone Coding-Agent Harness in Blood with Hardware-Verified Private Models" width="100%">
</p>

<p align="center">
  <a href="https://thefreeintelligencecompany.github.io/bloodtype/"><strong>Homepage</strong></a> ·
  <a href="https://thefreeintelligencecompany.github.io/bloodtype/docs.html">Docs</a> ·
  <a href="https://thefreeintelligencecompany.github.io/bloodtype/how-it-works.html">How It Works</a> ·
  <a href="https://thefreeintelligencecompany.github.io/bloodtype/tooling.html">Advanced Tooling</a> ·
  <a href="https://github.com/TheFreeIntelligenceCompany/bloodtype/releases">Releases</a>
</p>

---

## 60-Second Quick Start

### 1. Install (No Building Required)

**Homebrew (macOS Apple Silicon — easiest upgrades):**

```sh
brew install TheFreeIntelligenceCompany/tap/bloodtype
```

**One-line installer (checksum-verified, installs to `~/.local/bin/bloodtype`):**

```sh
curl -fsSL https://raw.githubusercontent.com/TheFreeIntelligenceCompany/bloodtype/main/install.sh | sh
```

**Upgrade anytime:**
- With Homebrew: `brew update && brew upgrade bloodtype`
- With the install script: re-run the same `curl … | sh` command above.

<details>
<summary>Build from source (Blood 0.0.24)</summary>

```sh
git clone https://github.com/TheFreeIntelligenceCompany/bloodtype.git
cd bloodtype
blood pkg fetch
blood build --release
cp ./bloodtype ~/.local/bin/bloodtype
bloodtype --version
```

</details>

### 2. Set Up Private Models Inside BloodType (Zero Env Vars)

```sh
bloodtype
```

On first launch, choose **BloodType Private Models (TIMP)**—or type **`/private-setup`** anytime inside BloodType:

1. **Installs the local hardware verifier** (`timp` + NVIDIA `nvattest`) in the background.
2. **Shows your Base wallet address + QR code** (`Tab` copies) and polls every 5 seconds until USDC + ETH arrive.
3. **Activates `BloodType/Jaython/Qwen4-35B-A3B-FP8-Uncensored`** automatically as your default model.

<p align="center">
  <img src="docs/screenshots/private-setup.svg" alt="Live tmux screenshot of /private-setup inside BloodType showing Base funding address and live USDC/ETH balance polling" width="100%">
</p>

### 3. Ask & Verify

Every private answer displays elapsed time, throughput, exact **USDC cost**, job ID, and channel ID right below the reply:

<p align="center">
  <img src="docs/screenshots/session.svg" alt="Live tmux screenshot of BloodType answering a confidential prompt on Base mainnet with inline USDC cost, job ID, and channel ID" width="100%">
</p>

Type **`/proof`** to inspect the verified Intel TDX DCAP quote, pinned TLS SPKI, active Base channel, and enclave-signed receipt:

<p align="center">
  <img src="docs/screenshots/proof.svg" alt="Live tmux screenshot of /proof inside BloodType showing verified_dcap_v4 attestation, pinned MRTD/RTMR3/TLS SPKI, active Base channel, and signed receipt" width="100%">
</p>

### Prefer the Command Line?

```sh
bloodtype timp setup                                  # install verifier, show QR, wait for funds
bloodtype --provider bloodtype -p "Explain TDX."      # one-shot confidential prompt
bloodtype timp proof                                  # inspect latest verified receipt
bloodtype timp status                                 # check Base ETH/USDC balances
bloodtype timp withdraw 0xYourAddress                 # reclaim expired channels & withdraw USDC
```

### Or Use Your Own Provider API Key

```sh
export OPENROUTER_API_KEY="your-key"
bloodtype
```

Run `/provider` or `/login` inside BloodType to connect Anthropic, OpenAI, Google, OpenRouter, Ollama, vLLM, or any OpenAI/Anthropic-compatible endpoint.

---

## How Confidential Inference Works

<p align="center">
  <img src="docs/brand/architecture.svg" alt="BloodType Confidential Inference Architecture: BloodType CLI/TUI to Local Verifying Proxy to Attested H200 Enclave and Base Mainnet DeliveryChannel" width="100%">
</p>

When you use BloodType Private Models (`--provider bloodtype` or `/model` -> **BloodType**), BloodType starts and stops a local verifying TIMP proxy automatically:

1. **Hardware Attestation (Intel TDX + NVIDIA CC):** Before any prompt leaves your machine, the local proxy verifies the remote GPU enclave's Intel TDX v4 DCAP quote against Intel PCS, checks pinned `MRTD`/`RTMR0-3` measurements against BloodType's bundled Base mainnet policy, and locally appraises raw NVIDIA H200 CC evidence via `nvattest`.
2. **End-to-End TLS Pinning:** The proxy pins the enclave's ephemeral TLS SPKI public key (L4 TLS passthrough). Cloud gateways and host operators cannot decrypt your prompts or completions.
3. **Per-Answer USDC Micropayments on Base (`8453`):** Usage is settled via off-chain EIP-712 vouchers over Base mainnet's `DeliveryChannel` contract (`0xb93dd3c9570d60fa8cf316b9cdf8a73430aba7d2`) with enclave-signed delivery receipts.
4. **Honest Trust Boundary:** Confidential hardware removes trust in the host/cloud operator, not in Intel/NVIDIA silicon or measured open-source enclave code. Timing, token counts, ciphertext sizes, and on-chain channel funding remain outside TEE guarantees.

For full architecture diagrams, contract addresses, and security details, see **[How It Works](https://thefreeintelligencecompany.github.io/bloodtype/how-it-works.html)**.

### Wallet & Spending Commands

| Command | What It Does |
|---|---|
| `/private-setup` | Guided in-app setup (verifier install, Base QR, live balance polling, auto-activate) |
| `/proof` | Hardware attestation verdict (`verified_dcap_v4`), pinned MRTD/RTMR3/TLS SPKI, active channel, latest receipt |
| `/timp status` | Network, contract, wallet address, live Base ETH/USDC balances, verifier & proxy health |
| `/timp add` | Show Base funding address and QR code |
| `/timp limit 5` | Set deposit & daily spending limit in USD (restarts proxy automatically on next request) |
| `/timp reclaim` | Reclaim expired payment channels back to your wallet |
| `/timp withdraw <0xDest>` | Preview or confirm (`--confirm`) withdrawing free USDC (ETH stays for gas; active deposits unlock after ~2h) |

---

## Advanced Tooling

BloodType is a full coding-agent platform built for speed, automation, and concurrency:

- **Five execution modes + servers:** Fullscreen & regular TUI, single-shot `-p` print mode, `--mode json` event stream, `--mode rpc` bidirectional JSONL server, **`bloodtype acp`** (Agent Client Protocol for Zed/JetBrains/Neovim), and **`bloodtype mcp serve`** (inbound stdio MCP server).
- **Built-in coding tools + MCP + Code Mode:** `read`, `write`, `edit` (jsdiff-aligned), `bash`/`powershell`, `grep`/`find`/`ls`, stdio & Streamable HTTP MCP with OAuth + `tool_search`, and sandboxed QuickJS WASM **Code Mode** (`/codemode`).
- **Subagents, peer bus & workflows:** Parallel subagent groups, same-folder peer session messaging (`/peers`), savable multi-agent workflows (`/workflow`), verified completion loops (`/goal`), and interval/cron scheduling (`/loop`, `bloodtype cron`, `bloodtype trigger`).
- **3-layer permissions & System-1 classifiers:** `/permissions` (`unrestricted`, `ask`, `auto`, `read-only`) combining deterministic rules (`permissions.json`), hard safety floors, and fail-closed System-1 auto-approval, plus `classify` / `bloodtype classify`.
- **Tree-structured JSONL sessions & `/undo`:** Persistent branching (`/fork`, `/clone`, `/tree`), idle compaction, HTML export, and workspace file checkpoints.
- **TypeScript extensions & Blood SDK:** Add custom tools, slash commands, and guards via `bloodtype extension new <name>` (Pi 1.0.0 API, Node.js 24+), or embed BloodType in-process with `bloodtype.sdk.AgentBuilder`, `bloodtype.sdk.AgentSession`, and `bloodtype.sdk.CustomTool`.
- **Terminal media preview:** Inspect images, video frames, audio waveforms, and 3D OBJ/STL models directly in your terminal (`bloodtype preview` / `/preview`).

Read the full **[Advanced Tooling Guide](https://thefreeintelligencecompany.github.io/bloodtype/tooling.html)** for examples, RPC schemas, and configuration details.

---

## Performance

Release builds of the same version in Blood and in Rust, alternating runs on an Apple M4 Max (medians):

| Workload | Runs | Blood | Rust |
|---|---:|---:|---:|
| `--version` | 40 | **2.86 ms** | 5.21 ms |
| `--help` | 40 | **2.92 ms** | 5.09 ms |
| `--describe` | 40 | **3.13 ms** | 5.35 ms |
| `--list-models` (no accounts set up) | 40 | **3.24 ms** | 5.55 ms |
| Export a 12 MB session to HTML | 20 | **64.7 ms** | 94.2 ms |
| Open a 12 MB session | 20 | **261 ms** | 266 ms |
| Binary size | | **31 MB** | 42 MB |

---

## Attribution & License

- **BloodType** is © 2026 `dennisonbertram`, licensed under the [MIT License](LICENSE).
- Ported to Blood from [typo](https://github.com/TheFreeIntelligenceCompany/typo), originally built on **Pi 1.0.0** (`@earendil-works/pi-coding-agent`, `@earendil-works/pi-ai`, `@earendil-works/pi-tui`, MIT License) by Mario Zechner and the Pi contributors.
- Edit diff alignment adapts `jsdiff` 8.0.4 (BSD 3-Clause). HTML export bundles Marked and Highlight.js under `assets/export/vendor/`.
