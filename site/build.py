#!/usr/bin/env python3
"""Builds the BloodType documentation site into site/dist/ (zero external dependencies)."""
import pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent
DIST = ROOT / "dist"

STYLE_CSS = """\
:root {
  --bg: #090909;
  --surface: #111114;
  --surface-2: #17171c;
  --border: #26262e;
  --text: #f3f1ed;
  --muted: #a1a1aa;
  --accent: #e53945;
  --accent-soft: rgba(229, 57, 69, 0.14);
  --ok: #34d399;
  --warn: #fbbf24;
  --mono: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
  --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font: 16px/1.65 var(--sans);
  -webkit-font-smoothing: antialiased;
}
a { color: #ff6b75; text-decoration: none; }
a:hover { text-decoration: underline; }
code {
  font-family: var(--mono);
  font-size: 0.88em;
  background: var(--surface-2);
  border: 1px solid var(--border);
  padding: 0.12em 0.38em;
  border-radius: 5px;
}
pre {
  position: relative;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1rem 1.15rem;
  overflow-x: auto;
  font: 13.5px/1.55 var(--mono);
  margin: 1rem 0 1.4rem;
}
pre code {
  background: none;
  border: none;
  padding: 0;
  font-size: inherit;
}
.copy-btn {
  position: absolute;
  top: 0.6rem;
  right: 0.6rem;
  background: var(--surface-2);
  color: var(--muted);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 0.25rem 0.55rem;
  font: 12px var(--sans);
  cursor: pointer;
}
.copy-btn:hover { color: var(--text); border-color: var(--accent); }
.topbar {
  position: sticky;
  top: 0;
  z-index: 20;
  background: rgba(9, 9, 9, 0.92);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--border);
}
.topbar-inner {
  max-width: 1120px;
  margin: 0 auto;
  padding: 0.85rem 1.25rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  flex-wrap: wrap;
}
.brand {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  font-weight: 700;
  font-size: 1.05rem;
  color: var(--text);
  letter-spacing: -0.01em;
}
.brand-mark {
  display: inline-block;
  padding: 0.18rem 0.5rem;
  border-radius: 6px;
  background: var(--accent-soft);
  border: 1px solid var(--accent);
  color: #ff6b75;
  font: 700 0.78rem/1 var(--mono);
}
.nav {
  display: flex;
  gap: 1.15rem;
  flex-wrap: wrap;
  font-size: 0.93rem;
}
.nav a { color: var(--muted); }
.nav a.active, .nav a:hover { color: var(--text); text-decoration: none; }
.nav a.active { border-bottom: 2px solid var(--accent); padding-bottom: 0.2rem; }
.shell {
  max-width: 1120px;
  margin: 0 auto;
  padding: 2rem 1.25rem 4rem;
  display: grid;
  grid-template-columns: 220px minmax(0, 1fr);
  gap: 2.5rem;
}
.sidebar {
  position: sticky;
  top: 4.5rem;
  align-self: start;
  font-size: 0.9rem;
}
.sidebar h4 {
  margin: 1.25rem 0 0.45rem;
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--muted);
}
.sidebar h4:first-child { margin-top: 0; }
.sidebar ul { list-style: none; padding: 0; margin: 0; }
.sidebar li { margin: 0.28rem 0; }
.sidebar a { color: var(--muted); }
.sidebar a:hover, .sidebar a.active { color: var(--text); text-decoration: none; }
.content { min-width: 0; }
h1 {
  font-size: 2.2rem;
  line-height: 1.18;
  letter-spacing: -0.025em;
  margin: 0 0 0.75rem;
}
h2 {
  font-size: 1.45rem;
  margin: 2.2rem 0 0.7rem;
  padding-top: 0.5rem;
  border-top: 1px solid var(--border);
  letter-spacing: -0.015em;
}
h3 { font-size: 1.08rem; margin: 1.4rem 0 0.45rem; }
.lede { font-size: 1.12rem; color: var(--muted); margin: 0 0 1.4rem; max-width: 66ch; }
.pill-row { display: flex; gap: 0.6rem; flex-wrap: wrap; margin: 0 0 1.6rem; }
.pill {
  display: inline-block;
  padding: 0.42rem 0.85rem;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 600;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
}
.pill.primary {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
}
.star-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.28rem 0.7rem;
  border-radius: 7px;
  font-size: 0.85rem;
  font-weight: 600;
  background: var(--surface-2);
  border: 1px solid var(--border);
  color: var(--text) !important;
}
.star-btn:hover { border-color: var(--accent); text-decoration: none; }
.star-icon { color: #fbbf24; }
.pill:hover { text-decoration: none; opacity: 0.92; }
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
  gap: 1rem;
  margin: 1.25rem 0 1.6rem;
}
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1.05rem 1.15rem;
}
.card h3 { margin: 0 0 0.35rem; font-size: 1rem; }
.card p { margin: 0; color: var(--muted); font-size: 0.92rem; }
.callout {
  background: var(--surface);
  border: 1px solid var(--border);
  border-left: 3px solid var(--accent);
  border-radius: 8px;
  padding: 0.95rem 1.1rem;
  margin: 1.2rem 0;
  font-size: 0.95rem;
}
.callout.ok { border-left-color: var(--ok); }
.callout.warn { border-left-color: var(--warn); }
table {
  width: 100%;
  border-collapse: collapse;
  margin: 1rem 0 1.5rem;
  font-size: 0.92rem;
}
th, td {
  text-align: left;
  padding: 0.62rem 0.75rem;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
}
th { color: var(--muted); font-weight: 600; font-size: 0.82rem; text-transform: uppercase; letter-spacing: 0.04em; }
.diagram {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1.25rem;
  overflow-x: auto;
  margin: 1.2rem 0 1.5rem;
}
.shot {
  width: 100%;
  height: auto;
  display: block;
  border-radius: 10px;
  border: 1px solid var(--border);
  margin: 1rem 0 1.4rem;
}
.footer {
  max-width: 1120px;
  margin: 0 auto;
  padding: 1.5rem 1.25rem 3rem;
  border-top: 1px solid var(--border);
  color: var(--muted);
  font-size: 0.86rem;
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.75rem;
}
@media (max-width: 820px) {
  .shell { grid-template-columns: 1fr; gap: 1.25rem; }
  .sidebar { position: static; border-bottom: 1px solid var(--border); padding-bottom: 1rem; }
}
"""

