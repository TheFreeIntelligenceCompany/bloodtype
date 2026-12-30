#!/usr/bin/env python3
"""Builds the BloodType homepage and documentation site into site/dist/ (zero external dependencies)."""
import pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent
DIST = ROOT / "dist"
REPO_URL = "https://github.com/TheFreeIntelligenceCompany/bloodtype"

STYLE_CSS = """\
:root {
  --bg: #09090b;
  --surface: #111115;
  --surface-2: #18181f;
  --border: #272730;
  --border-hi: #3a3a48;
  --text: #f5f3ef;
  --muted: #a6a6b2;
  --accent: #e53945;
  --accent-hi: #ff5b67;
  --accent-soft: rgba(229, 57, 69, 0.14);
  --ok: #34d399;
  --warn: #fbbf24;
  --mono: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
  --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; overflow-x: clip; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font: 16px/1.65 var(--sans);
  -webkit-font-smoothing: antialiased;
  overflow-x: clip;
}
.skip-link {
  position: absolute;
  left: -9999px;
  top: 0;
  background: var(--accent);
  color: #fff;
  padding: 0.6rem 1rem;
  font-weight: 600;
  z-index: 100;
}
.skip-link:focus { left: 0.75rem; top: 0.75rem; border-radius: 6px; }
a { color: #ff7a84; text-decoration: none; }
a:hover { text-decoration: underline; }
a:focus-visible, button:focus-visible {
  outline: 2px solid var(--accent-hi);
  outline-offset: 2px;
}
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
  padding: 1rem 4.2rem 1rem 1.15rem;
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
  top: 0.65rem;
  right: 0.65rem;
  background: var(--surface-2);
  color: var(--text);
  border: 1px solid var(--border-hi);
  border-radius: 6px;
  padding: 0.28rem 0.6rem;
  font: 600 12px var(--sans);
  cursor: pointer;
}
.copy-btn:hover { border-color: var(--accent); }

/* Topbar */
.topbar {
  position: sticky;
  top: 0;
  z-index: 30;
  background: rgba(9, 9, 11, 0.9);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
}
.topbar-inner {
  max-width: 1140px;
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
  letter-spacing: -0.015em;
}
.brand:hover { text-decoration: none; }
.brand-mark {
  display: inline-block;
  padding: 0.2rem 0.52rem;
  border-radius: 6px;
  background: var(--accent-soft);
  border: 1px solid var(--accent);
  color: #ff7a84;
  font: 700 0.78rem/1 var(--mono);
  letter-spacing: 0.04em;
}
.nav {
  display: flex;
  align-items: center;
  gap: 1.15rem;
  flex-wrap: wrap;
  font-size: 0.93rem;
}
.nav a { color: var(--muted); }
.nav a.active, .nav a:hover { color: var(--text); text-decoration: none; }
.nav a.active { border-bottom: 2px solid var(--accent); padding-bottom: 0.18rem; }
.star-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  padding: 0.32rem 0.75rem;
  border-radius: 7px;
  font-size: 0.86rem;
  font-weight: 600;
  background: var(--surface-2);
  border: 1px solid var(--border-hi);
  color: var(--text) !important;
}
.star-btn:hover { border-color: var(--accent); text-decoration: none; }
.star-icon { color: #fbbf24; }

/* Buttons / Pills */
.pill-row { display: flex; gap: 0.7rem; flex-wrap: wrap; margin: 1.25rem 0 0; }
.pill {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.58rem 1.05rem;
  border-radius: 8px;
  font-size: 0.93rem;
  font-weight: 600;
  border: 1px solid var(--border-hi);
  background: var(--surface);
  color: var(--text);
}
.pill.primary {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
}
.pill:hover { text-decoration: none; border-color: var(--accent-hi); opacity: 0.95; }

/* Homepage Hero & Sections */
.hero-wrap {
  background:
    radial-gradient(60% 55% at 50% 0%, rgba(229, 57, 69, 0.16), transparent 72%),
    linear-gradient(180deg, rgba(255,255,255,0.015), transparent);
  border-bottom: 1px solid var(--border);
}
.container {
  max-width: 1140px;
  margin: 0 auto;
  padding: 0 1.25rem;
}
.hero {
  padding: 4.25rem 0 3.5rem;
  text-align: center;
}
.eyebrow {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 0.45rem;
  max-width: 100%;
  padding: 0.28rem 0.8rem;
  border-radius: 999px;
  background: var(--accent-soft);
  border: 1px solid rgba(229, 57, 69, 0.45);
  color: #ff949c;
  font: 600 0.8rem/1.3 var(--mono);
  margin-bottom: 1.25rem;
}
.eyebrow-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--ok);
  display: inline-block;
}
.hero h1 {
  font-size: clamp(2.35rem, 5.2vw, 3.85rem);
  line-height: 1.08;
  letter-spacing: -0.035em;
  margin: 0 auto 1rem;
  max-width: 18ch;
}
.hero h1 .accent { color: var(--accent-hi); }
.hero .lede {
  font-size: clamp(1.04rem, 1.8vw, 1.22rem);
  color: var(--muted);
  margin: 0 auto 1.85rem;
  max-width: 62ch;
}
.hero .pill-row { justify-content: center; margin-top: 1.4rem; }

/* Install switcher */
.install-box {
  width: 100%;
  max-width: 700px;
  margin: 0 auto;
  text-align: left;
  background: var(--surface);
  border: 1px solid var(--border-hi);
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 18px 50px rgba(0, 0, 0, 0.45);
}
.install-tabs {
  display: flex;
  gap: 0.25rem;
  padding: 0.5rem 0.6rem;
  background: var(--surface-2);
  border-bottom: 1px solid var(--border);
  flex-wrap: wrap;
}
.install-tabs button {
  background: transparent;
  color: var(--muted);
  border: 1px solid transparent;
  border-radius: 6px;
  padding: 0.35rem 0.72rem;
  font: 600 0.84rem var(--sans);
  cursor: pointer;
}
.install-tabs button[aria-selected="true"] {
  background: var(--surface);
  color: var(--text);
  border-color: var(--border-hi);
}
.install-panel pre {
  margin: 0;
  border: none;
  border-radius: 0;
  background: transparent;
  padding: 1rem 4.5rem 1rem 1.15rem;
}
.install-note {
  padding: 0.55rem 1.15rem 0.75rem;
  border-top: 1px solid var(--border);
  font-size: 0.84rem;
  color: var(--muted);
}

/* Terminal Showcase */
.showcase {
  margin-top: 2.6rem;
}
.shot {
  width: 100%;
  height: auto;
  display: block;
  border-radius: 12px;
  border: 1px solid var(--border-hi);
  margin: 1rem 0 1.4rem;
  box-shadow: 0 16px 44px rgba(0, 0, 0, 0.45);
}
.shot-caption {
  color: var(--muted);
  font-size: 0.9rem;
  text-align: center;
  margin: -0.6rem 0 0;
}

/* Home sections */
.section {
  padding: 4rem 0;
  border-bottom: 1px solid var(--border);
}
.section.alt { background: #0d0d11; }
.section-head {
  max-width: 68ch;
  margin-bottom: 2rem;
}
.section-kicker {
  font: 700 0.78rem/1 var(--mono);
  text-transform: uppercase;
  letter-spacing: 0.09em;
  color: var(--accent-hi);
  margin-bottom: 0.5rem;
}
.section h2 {
  font-size: clamp(1.6rem, 3vw, 2.2rem);
  line-height: 1.18;
  letter-spacing: -0.025em;
  margin: 0 0 0.65rem;
  border: none;
  padding: 0;
}
.section-head p { color: var(--muted); margin: 0; font-size: 1.03rem; }

/* Metrics strip */
.metrics {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 1rem;
  margin: 2.2rem 0 0;
}
.metric {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1.1rem 1.15rem;
  text-align: left;
}
.metric strong {
  display: block;
  font: 700 1.65rem/1.15 var(--mono);
  color: var(--text);
  margin-bottom: 0.25rem;
}
.metric span { font-size: 0.88rem; color: var(--muted); }

/* 3-Step How It Works */
.steps {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1.1rem;
  margin-bottom: 2rem;
}
.step {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1.25rem;
}
.step-num {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: var(--accent-soft);
  border: 1px solid rgba(229, 57, 69, 0.5);
  color: #ff8a93;
  font: 700 0.84rem var(--mono);
  margin-bottom: 0.7rem;
}
.step h3 { margin: 0 0 0.4rem; font-size: 1.05rem; }
.step p { margin: 0; color: var(--muted); font-size: 0.93rem; }

/* Two-up screenshot grid */
.two-col {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1.25rem;
  align-items: start;
}
.shot-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1.1rem;
}
.shot-card h3 { margin: 0 0 0.35rem; font-size: 1.02rem; }
.shot-card p { margin: 0 0 0.8rem; color: var(--muted); font-size: 0.9rem; }
.shot-card .shot { margin: 0; box-shadow: none; }

/* Benchmark bars */
.bench-list {
  display: grid;
  gap: 1rem;
  margin: 1.4rem 0 1rem;
}
.bench-row {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 0.95rem 1.15rem;
}
.bench-label {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  font-size: 0.92rem;
  margin-bottom: 0.55rem;
}
.bench-bars { display: grid; gap: 0.4rem; }
.bar-line {
  display: grid;
  grid-template-columns: 74px 1fr 74px;
  align-items: center;
  gap: 0.65rem;
  font: 12.5px var(--mono);
  color: var(--muted);
}
.bar-track {
  height: 10px;
  background: var(--surface-2);
  border-radius: 999px;
  overflow: hidden;
}
.bar-fill { height: 100%; border-radius: 999px; }
.bar-fill.blood { background: linear-gradient(90deg, var(--accent), var(--accent-hi)); }
.bar-fill.rust { background: #525262; }

/* Feature Grid */
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 1rem;
  margin: 1.25rem 0 1.6rem;
}
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1.15rem 1.25rem;
}
.card h3 { margin: 0 0 0.38rem; font-size: 1.03rem; }
.card p { margin: 0; color: var(--muted); font-size: 0.93rem; }

/* CTA band */
.cta-band {
  text-align: center;
  padding: 4rem 1.25rem;
  background: radial-gradient(55% 80% at 50% 100%, rgba(229, 57, 69, 0.14), transparent 72%);
}
.cta-band h2 { font-size: clamp(1.65rem, 3.2vw, 2.35rem); margin: 0 0 0.65rem; border: none; padding: 0; }
.cta-band p { color: var(--muted); margin: 0 auto 1.4rem; max-width: 56ch; }
.cta-band .pill-row { justify-content: center; }

/* Docs Shell */
.shell {
  max-width: 1140px;
  margin: 0 auto;
  padding: 2.2rem 1.25rem 4rem;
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
.sidebar li { margin: 0.3rem 0; }
.sidebar a { color: var(--muted); }
.sidebar a:hover, .sidebar a.active { color: var(--text); text-decoration: none; }
.content { min-width: 0; }
.content h1 {
  font-size: 2.15rem;
  line-height: 1.18;
  letter-spacing: -0.025em;
  margin: 0 0 0.75rem;
}
.content h2 {
  font-size: 1.42rem;
  margin: 2.2rem 0 0.7rem;
  padding-top: 0.65rem;
  border-top: 1px solid var(--border);
  letter-spacing: -0.015em;
}
.content h3 { font-size: 1.08rem; margin: 1.4rem 0 0.45rem; }
.content .lede { font-size: 1.1rem; color: var(--muted); margin: 0 0 1.4rem; max-width: 66ch; }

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
  border-radius: 12px;
  padding: 1.25rem;
  overflow-x: auto;
  margin: 1.2rem 0 1.5rem;
  max-width: 100%;
}
.diagram svg { max-width: 100%; height: auto; display: block; }
.footer {
  max-width: 1140px;
  margin: 0 auto;
  padding: 1.6rem 1.25rem 3rem;
  border-top: 1px solid var(--border);
  color: var(--muted);
  font-size: 0.86rem;
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 0.75rem;
}

@media (max-width: 900px) {
  .metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .steps { grid-template-columns: 1fr; }
  .two-col { grid-template-columns: 1fr; }
}
@media (max-width: 820px) {
  .shell { grid-template-columns: 1fr; gap: 1.25rem; }
  .sidebar { position: static; border-bottom: 1px solid var(--border); padding-bottom: 1rem; }
  .hero { padding: 3rem 0 2.5rem; }
}
@media (max-width: 520px) {
  .metrics { grid-template-columns: 1fr; }
  .bar-line { grid-template-columns: 58px 1fr 64px; }
}
"""

