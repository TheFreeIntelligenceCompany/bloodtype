#!/usr/bin/env python3
"""Build the website into site/dist/.

    pip install markdown-it-py==3.0.0
    python3 site/build.py
    python3 -m http.server -d site/dist 8000
"""
import html, json, re, shutil
from pathlib import Path
from markdown_it import MarkdownIt

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
DIST = SITE / "dist"
REPO = "https://github.com/TheFreeIntelligenceCompany/typo-blood"
# Sidebar: page name, title, source. The guide pages are the ones `typo guide` prints.
NAV = [
    ("Start", [("index", "Get started", "site/docs/index.md"),
               ("using", "Keys, commands and sessions", "docs/GETTING_STARTED.md"),
               ("themes", "Themes", "site/docs/themes.md")]),
    ("Guide", [(n, t, f"src/guide/{n}.md") for n, t in [
        ("models", "Models and providers"), ("settings", "Settings"), ("permissions", "Permissions"),
        ("tools", "Tools"), ("skills", "Skills"), ("extensions", "Extensions"), ("hooks", "Hooks"), ("mcp", "MCP servers"),
        ("subagents", "Subagents"), ("schedule", "Schedules and triggers"), ("automation", "Scripts and editors"),
        ("secrets", "Secrets"), ("statusline", "Status line")]]),
    ("Reference", [("configuration", "Configuration", "docs/CONFIGURATION.md"),
                   ("extension-api", "Extension API", "docs/EXTENSIONS.md"),
                   ("rpc", "RPC and the Blood SDK", "docs/RPC_AND_EMBEDDING.md"),
                   ("freepi", "FreePi", "docs/FREEPI.md"),
                   ("architecture", "Architecture", "docs/ARCHITECTURE.md")]),
]
PAGES = [(name, title, src) for _, group in NAV for name, title, src in group]
BY_SOURCE = {src: name for name, _, src in PAGES}
md = MarkdownIt("commonmark", {"html": True}).enable("table")


def slug(text):
    """The same anchors GitHub makes, so links between the documents work in both places."""
    return re.sub(r"[^\w\- ]", "", text.lower()).strip().replace(" ", "-")


def link(target, source):
    """Links to a published document go to its page, other files in the repository to GitHub."""
    if re.match(r"^(https?:|mailto:|#)", target):
        for src, name in BY_SOURCE.items():
            if target.split("#")[0] == f"{REPO}/blob/main/{src}":
                return f"{name}.html" + target[len(target.split("#")[0]):]
        return target
    path, _, anchor = target.partition("#")
    if path.endswith(".html"):
        return target
    full = (ROOT / source).parent.joinpath(path).resolve()
    if not full.exists():
        raise SystemExit(f"{source}: broken link {target}")
    rel = full.relative_to(ROOT).as_posix()
    anchor = f"#{anchor}" if anchor else ""
    if rel in BY_SOURCE:
        return f"{BY_SOURCE[rel]}.html{anchor}"
    return f"{REPO}/{'tree' if full.is_dir() else 'blob'}/main/{rel}{anchor}"


def render(source):
    """HTML, the headings of the page, and its text split by heading for the search."""
    tokens = md.parse((ROOT / source).read_text(encoding="utf-8"))
    heads, sections, seen, title = [], [], {}, None
    for i, t in enumerate(tokens):
        if t.type == "heading_open":
            inline = tokens[i + 1]
            text = "".join(c.content for c in inline.children if c.type in ("text", "code_inline"))
            ident = slug(text)
            seen[ident] = seen.get(ident, -1) + 1
            if seen[ident]:
                ident += f"-{seen[ident]}"
            t.attrSet("id", ident)
            if t.tag == "h1":
                title = title or text
            else:
                heads.append((t.tag, ident, text))
            sections.append([ident if t.tag != "h1" else "", text, ""])
        elif t.type == "inline":
            for c in t.children:
                if c.type == "link_open":
                    c.attrSet("href", link(c.attrGet("href"), source))
            if sections and tokens[i - 1].type != "heading_open":
                sections[-1][2] += " " + "".join(c.content for c in t.children if c.type in ("text", "code_inline"))
        elif t.type == "fence" and sections:
            sections[-1][2] += " " + t.content
    out = md.renderer.render(tokens, md.options, {})
    out = re.sub(r"<table>.*?</table>", lambda m: f'<div class="scroll">{m.group(0)}</div>', out, flags=re.S)
    out = re.sub(r"<pre>.*?</pre>", lambda m: f'<div class="code">{m.group(0)}<button type="button" data-copy>Copy</button></div>', out, flags=re.S)
    return out, heads, sections