COPY_JS = """\
document.addEventListener('DOMContentLoaded', () => {
  for (const pre of document.querySelectorAll('pre')) {
    const btn = document.createElement('button');
    btn.className = 'copy-btn';
    btn.type = 'button';
    btn.textContent = 'Copy';
    btn.addEventListener('click', async () => {
      const code = pre.querySelector('code')?.innerText || pre.innerText;
      try {
        await navigator.clipboard.writeText(code.trim());
        btn.textContent = 'Copied';
        setTimeout(() => { btn.textContent = 'Copy'; }, 1400);
      } catch {}
    });
    pre.appendChild(btn);
  }
});
"""

NAV = [
    ("index.html", "Quick Start"),
    ("how-it-works.html", "How It Works"),
    ("wallet.html", "Wallet & Proof"),
    ("tooling.html", "Advanced Tooling"),
]

def render_page(filename: str, title: str, sidebar_links: list[tuple[str, str]], body_html: str) -> str:
    active = ' class="active"'
    nav_html = "\n".join(
        f'<a href="{href}"{active if href == filename else ""}>{label}</a>'
        for href, label in NAV
    )
    side_pages = "\n".join(
        f'<li><a href="{href}"{active if href == filename else ""}>{label}</a></li>'
        for href, label in NAV
    )
    side_toc = "\n".join(f'<li><a href="#{anchor}">{label}</a></li>' for anchor, label in sidebar_links)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark">
  <title>{title} · BloodType Docs</title>
  <link rel="stylesheet" href="style.css">
  <script src="copy.js" defer></script>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="index.html"><span class="brand-mark">TYPE</span><span>BloodType</span></a>
      <nav class="nav" aria-label="Primary">
        {nav_html}
        <a href="https://github.com/TheFreeIntelligenceCompany/bloodtype/releases">Releases</a>
        <a class="star-btn" href="https://github.com/TheFreeIntelligenceCompany/bloodtype"><span class="star-icon">★</span> Star this repo</a>
      </nav>
    </div>
  </header>
  <div class="shell">
    <aside class="sidebar">
      <h4>Documentation</h4>
      <ul>{side_pages}</ul>
      <h4>On This Page</h4>
      <ul>{side_toc}</ul>
    </aside>
    <main class="content">
      {body_html}
    </main>
  </div>
  <footer class="footer">
    <span>BloodType v0.1.55 · Written in Blood · MIT License</span>
    <span><a href="https://github.com/TheFreeIntelligenceCompany/bloodtype">TheFreeIntelligenceCompany/bloodtype</a></span>
  </footer>