SITE_JS = """\
document.addEventListener('DOMContentLoaded', () => {
  for (const pre of document.querySelectorAll('pre')) {
    const btn = document.createElement('button');
    btn.className = 'copy-btn';
    btn.type = 'button';
    btn.textContent = 'Copy';
    btn.setAttribute('aria-label', 'Copy command to clipboard');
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

  for (const tablist of document.querySelectorAll('[role="tablist"]')) {
    const tabs = Array.from(tablist.querySelectorAll('[role="tab"]'));
    const activate = (tab) => {
      for (const t of tabs) {
        const selected = t === tab;
        t.setAttribute('aria-selected', selected ? 'true' : 'false');
        t.tabIndex = selected ? 0 : -1;
        const panelId = t.getAttribute('aria-controls');
        if (panelId) {
          const panel = document.getElementById(panelId);
          if (panel) panel.hidden = !selected;
        }
      }
    };
    for (const tab of tabs) {
      tab.addEventListener('click', () => activate(tab));
      tab.addEventListener('keydown', (e) => {
        const i = tabs.indexOf(tab);
        if (e.key === 'ArrowRight') {
          e.preventDefault();
          const next = tabs[(i + 1) % tabs.length];
          activate(next);
          next.focus();
        } else if (e.key === 'ArrowLeft') {
          e.preventDefault();
          const prev = tabs[(i - 1 + tabs.length) % tabs.length];
          activate(prev);
          prev.focus();
        }
      });
    }
  }
});
"""