def fill(template, **values):
    text = (SITE / "pages" / template).read_text(encoding="utf-8")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], text)


def speed():
    """The measured table in README.md as bars, longest first in each pair's own scale."""
    table = (ROOT / "README.md").read_text(encoding="utf-8").split("## Performance", 1)[1].split("\n## ", 1)[0]
    rows = []
    for line in table.splitlines():
        cells = [c.strip().replace("**", "") for c in line.strip("| ").split("|")]
        if len(cells) != 4 or not re.match(r"[\d.]+ ", cells[2]):
            continue
        name = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(cells[0], quote=False))
        blood, rust = (float(c.split()[0]) for c in cells[2:])
        top = max(blood, rust)
        bar = lambda who, n, label: (f'<div class="bar {who}"><span>{who.title()}</span>'
                                     f'<i><b style="width:{n / top * 100:.1f}%"></b></i><em>{label}</em></div>')
        rows.append(f'<div class="pair"><h3>{name}</h3>{bar("blood", blood, cells[2])}{bar("rust", rust, cells[3])}</div>')
    if len(rows) < 9:
        raise SystemExit("README.md: performance table not found")
    return "".join(rows)


def main():
    shutil.rmtree(DIST, ignore_errors=True)
    shutil.copytree(SITE / "assets", DIST / "assets")
    (DIST / "docs").mkdir()
    (DIST / ".nojekyll").touch()
    shots = {n: (SITE / "shots" / f"{n}.html").read_text(encoding="utf-8").rstrip("\n") for n in ("fix", "agents")}
    css = (SITE / "assets" / "theme.css").read_text(encoding="utf-8")
    swatches = "".join(f'<li style="--c:{c}"><b>{n}</b><code>{c}</code></li>' for n, c in re.findall(r"--(\w+): (#\w+); /\* show \*/", css))
    (DIST / "index.html").write_text(fill("index.html", repo=REPO, speed=speed(), swatches=swatches, **shots), encoding="utf-8")
    index = []
    for i, (name, title, source) in enumerate(PAGES):
        body, heads, sections = render(source)
        index += [[name, title, ident, head, re.sub(r"\s+", " ", text).strip()] for ident, head, text in sections]
        side = "".join(f"<h2>{g}</h2><ul>" + "".join(
            f'<li><a href="{n}.html"{" aria-current=page" if n == name else ""}>{t}</a></li>' for n, t, _ in group) + "</ul>"
            for g, group in NAV)
        toc = "".join(f'<li class="{tag}"><a href="#{ident}">{html.escape(text)}</a></li>' for tag, ident, text in heads if tag in ("h2", "h3"))
        near = lambda j, word: f'<a href="{PAGES[j][0]}.html"><small>{word}</small>{PAGES[j][1]}</a>' if 0 <= j < len(PAGES) else "<span></span>"
        (DIST / "docs" / f"{name}.html").write_text(fill(
            "doc.html", title=html.escape(title), body=body, side=side, repo=REPO, source=f"{REPO}/blob/main/{source}",
            toc=f'<nav class="toc" aria-label="On this page"><h2>On this page</h2><ul>{toc}</ul></nav>' if len(heads) > 2 else "",
            near=near(i - 1, "Previous") + near(i + 1, "Next")), encoding="utf-8")
    (DIST / "assets" / "search.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    check()
    print(f"built {len(PAGES) + 1} pages in {DIST}")


def check():
    """Every link and anchor inside the site must lead somewhere."""
    ids = {p: set(re.findall(r'\bid="([^"]+)"', p.read_text(encoding="utf-8"))) for p in DIST.rglob("*.html")}
    bad = []
    for page in ids:
        for target in re.findall(r'(?:href|src|poster)="([^"]+)"', page.read_text(encoding="utf-8")):
            if re.match(r"^(https?:|mailto:|data:)", target):
                continue
            path, _, anchor = html.unescape(target).partition("#")
            to = (page.parent / path).resolve() if path else page
            if to.is_dir():
                to = to / "index.html"
            if not to.exists() or (anchor and anchor not in ids.get(to, {anchor})):
                bad.append(f"{page.relative_to(DIST)}: {target}")
    if bad:
        raise SystemExit("broken links:\n" + "\n".join(bad))


if __name__ == "__main__":
    main()