</body>
</html>
"""

INDEX_BODY = """\
<h1>BloodType</h1>
<p class="lede">A fast, standalone coding-agent harness written in Blood with built-in <strong>hardware-verified private models</strong> (Intel TDX + NVIDIA H200 Confidential Computing on Base mainnet) and zero ad-supported providers.</p>
<div class="pill-row">
  <a class="pill primary" href="#quick-start">60-Second Quick Start</a>
  <a class="pill" href="how-it-works.html">How the System Works</a>
  <a class="pill" href="tooling.html">Advanced Tooling</a>
  <a class="pill" href="https://github.com/TheFreeIntelligenceCompany/bloodtype">★ Star this repo</a>
</div>

<div class="grid">
  <div class="card">
    <h3>3 ms Native Binary</h3>
    <p>Compiled to native machine code in Blood. ~31 MB on disk, ~4.7 MiB idle memory, instant startup for ephemeral agents.</p>
  </div>
  <div class="card">
    <h3>Private by Default</h3>
    <p>Built-in Base mainnet TIMP defaults. Run <code>/private-setup</code> inside BloodType—zero environment variables needed.</p>
  </div>
  <div class="card">
    <h3>Receipt on Every Reply</h3>
    <p>See exact USDC cost, job ID, and channel ID under every answer, plus full TDX/SPKI attestation via <code>/proof</code>.</p>
  </div>
  <div class="card">
    <h3>Full Agent Platform</h3>
    <p>TUI, <code>-p</code> print, JSON, RPC, ACP, MCP server, subagents, peer bus, Code Mode, permissions, and TypeScript extensions.</p>
  </div>
</div>

<h2 id="quick-start">60-Second Quick Start</h2>
<h3>1. Install (No Building Required)</h3>
<p><strong>Homebrew (macOS Apple Silicon — easiest upgrades):</strong></p>
<pre><code>brew install TheFreeIntelligenceCompany/tap/bloodtype</code></pre>
<p><strong>One-line installer (SHA-256 verified, installs to <code>~/.local/bin/bloodtype</code>):</strong></p>
<pre><code>curl -fsSL https://raw.githubusercontent.com/TheFreeIntelligenceCompany/bloodtype/main/install.sh | sh</code></pre>
<div class="callout ok">
  <strong>Easy upgrades:</strong> Run <code>brew update &amp;&amp; brew upgrade bloodtype</code> (Homebrew) or re-run the same <code>curl … | sh</code> command anytime to upgrade cleanly to the latest release.
</div>
<p>Or build from source with <a href="https://blood-lang.org/">Blood 0.0.24</a>:</p>
<pre><code>git clone https://github.com/TheFreeIntelligenceCompany/bloodtype.git
cd bloodtype
blood pkg fetch
blood build --release
cp ./bloodtype ~/.local/bin/bloodtype</code></pre>

<h3 id="in-app">2. Set Up Private Models Inside BloodType</h3>
<p>Launch BloodType with no flags and no environment variables:</p>
<pre><code>bloodtype</code></pre>
<p>Pick <strong>BloodType Private Models (TIMP)</strong> on first launch—or run <code>/private-setup</code> anytime inside the TUI:</p>
<img class="shot" src="screenshots/private-setup.svg" alt="Live tmux screenshot of /private-setup inside BloodType showing Base wallet address and live USDC/ETH polling">
<p>Press <code>Tab</code> to copy your Base address, send $1–$5 of Base USDC + ~$0.05 of Base ETH for gas, and BloodType automatically detects the funds, saves <code>BloodType/Jaython/Qwen4-35B-A3B-FP8-Uncensored</code> as your default, and activates it.</p>