TOP_NAV = [
    ("index.html", "Home"),
    ("docs.html", "Docs"),
    ("how-it-works.html", "How It Works"),
    ("wallet.html", "Wallet & Proof"),
    ("tooling.html", "Tooling"),
]

DOCS_NAV = [
    ("docs.html", "Quick Start"),
    ("how-it-works.html", "How It Works"),
    ("wallet.html", "Wallet & Proof"),
    ("tooling.html", "Advanced Tooling"),
]

ARCH_SVG = """\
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
"""


def render_header(active_file: str) -> str:
    active = ' class="active"'
    nav_html = "\n        ".join(
        f'<a href="{href}"{active if href == active_file else ""}>{label}</a>'
        for href, label in TOP_NAV
    )
    return f"""  <a class="skip-link" href="#main">Skip to content</a>
  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="index.html"><span class="brand-mark">TYPE</span><span>BloodType</span></a>
      <nav class="nav" aria-label="Primary">
        {nav_html}
        <a href="{REPO_URL}/releases">Releases</a>
        <a class="star-btn" href="{REPO_URL}"><span class="star-icon" aria-hidden="true">★</span> Star this repo</a>
      </nav>
    </div>
  </header>"""


def render_footer() -> str:
    return f"""  <footer class="footer">
    <span>BloodType v0.1.56 · Written in <a href="https://blood-lang.org/">Blood</a> · MIT License</span>
    <span><a href="{REPO_URL}">TheFreeIntelligenceCompany/bloodtype</a></span>
  </footer>"""