<h3 id="verify">3. Ask &amp; Inspect Every Receipt</h3>
<p>Every confidential answer shows timing, throughput, exact USDC cost, job ID, and channel ID:</p>
<img class="shot" src="screenshots/session.svg" alt="Live tmux screenshot of BloodType answering a confidential prompt on Base mainnet with inline USDC cost, job ID, and channel ID">
<p>Type <code>/proof</code> to verify the Intel TDX v4 DCAP quote, pinned TLS SPKI, active Base channel, and enclave-signed receipt:</p>
<img class="shot" src="screenshots/proof.svg" alt="Live tmux screenshot of /proof inside BloodType showing verified_dcap_v4 attestation, pinned MRTD/RTMR3/TLS SPKI, active Base channel, and signed receipt">

<h2 id="cli">Command-Line Quick Start</h2>
<pre><code>bloodtype timp setup                                  # install verifier, show QR, wait for funds
bloodtype --provider bloodtype -p "Explain TDX."      # one-shot confidential prompt
bloodtype timp proof                                  # inspect latest verified receipt
bloodtype timp status                                 # check Base ETH/USDC balances
bloodtype timp withdraw 0xYourAddress                 # reclaim expired channels &amp; withdraw USDC</code></pre>

<h2 id="byok">Using Your Own Provider API Key</h2>
<p>BloodType also connects directly to Anthropic, OpenAI, Google, OpenRouter, Ollama, vLLM, and any OpenAI/Anthropic-compatible server:</p>
<pre><code>export OPENROUTER_API_KEY="your-key"
bloodtype</code></pre>
<p>Use <code>/provider</code> or <code>/login</code> inside BloodType to add keys, custom endpoints, or multiple keys per provider.</p>
"""

HOW_IT_WORKS_BODY = """\
<h1>How the Confidential System Works</h1>
<p class="lede">BloodType combines a local verifying proxy, hardware-attested Intel TDX + NVIDIA H200 Confidential Computing enclaves, and Base mainnet USDC micropayment channels so you can buy private AI inference without trusting the cloud operator.</p>

<h2 id="architecture">End-to-End Request Architecture</h2>
<div class="diagram">
<svg viewBox="0 0 880 210" width="100%" role="img" aria-label="Architecture diagram: BloodType to Local Verifying Proxy to Attested H200 Enclave and Base Mainnet DeliveryChannel">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#e53945"/>
    </marker>
  </defs>
  <rect x="12" y="34" width="175" height="92" rx="10" fill="#17171c" stroke="#26262e"/>
  <text x="99" y="64" text-anchor="middle" fill="#f3f1ed" font-size="14" font-weight="700" font-family="sans-serif">BloodType CLI / TUI</text>
  <text x="99" y="86" text-anchor="middle" fill="#a1a1aa" font-size="11.5" font-family="monospace">Idempotency-Key</text>
  <text x="99" y="106" text-anchor="middle" fill="#a1a1aa" font-size="11.5" font-family="monospace">/private-setup · /proof</text>

  <line x1="187" y1="80" x2="238" y2="80" stroke="#e53945" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="242" y="20" width="215" height="120" rx="10" fill="#17171c" stroke="#e53945"/>
  <text x="349" y="48" text-anchor="middle" fill="#f3f1ed" font-size="14" font-weight="700" font-family="sans-serif">Local Verifying Proxy</text>
  <text x="349" y="70" text-anchor="middle" fill="#a1a1aa" font-size="11.5" font-family="monospace">127.0.0.1:&lt;ephemeral&gt;/v1</text>
  <text x="349" y="90" text-anchor="middle" fill="#34d399" font-size="11" font-family="sans-serif">✓ Intel TDX DCAP + MRTD/RTMR3</text>
  <text x="349" y="108" text-anchor="middle" fill="#34d399" font-size="11" font-family="sans-serif">✓ Local nvattest H200 CC check</text>
  <text x="349" y="126" text-anchor="middle" fill="#34d399" font-size="11" font-family="sans-serif">✓ TLS SPKI Pin + EIP-712 Voucher</text>

  <line x1="457" y1="62" x2="528" y2="62" stroke="#e53945" stroke-width="2" marker-end="url(#arrow)"/>
  <text x="492" y="52" text-anchor="middle" fill="#a1a1aa" font-size="10.5" font-family="sans-serif">L4 TLS</text>

  <rect x="532" y="16" width="334" height="92" rx="10" fill="#17171c" stroke="#26262e"/>
  <text x="699" y="44" text-anchor="middle" fill="#f3f1ed" font-size="14" font-weight="700" font-family="sans-serif">Confidential H200 GPU Enclave (TDX CVM)</text>
  <text x="699" y="66" text-anchor="middle" fill="#a1a1aa" font-size="11.5" font-family="sans-serif">Terminates TLS inside enclave · Verified model manifest</text>
  <text x="699" y="88" text-anchor="middle" fill="#a1a1aa" font-size="11.5" font-family="monospace">Returns streamed tokens + SignedExecutionStatement</text>

  <line x1="349" y1="140" x2="349" y2="168" stroke="#e53945" stroke-width="2" marker-end="url(#arrow)"/>
  <rect x="200" y="170" width="460" height="32" rx="8" fill="#111114" stroke="#26262e"/>
  <text x="430" y="190" text-anchor="middle" fill="#f3f1ed" font-size="12" font-family="monospace">Base Mainnet (8453) · ProviderMarket · DeliveryChannel · SoftwareBlocklist</text>
</svg>
</div>

<h2 id="lifecycle">Step-by-Step Request Lifecycle</h2>
<ol>
  <li><strong>Proxy auto-start &amp; isolation:</strong> BloodType starts <code>timp up</code> on <code>127.0.0.1:0</code> with a fresh 256-bit bearer token stored in a <code>0600</code> file (never on the command line). Multiple BloodType processes sharing the same wallet and settings safely share one proxy; a watcher stops it when the last BloodType exits.</li>
  <li><strong>Market discovery &amp; policy enforcement:</strong> The proxy queries Base mainnet's <code>ProviderMarket</code> and filters candidates against BloodType's bundled policy (<code>market-policy-8453.json</code>) and the on-chain <code>SoftwareBlocklist</code>.</li>
  <li><strong>Hardware &amp; TLS verification:</strong> Before sending any user prompt, the proxy fetches the enclave's attestation bundle, verifies the Intel TDX v4 DCAP quote against Intel PCS, checks pinned <code>MRTD</code>/<code>RTMR0–3</code> measurements, appraises raw NVIDIA H200 CC evidence locally with <code>nvattest</code>, and pins the enclave's ephemeral TLS SPKI public key.</li>
  <li><strong>Idempotent micropayments:</strong> BloodType attaches a deterministic <code>Idempotency-Key</code> (<code>bloodtype-…</code>) per logical request. The proxy opens/reuses a Base USDC <code>DeliveryChannel</code> and signs an off-chain EIP-712 voucher at normal HTTP speed. Retries of a broken stream reuse the same key so you never pay twice.</li>
  <li><strong>Verified receipt &amp; inline stats:</strong> The enclave streams the answer and signs a delivery receipt with the exact micro-USDC charge, <code>job_id</code>, and <code>channel_id</code>. BloodType shows those inline under every reply and exposes full proof details via <code>/proof</code>.</li>
</ol>

<h2 id="contracts">Built-In Base Mainnet Contracts (v0.1.55)</h2>
<table>
  <thead><tr><th>Component</th><th>Value</th></tr></thead>
  <tbody>
    <tr><td>Network</td><td>Base Mainnet (<code>chain_id: 8453</code>)</td></tr>
    <tr><td>Default RPC</td><td><code>https://base-rpc.publicnode.com</code></td></tr>
    <tr><td>USDC Token</td><td><code>0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913</code></td></tr>
    <tr><td>ProviderMarket</td><td><code>0x15753349264a3b813348ce38493f13859ab264f4</code></td></tr>
    <tr><td>DeliveryChannel</td><td><code>0xb93dd3c9570d60fa8cf316b9cdf8a73430aba7d2</code></td></tr>
    <tr><td>SoftwareBlocklist</td><td><code>0xa564b3c4ececb4b6500c1560e088c60509b750ad</code></td></tr>
    <tr><td>Approved Model</td><td><code>Jaython/Qwen4-35B-A3B-FP8-Uncensored</code></td></tr>
  </tbody>