def render_home() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark">
  <title>BloodType — The Private Terminal Coding Agent, Written in Blood</title>
  <meta name="description" content="A fast, standalone coding-agent harness written in Blood with built-in hardware-verified confidential AI on Intel TDX + NVIDIA H200 GPUs.">
  <link rel="icon" href="icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="style.css">
  <script src="site.js" defer></script>
</head>
<body>
{render_header("index.html")}
  <main id="main">
    <div class="hero-wrap">
      <div class="container hero">
        <div class="eyebrow"><span class="eyebrow-dot" aria-hidden="true"></span> v0.1.56 · Native Blood Binary · Base Mainnet TEE</div>
        <h1>The <span class="accent">private</span> coding agent, written in Blood.</h1>
        <p class="lede">Hardware-verified confidential AI on Intel TDX + NVIDIA H200 GPUs. One 31 MB native binary that starts in 2.9 ms—with zero accounts, zero env vars, and a cryptographic receipt on every reply.</p>

        <div class="install-box">
          <div class="install-tabs" role="tablist" aria-label="Install method">
            <button role="tab" id="tab-brew" aria-selected="true" aria-controls="panel-brew" tabindex="0">Homebrew (macOS)</button>
            <button role="tab" id="tab-curl" aria-selected="false" aria-controls="panel-curl" tabindex="-1">Install Script</button>
            <button role="tab" id="tab-src" aria-selected="false" aria-controls="panel-src" tabindex="-1">From Source</button>
          </div>
          <div class="install-panel" id="panel-brew" role="tabpanel" aria-labelledby="tab-brew">
            <pre><code>brew install TheFreeIntelligenceCompany/tap/bloodtype</code></pre>
            <div class="install-note">macOS Apple Silicon · Upgrade anytime with <code>brew update &amp;&amp; brew upgrade bloodtype</code></div>
          </div>
          <div class="install-panel" id="panel-curl" role="tabpanel" aria-labelledby="tab-curl" hidden>
            <pre><code>curl -fsSL https://raw.githubusercontent.com/TheFreeIntelligenceCompany/bloodtype/main/install.sh | sh</code></pre>
            <div class="install-note">SHA-256 checksum verified · Installs to <code>~/.local/bin/bloodtype</code> · Re-run anytime to upgrade</div>
          </div>
          <div class="install-panel" id="panel-src" role="tabpanel" aria-labelledby="tab-src" hidden>
            <pre><code>git clone https://github.com/TheFreeIntelligenceCompany/bloodtype.git &amp;&amp; cd bloodtype &amp;&amp; blood pkg fetch &amp;&amp; blood build --release</code></pre>
            <div class="install-note">Requires <a href="https://blood-lang.org/">Blood 0.0.24</a></div>
          </div>
        </div>

        <div class="pill-row">
          <a class="pill primary" href="docs.html">Read the Docs</a>
          <a class="pill" href="how-it-works.html">How It Works</a>
          <a class="pill" href="{REPO_URL}">★ Star on GitHub</a>
        </div>

        <div class="showcase">
          <img class="shot" src="screenshots/session.svg" alt="Live tmux capture of BloodType answering a confidential prompt on Base mainnet with inline USDC cost, job ID, and channel ID">
          <p class="shot-caption">Real live <code>tmux</code> capture on Base mainnet — zero <code>TIMP_*</code> env vars. Every answer prints exact USDC cost, job ID, and channel ID.</p>
        </div>

        <div class="metrics">
          <div class="metric"><strong>2.86 ms</strong><span>Native startup time (vs 5.21 ms in Rust)</span></div>
          <div class="metric"><strong>31 MB</strong><span>Single self-contained native binary</span></div>
          <div class="metric"><strong>TDX + H200</strong><span>Hardware-attested TLS-pinned enclaves</span></div>
          <div class="metric"><strong>0 env vars</strong><span>Guided <code>/private-setup</code> inside the TUI</span></div>
        </div>
      </div>
    </div>

    <section class="section" id="how-it-works">
      <div class="container">
        <div class="section-head">
          <div class="section-kicker">How It Works</div>
          <h2>Confidential AI without trusting the cloud operator.</h2>
          <p>BloodType bundles a local hardware verifier and Base mainnet defaults so you go from install to attested private inference in under a minute.</p>
        </div>

        <div class="steps">
          <div class="step">
            <div class="step-num">1</div>
            <h3>Run <code>/private-setup</code></h3>
            <p>BloodType installs the local verifier (<code>timp</code> + NVIDIA <code>nvattest</code>), generates a local <code>0600</code> Base wallet, shows a QR code, and auto-activates as soon as $1–$5 of Base USDC arrives.</p>
          </div>
          <div class="step">
            <div class="step-num">2</div>
            <h3>Hardware Attestation &amp; TLS Pin</h3>
            <p>Before your prompt leaves your laptop, the local proxy verifies the enclave's Intel TDX v4 DCAP quote, checks <code>MRTD</code>/<code>RTMR3</code> against bundled policy, runs <code>nvattest</code> on H200 CC evidence, and pins the enclave's TLS SPKI key.</p>
          </div>
          <div class="step">
            <div class="step-num">3</div>
            <h3>Pay Per Answer &amp; Verify</h3>
            <p>Off-chain EIP-712 vouchers settle micro-USDC over Base's <code>DeliveryChannel</code>. Every reply returns an enclave-signed receipt you can inspect with <code>/proof</code>.</p>
          </div>
        </div>

        <div class="diagram">
          {ARCH_SVG}
        </div>

        <div class="two-col">
          <div class="shot-card">
            <h3>Guided setup right inside the terminal</h3>
            <p>Press <code>Tab</code> to copy your Base address; BloodType polls Base RPC every 5 seconds and switches models automatically.</p>
            <img class="shot" src="screenshots/private-setup.svg" alt="Live tmux capture of /private-setup inside BloodType">
          </div>
          <div class="shot-card">
            <h3>Cryptographic proof on demand</h3>
            <p>Run <code>/proof</code> anytime to inspect the hardware verdict (<code>verified_dcap_v4</code>), pinned measurements, channel balance, and signed receipt.</p>
            <img class="shot" src="screenshots/proof.svg" alt="Live tmux capture of /proof inside BloodType">
          </div>
        </div>

        <div class="pill-row">
          <a class="pill" href="how-it-works.html">Deep dive: Architecture &amp; Trust Boundary →</a>
          <a class="pill" href="wallet.html">Wallet, Limits &amp; Withdrawals →</a>
        </div>
      </div>
    </section>

    <section class="section alt" id="performance">
      <div class="container">
        <div class="section-head">
          <div class="section-kicker">Performance</div>
          <h2>Faster to start than the Rust original.</h2>
          <p>Compiled to native machine code in <a href="https://blood-lang.org/">Blood</a>. Medians of 20–40 alternating runs of release builds on an Apple M4 Max (shorter is better).</p>
        </div>

        <div class="bench-list">
          <div class="bench-row">
            <div class="bench-label"><strong>CLI startup (<code>--version</code>)</strong><span>40 runs</span></div>
            <div class="bench-bars">
              <div class="bar-line"><span>Blood</span><div class="bar-track"><div class="bar-fill blood" style="width:55%"></div></div><span>2.86 ms</span></div>
              <div class="bar-line"><span>Rust</span><div class="bar-track"><div class="bar-fill rust" style="width:100%"></div></div><span>5.21 ms</span></div>
            </div>
          </div>
          <div class="bench-row">
            <div class="bench-label"><strong>List models (cold)</strong><span>40 runs</span></div>
            <div class="bench-bars">
              <div class="bar-line"><span>Blood</span><div class="bar-track"><div class="bar-fill blood" style="width:58%"></div></div><span>3.24 ms</span></div>
              <div class="bar-line"><span>Rust</span><div class="bar-track"><div class="bar-fill rust" style="width:100%"></div></div><span>5.55 ms</span></div>
            </div>
          </div>
          <div class="bench-row">
            <div class="bench-label"><strong>Export 12 MB session to HTML</strong><span>20 runs</span></div>
            <div class="bench-bars">
              <div class="bar-line"><span>Blood</span><div class="bar-track"><div class="bar-fill blood" style="width:69%"></div></div><span>64.7 ms</span></div>
              <div class="bar-line"><span>Rust</span><div class="bar-track"><div class="bar-fill rust" style="width:100%"></div></div><span>94.2 ms</span></div>
            </div>
          </div>
          <div class="bench-row">
            <div class="bench-label"><strong>Release binary size</strong><span>macOS arm64</span></div>
            <div class="bench-bars">
              <div class="bar-line"><span>Blood</span><div class="bar-track"><div class="bar-fill blood" style="width:74%"></div></div><span>31 MB</span></div>
              <div class="bar-line"><span>Rust</span><div class="bar-track"><div class="bar-fill rust" style="width:100%"></div></div><span>42 MB</span></div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section" id="features">
      <div class="container">
        <div class="section-head">
          <div class="section-kicker">Full Agent Harness</div>
          <h2>Built for interactive engineering and headless automation.</h2>
          <p>Use BloodType Private Models or bring your own API key (Anthropic, OpenAI, Google, OpenRouter, Ollama, vLLM).</p>
        </div>

        <div class="grid">
          <div class="card">
            <h3>Subagents &amp; Peer Bus</h3>
            <p>Spawn parallel child agents (<code>--subagents</code>) or connect independent sessions in the same folder via <code>/peers</code>.</p>
          </div>
          <div class="card">
            <h3>MCP Client &amp; Server</h3>
            <p>Connect stdio/HTTP MCP servers with OAuth + <code>tool_search</code>, or expose BloodType's coding tools via <code>bloodtype mcp serve</code>.</p>
          </div>
          <div class="card">
            <h3>Sandboxed Code Mode</h3>
            <p>Run QuickJS WASM scripts that compose tool calls locally and save reusable scripts as first-class tools (<code>/codemode</code>).</p>
          </div>
          <div class="card">
            <h3>3-Layer Permissions</h3>
            <p>Deterministic <code>permissions.json</code> rules, hard credential safety floors, and fail-closed System-1 classifiers.</p>
          </div>
          <div class="card">
            <h3>Branching Sessions &amp; Undo</h3>
            <p>Tree-structured JSONL history with <code>/fork</code>, <code>/tree</code>, HTML export, and workspace file checkpoints via <code>/undo</code>.</p>
          </div>
          <div class="card">
            <h3>ACP, RPC &amp; Blood SDK</h3>
            <p>Run headless with <code>-p</code>, <code>--mode json</code>, <code>--mode rpc</code>, <code>bloodtype acp</code> for Zed/JetBrains, or embed via <code>bloodtype.sdk</code>.</p>
          </div>
        </div>

        <div class="pill-row">
          <a class="pill" href="tooling.html">Explore Advanced Tooling →</a>
        </div>
      </div>
    </section>

    <section class="cta-band">
      <h2>Start coding privately in 60 seconds.</h2>
      <p>Install BloodType with Homebrew or the one-line installer, launch <code>bloodtype</code>, and run <code>/private-setup</code>.</p>
      <div class="pill-row">
        <a class="pill primary" href="docs.html">Get Started</a>
        <a class="pill" href="how-it-works.html">How It Works</a>
        <a class="pill" href="{REPO_URL}">★ Star this repo</a>
      </div>
    </section>
  </main>
{render_footer()}
</body>
</html>
"""


def render_doc_page(filename: str, title: str, sidebar_links: list[tuple[str, str]], body_html: str) -> str:
    active = ' class="active"'
    side_pages = "\n        ".join(
        f'<li><a href="{href}"{active if href == filename else ""}>{label}</a></li>'
        for href, label in DOCS_NAV
    )
    side_toc = "\n        ".join(
        f'<li><a href="#{anchor}">{label}</a></li>' for anchor, label in sidebar_links
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark">
  <title>{title} · BloodType Docs</title>
  <link rel="icon" href="icon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="style.css">
  <script src="site.js" defer></script>
</head>
<body>
{render_header(filename)}
  <div class="shell">
    <aside class="sidebar" aria-label="Documentation">
      <h4>Documentation</h4>
      <ul>
        {side_pages}
      </ul>
      <h4>On This Page</h4>
      <ul>
        {side_toc}
      </ul>
    </aside>
    <main class="content" id="main">
      {body_html}
    </main>
  </div>
{render_footer()}
</body>
</html>
"""