</table>
<img class="shot" src="screenshots/proof.svg" alt="Live tmux screenshot of /proof inside BloodType showing verified_dcap_v4 attestation and signed receipt">

<h2 id="trust">Honest Trust Boundary</h2>
<div class="callout warn">
  <strong>What TEEs remove vs. what remains:</strong> Confidential hardware removes trust in the cloud/host infrastructure operator—they cannot read your plaintext prompts or completions in RAM or over the L4 TLS passthrough connection. It does <em>not</em> remove trust in Intel/NVIDIA silicon, Intel PCS / NVIDIA RIM roots of trust, or the measured open-source enclave software. Metadata—request timing, token counts, ciphertext sizes, and on-chain channel funding amounts—remains outside TEE guarantees.
</div>
"""

WALLET_BODY = """\
<h1>Wallet, Proof &amp; Spending Controls</h1>
<p class="lede">Your Base wallet lives exclusively on your machine at <code>~/.bloodtype/timp/wallet.key</code> (mode <code>0600</code>). BloodType protects it from tool reads and never passes it on a command line.</p>

<h2 id="setup">Guided Setup Inside BloodType</h2>
<p>Run <code>/private-setup</code> inside BloodType (or choose <strong>BloodType Private Models</strong> on first launch):</p>
<ul>
  <li><strong>Step 1 of 2 (Verifier):</strong> Installs <code>timp</code> and <code>nvattest</code> in the background with a live spinner. Automatically skipped if already installed.</li>
  <li><strong>Step 2 of 2 (Funding):</strong> Migrates an existing <code>~/.typo/timp/wallet.key</code> if present (never overwrites), or creates a new <code>0600</code> wallet. Displays your Base address, QR code, and polls Base RPC every 5 seconds until both USDC and ETH arrive. Press <code>Tab</code> to copy the address or <code>Esc</code> to pause and resume later.</li>
</ul>
<img class="shot" src="screenshots/private-setup.svg" alt="Live tmux screenshot of /private-setup inside BloodType">

<h2 id="commands">Wallet &amp; Proof Commands</h2>
<table>
  <thead><tr><th>In-App (TUI)</th><th>CLI Equivalent</th><th>Purpose</th></tr></thead>
  <tbody>
    <tr><td><code>/private-setup</code></td><td><code>bloodtype timp setup</code></td><td>Install verifier, show Base QR, wait for funds, activate private model</td></tr>
    <tr><td><code>/timp status</code></td><td><code>bloodtype timp status</code></td><td>Show network, contract, wallet address, ETH/USDC balances, verifier &amp; proxy health</td></tr>
    <tr><td><code>/proof</code></td><td><code>bloodtype timp proof</code></td><td>Show hardware verification verdict (<code>verified_dcap_v4</code> + <code>policy_current</code>), MRTD/RTMR3/SPKI, channel, latest receipt</td></tr>
    <tr><td><code>/timp add</code></td><td><code>bloodtype timp add</code></td><td>Show Base funding address and QR code without changing defaults</td></tr>
    <tr><td><code>/timp limit 5</code></td><td><code>bloodtype timp limit 5</code></td><td>Save deposit &amp; daily spending cap in USD (automatically restarts proxy on next request)</td></tr>
    <tr><td><code>/timp reclaim</code></td><td><code>bloodtype timp reclaim</code></td><td>Reclaim expired payment channels back to your wallet</td></tr>
    <tr><td><code>/timp withdraw 0x…</code></td><td><code>bloodtype timp withdraw 0x…</code></td><td>Preview or execute withdrawing free USDC (reclaims expired channels first)</td></tr>
  </tbody>
</table>
<img class="shot" src="screenshots/proof.svg" alt="Live tmux screenshot of /proof inside BloodType showing verified_dcap_v4 attestation and signed receipt">