DOCS_QUICKSTART_BODY = """\
<h1>Quick Start</h1>
<p class="lede">Install BloodType in seconds with zero build tools, then set up hardware-verified private models right inside the terminal—or connect your own provider API key.</p>
<div class="pill-row" style="margin-bottom:1.5rem">
  <a class="pill primary" href="#install">Install</a>
  <a class="pill" href="how-it-works.html">How It Works</a>
  <a class="pill" href="wallet.html">Wallet &amp; Proof</a>
  <a class="pill" href="https://github.com/TheFreeIntelligenceCompany/bloodtype">★ Star this repo</a>
</div>

<h2 id="install">1. Install (No Building Required)</h2>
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

<h2 id="in-app">2. Set Up Private Models Inside BloodType</h2>
<p>Launch BloodType with no flags and no environment variables:</p>
<pre><code>bloodtype</code></pre>
<p>Pick <strong>BloodType Private Models (TIMP)</strong> on first launch—or run <code>/private-setup</code> anytime inside the TUI:</p>
<img class="shot" src="screenshots/private-setup.svg" alt="Live tmux screenshot of /private-setup inside BloodType showing Base wallet address and live USDC/ETH polling">
<p>Press <code>Tab</code> to copy your Base address, send $1–$5 of Base USDC + ~$0.05 of Base ETH for gas, and BloodType automatically detects the funds, saves <code>BloodType/Jaython/Qwen4-35B-A3B-FP8-Uncensored</code> as your default, and activates it.</p>

<h2 id="verify">3. Ask &amp; Inspect Every Receipt</h2>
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

HOW_IT_WORKS_BODY = f"""\
<h1>How the Confidential System Works</h1>
<p class="lede">BloodType combines a local verifying proxy, hardware-attested Intel TDX + NVIDIA H200 Confidential Computing enclaves, and Base mainnet USDC micropayment channels so you can buy private AI inference without trusting the cloud operator.</p>

<h2 id="architecture">End-to-End Request Architecture</h2>
<div class="diagram">
{ARCH_SVG}
</div>

<h2 id="lifecycle">Step-by-Step Request Lifecycle</h2>
<ol>
  <li><strong>Proxy auto-start &amp; isolation:</strong> BloodType starts <code>timp up</code> on <code>127.0.0.1:0</code> with a fresh 256-bit bearer token stored in a <code>0600</code> file (never on the command line). Multiple BloodType processes sharing the same wallet and settings safely share one proxy; a watcher stops it when the last BloodType exits.</li>
  <li><strong>Market discovery &amp; policy enforcement:</strong> The proxy queries Base mainnet's <code>ProviderMarket</code> and filters candidates against BloodType's bundled policy (<code>market-policy-8453.json</code>) and the on-chain <code>SoftwareBlocklist</code>.</li>
  <li><strong>Hardware &amp; TLS verification:</strong> Before sending any user prompt, the proxy fetches the enclave's attestation bundle, verifies the Intel TDX v4 DCAP quote against Intel PCS, checks pinned <code>MRTD</code>/<code>RTMR0–3</code> measurements, appraises raw NVIDIA H200 CC evidence locally with <code>nvattest</code>, and pins the enclave's ephemeral TLS SPKI public key.</li>
  <li><strong>Idempotent micropayments:</strong> BloodType attaches a deterministic <code>Idempotency-Key</code> (<code>bloodtype-…</code>) per logical request. The proxy opens/reuses a Base USDC <code>DeliveryChannel</code> and signs an off-chain EIP-712 voucher at normal HTTP speed. Retries of a broken stream reuse the same key so you never pay twice.</li>
  <li><strong>Verified receipt &amp; inline stats:</strong> The enclave streams the answer and signs a delivery receipt with the exact micro-USDC charge, <code>job_id</code>, and <code>channel_id</code>. BloodType shows those inline under every reply and exposes full proof details via <code>/proof</code>.</li>