<h2 id="withdraw">How Withdrawals &amp; Channel Locks Work</h2>
<div class="callout">
  <strong>Safety rules enforced on every withdrawal:</strong>
  <ul>
    <li>Verifies the RPC node's <code>eth_chainId</code> matches the displayed network before signing.</li>
    <li>Rejects invalid EIP-55 checksums, the zero address, and the USDC contract address <em>before</em> spending gas on reclaim.</li>
    <li>Acquires TIMP's wallet DB lock and uses the <code>pending</code> nonce so a withdrawal cannot collide with an active proxy deposit.</li>
    <li>Sends free <strong>USDC only</strong> (ETH remains in the wallet for gas). Active payment channels stay locked for ~2 hours until they expire and can be reclaimed.</li>
  </ul>
</div>

<h2 id="env">Optional Environment Overrides</h2>
<p>Base mainnet works out of the box with zero environment variables. Advanced users can override:</p>
<ul>
  <li><code>TIMP_RPC_URL</code> — custom Base (or Base Sepolia) JSON-RPC endpoint (redacted in all logs and errors)</li>
  <li><code>TIMP_EXPECTED_CHAIN_ID</code> — <code>8453</code> (Base, default) or <code>84532</code> (Base Sepolia)</li>
  <li><code>TIMP_CONTRACT_ADDRESS</code> / <code>TIMP_MARKET_ADDRESS</code> / <code>TIMP_MARKET_POLICY</code> — custom market or contract</li>
  <li><code>TIMP_BUDGET_USD</code> / <code>TIMP_DAILY_USD</code> — override saved spending limits</li>
  <li><code>TIMP_PROXY_URL</code> / <code>TIMP_API_KEY</code> — point BloodType at a proxy you manage yourself</li>
</ul>
"""

TOOLING_BODY = """\
<h1>Advanced Tooling &amp; Automation</h1>
<p class="lede">BloodType is engineered for both interactive terminal engineering and high-concurrency headless automation—driving subagents, MCP servers, ACP editors, and sandboxed Code Mode scripts from one 31 MB native binary.</p>

<h2 id="modes">Execution Modes &amp; Protocols</h2>
<table>
  <thead><tr><th>Mode / Command</th><th>Use Case</th></tr></thead>
  <tbody>
    <tr><td><code>bloodtype</code></td><td>Fullscreen themed TUI (<code>blood</code> default + <code>obsidian</code>, <code>ember</code>, <code>nord</code>, <code>paper</code>, <code>dark</code>, <code>light</code>, <code>system</code>)</td></tr>
    <tr><td><code>bloodtype -p "…"</code></td><td>Single-shot print mode for scripts and CI (exits 0 on success, 1 on error, 3 on spend limit)</td></tr>
    <tr><td><code>bloodtype --mode json</code></td><td>Structured JSONL event stream on stdout (<code>agent_start</code>, <code>message_update</code>, <code>tool_execution_*</code>, <code>agent_end</code>)</td></tr>
    <tr><td><code>bloodtype --mode rpc</code></td><td>Bidirectional JSONL server over stdin/stdout for embedding BloodType in orchestrators and sandboxes</td></tr>
    <tr><td><code>bloodtype acp</code></td><td>Inbound Agent Client Protocol (JSON-RPC 2.0) server for Zed, JetBrains, and Neovim</td></tr>
    <tr><td><code>bloodtype mcp serve</code></td><td>Inbound stdio MCP server exposing BloodType's coding tools (supports <code>--read-only</code>)</td></tr>
    <tr><td><code>bloodtype --describe</code></td><td>Prints a complete machine-readable JSON schema of all CLI flags, tools, and RPC commands</td></tr>
  </tbody>
</table>
<img class="shot" src="screenshots/proof.svg" alt="Live tmux screenshot of /proof inside BloodType showing verified_dcap_v4 attestation and signed receipt">

<h2 id="subagents">Subagents, Peer Bus &amp; Workflows</h2>
<ul>
  <li><strong>Parallel subagents:</strong> Pass <code>--subagents</code> (or use <code>/tasks</code>) to let BloodType spawn concurrent child agents with isolated or shared roles, live nested streaming, and clean cancellation.</li>
  <li><strong>Same-folder peer bus:</strong> Enable <code>--peer-bus</code> or <code>/peers on</code> so independent BloodType sessions in the same workspace discover and message each other directly.</li>
  <li><strong>Verified goal loops &amp; schedules:</strong> Use <code>/goal [--max N] &lt;objective&gt;</code> for autonomous verify-until-done loops, <code>/loop</code> for in-session cron prompts, and <code>bloodtype cron</code> / <code>bloodtype trigger</code> for headless scheduled or webhook-triggered runs.</li>
  <li><strong>Saved workflows:</strong> Build and replay multi-agent DAG workflows with <code>/workflow</code> and <code>bloodtype workflow</code>.</li>