</ol>

<h2 id="contracts">Built-In Base Mainnet Contracts (v0.1.56)</h2>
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

DOC_PAGES = [
    ("docs.html", "Quick Start", [
        ("install", "Install"),
        ("in-app", "Inside BloodType"),
        ("verify", "Ask & Verify"),
        ("cli", "CLI Quick Start"),
        ("byok", "Own API Key"),
    ], DOCS_QUICKSTART_BODY),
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
    (DIST / "site.js").write_text(SITE_JS, encoding="utf-8")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    icon_src = ROOT / "assets" / "icon.svg"
    if icon_src.exists():
        shutil.copy2(icon_src, DIST / "icon.svg")
    shots_src = ROOT.parent / "docs" / "screenshots"
    shots_dst = DIST / "screenshots"
    if shots_src.exists():
        shots_dst.mkdir(parents=True, exist_ok=True)
        for svg in sorted(shots_src.glob("*.svg")):
            shutil.copy2(svg, shots_dst / svg.name)
    (DIST / "index.html").write_text(render_home(), encoding="utf-8")
    for filename, title, toc, body in DOC_PAGES:
        (DIST / filename).write_text(render_doc_page(filename, title, toc, body), encoding="utf-8")
    print(f"Built homepage + {len(DOC_PAGES)} doc pages into {DIST}")


if __name__ == "__main__":
    main()