</ul>

<h2 id="codemode">Code Mode, MCP &amp; Permissions</h2>
<ul>
  <li><strong>Sandboxed Code Mode (<code>/codemode</code>):</strong> Execute QuickJS WASM scripts that compose tool calls locally and save reusable scripts as new tools.</li>
  <li><strong>MCP client (<code>/mcp</code>):</strong> Connect stdio or Streamable HTTP MCP servers with OAuth login and dynamic <code>tool_search</code>.</li>
  <li><strong>3-layer permissions (<code>/permissions</code>):</strong> Choose <code>unrestricted</code>, <code>auto</code>, <code>ask</code>, or <code>read-only</code>. Combines deterministic rules in <code>permissions.json</code>, hard credential safety floors (protecting <code>~/.bloodtype/timp</code>, <code>~/.typo/timp</code>, and agent auth files), and fail-closed System-1 classifiers (<code>bloodtype classify</code>).</li>
</ul>

<h2 id="extensions">Extensions &amp; In-Process Blood SDK</h2>
<p>Write custom tools, slash commands, and tool-call guards in TypeScript (Pi 1.0.0 API, Node.js 24+):</p>
<pre><code>bloodtype extension new my-tool
bloodtype extension check my-tool</code></pre>
<p>Or embed BloodType directly inside another Blood program with zero subprocess overhead using <code>bloodtype.sdk.AgentBuilder</code>, <code>bloodtype.sdk.AgentSession</code>, and <code>bloodtype.sdk.CustomTool</code>.</p>

<h2 id="rpc">RPC Embedding Example</h2>
<pre><code># Start BloodType as a duplex JSONL RPC worker
bloodtype --mode rpc --no-session --provider bloodtype

# Send a prompt on stdin:
{"type":"prompt","message":"List the public functions in src/timp.blood","id":"req-1"}</code></pre>
"""

PAGES = [
    ("index.html", "Quick Start", [
        ("quick-start", "60-Second Quick Start"),
        ("in-app", "Inside BloodType"),
        ("verify", "Ask & Verify"),
        ("cli", "CLI Quick Start"),
        ("byok", "Own API Key"),
    ], INDEX_BODY),
    ("how-it-works.html", "How It Works", [
        ("architecture", "Architecture Diagram"),
        ("lifecycle", "Request Lifecycle"),
        ("contracts", "Base Mainnet Contracts"),
        ("trust", "Honest Trust Boundary"),
    ], HOW_IT_WORKS_BODY),
    ("wallet.html", "Wallet & Proof", [
        ("setup", "Guided Setup"),
        ("commands", "Wallet Commands"),
        ("withdraw", "Withdrawals & Locks"),
        ("env", "Optional Overrides"),
    ], WALLET_BODY),
    ("tooling.html", "Advanced Tooling", [
        ("modes", "Execution Modes"),
        ("subagents", "Subagents & Peer Bus"),
        ("codemode", "Code Mode & Permissions"),
        ("extensions", "Extensions & Blood SDK"),
        ("rpc", "RPC Example"),
    ], TOOLING_BODY),
]

def main() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True, exist_ok=True)
    (DIST / "style.css").write_text(STYLE_CSS, encoding="utf-8")
    (DIST / "copy.js").write_text(COPY_JS, encoding="utf-8")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    shots_src = ROOT.parent / "docs" / "screenshots"
    shots_dst = DIST / "screenshots"
    if shots_src.exists():
        shots_dst.mkdir(parents=True, exist_ok=True)
        for svg in sorted(shots_src.glob("*.svg")):
            shutil.copy2(svg, shots_dst / svg.name)
    for filename, title, toc, body in PAGES:
        (DIST / filename).write_text(render_page(filename, title, toc, body), encoding="utf-8")
    print(f"Built {len(PAGES)} pages into {DIST}")

if __name__ == "__main__":
    main()
