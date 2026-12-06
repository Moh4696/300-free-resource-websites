#!/usr/bin/env python3
"""Build README.md and the website (docs/index.html) from data/.

data/tools.json       every site: number, name, url, category, cost, open source, review
data/categories.json  category order, names, emoji and one-line blurbs
data/featured.json    editor's picks and quick picks on the home page
data/meta.json        last link-check date and counts (written by check_links.py)

    python3 scripts/build.py
"""
import html
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
REPO = "Moh4696/300-free-resource-websites"
PAGES = "https://moh4696.github.io/300-free-resource-websites/"
COSTS = {"free": "🟢&nbsp;Free", "tier": "🟡&nbsp;Free&nbsp;tier", "grey": "⚠️&nbsp;Legally&nbsp;grey"}
# Riso inks for category colors: (fill for blocks, deep ink that passes contrast as text on paper)
INKS = {
    "red": ("#ff6b5e", "#d92b1c"), "cobalt": ("#7b95ff", "#2f56e8"), "yellow": ("#ffd23f", "#876500"),
    "pink": ("#ff8fd1", "#c42c84"), "green": ("#3ccf8e", "#007a43"), "orange": ("#ff9a3c", "#b25000"),
    "violet": ("#b49bff", "#6b3fe0"), "teal": ("#4fd3dc", "#0a7f88"),
}


def load(name, default=None):
    p = ROOT / "data" / name
    if not p.exists() and default is not None:
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def validate(tools, cats, featured):
    slugs = {c["slug"] for c in cats}
    errors = [f'category {c["slug"]}: ink must be one of {list(INKS)}' for c in cats if c.get("ink") not in INKS]
    if [t["n"] for t in tools] != list(range(1, len(tools) + 1)):
        errors.append("numbers must run 1..N in order")
    seen = set()
    for t in tools:
        host = urlparse(t["url"]).hostname
        if t["cat"] not in slugs:
            errors.append(f'#{t["n"]}: unknown category {t["cat"]}')
        if t["cost"] not in COSTS:
            errors.append(f'#{t["n"]}: cost must be one of {list(COSTS)}')
        if not t["url"].startswith("https://") or not host:
            errors.append(f'#{t["n"]}: url must be https')
        if "—" in t["review"]:
            errors.append(f'#{t["n"]}: use -- instead of an em dash')
        if t["url"] in seen:
            errors.append(f'#{t["n"]}: duplicate url')
        seen.add(t["url"])
    ns = {t["n"] for t in tools}
    for key in ("picks", "quick"):
        errors += [f"featured.{key}: #{n} does not exist" for n in featured[key] if n not in ns]
    # keep categories contiguous so the README numbering reads in order
    order = [t["cat"] for t in tools]
    if order != sorted(order, key=[c["slug"] for c in cats].index):
        errors.append("tools must be grouped by category in categories.json order")
    if errors:
        sys.exit("data errors:\n  " + "\n  ".join(errors))


def md_cell(s):
    return s.replace("|", "\\|").replace("\n", " ")


def build_readme(tools, cats, meta):
    n, nc = len(tools), len(cats)
    free = sum(t["cost"] == "free" for t in tools)
    tier = sum(t["cost"] == "tier" for t in tools)
    oss = sum(t["oss"] for t in tools)
    grey = sum(t["cost"] == "grey" for t in tools)
    checked = meta.get("checked", "")
    links = meta.get("links", {})
    badge_date = checked.replace("-", "--")
    out = [
        '<a id="top"></a>',
        '<div align="center">',
        "",
        f'<a href="{PAGES}"><img src="docs/assets/banner.png" alt="{n} Free Resource Websites: hand-picked, every link checked" width="100%"></a>',
        "",
        f"### {n} genuinely useful free websites across {nc} categories.<br>Every link checked. Every catch spelled out.",
        "",
        f'<a href="{PAGES}"><img alt="Open the website" src="https://img.shields.io/badge/open_the_website-ff3d2e?style=for-the-badge&logoColor=white"></a>',
        f'<img alt="{n} sites" src="https://img.shields.io/badge/sites-{n}-ffd23f?style=for-the-badge&labelColor=141414">',
        f'<img alt="{nc} categories" src="https://img.shields.io/badge/categories-{nc}-7b95ff?style=for-the-badge&labelColor=141414">',
        f'<img alt="Links checked {checked}" src="https://img.shields.io/badge/links_checked-{badge_date}-3ccf8e?style=for-the-badge&labelColor=141414">',
        "",
        f"**[Website]({PAGES})** · [Categories](#categories) · [Labels](#labels) · [How links are checked](#how-links-are-checked) · [Contribute](#contributing)",
        "",
        "</div>",
        "",
        "---",
        "",
        f"The [website]({PAGES}) has instant search (<kbd>⌘</kbd> <kbd>K</kbd>), filters by cost, a random pick, saved sites and dark mode. "
        "On GitHub, jump to a category below or press <kbd>Ctrl/⌘</kbd> <kbd>F</kbd>.",
        "",
        '<a id="labels"></a>',
        "",
        "## Labels",
        "",
        "| Label | Meaning | Sites |",
        "|---|---|--:|",
        f"| 🟢&nbsp;**Free** | What the review describes costs nothing. Some ask for an account, show ads or want attribution, and the review says so. | {free} |",
        f"| 🟡&nbsp;**Free&nbsp;tier** | A real free plan with limits. Paid plans unlock resolution, credits or features. | {tier} |",
        f"| 🔓&nbsp;**Open&nbsp;source** | Public code you can audit, self-host or fork. Shown next to the cost label. | {oss} |",
        f"| ⚠️&nbsp;**Legally&nbsp;grey** | Shares copyrighted material without permission. Listed for completeness; using it may be illegal where you live. | {grey} |",
        "",
        '<a id="categories"></a>',
        "",
        "## Categories",
        "",
        "<table>",
    ]
    rows = [cats[i:i + 3] for i in range(0, nc, 3)]
    for row in rows:
        out.append("<tr>")
        for c in row:
            cnt = sum(t["cat"] == c["slug"] for t in tools)
            out.append(f'<td width="33%">{c["emoji"]} <a href="#{c["slug"]}"><b>{html.escape(c["name"])}</b></a><br><sub>{cnt} sites</sub></td>')
        out.append("</tr>")
    out += ["</table>", ""]

    for i, c in enumerate(cats, 1):
        items = [t for t in tools if t["cat"] == c["slug"]]
        out += [
            f'<a id="{c["slug"]}"></a>',
            "",
            f'## {c["emoji"]} {c["name"]}',
            "",
            f'<sub>{i:02d} · {len(items)} sites · <a href="{PAGES}#/c/{c["slug"]}">open on the website</a></sub>',
            "",
            f'*{c["blurb"]}*',
            "",
            "| # | Site | What it's good for | Cost |",
            "|--:|---|---|---|",
        ]
        for t in items:
            cost = COSTS[t["cost"]] + ("<br>🔓&nbsp;Open&nbsp;source" if t["oss"] else "")
            out.append(f'| {t["n"]} | [**{md_cell(t["name"])}**]({t["url"]}) | {md_cell(t["review"])} | {cost} |')
        out += ["", '<div align="right"><sub><a href="#top">↑ back to top</a></sub></div>', ""]

    out += [
        "---",
        "",
        '<a id="how-links-are-checked"></a>',
        "",
        "## How links are checked",
        "",
        f"`scripts/check_links.py` opens every link with a normal browser user agent, follows redirects and records where it lands. "
        f"Last run: **{checked}** across all {n} links: {links.get('ok', 0)} loaded normally and {links.get('bot_wall', 0)} sit behind "
        "bot protection (Cloudflare and similar), which blocks scripts but opens fine in a browser.",
        "",
        "Sites that redirect to a different company, park their domain or stop serving content are reviewed by hand, then replaced or removed. "
        "The summary is in [audit.md](audit.md) and the raw results in [results.tsv](results.tsv).",
        "",
        '<a id="contributing"></a>',
        "",
        "## Contributing",
        "",
        "Know a free site that belongs here, or spotted a dead link? Open an issue or a pull request.",
        "",
        "1. Edit [`data/tools.json`](data/tools.json). Each entry has a name, url, category, cost (`free`, `tier` or `grey`), `oss` and a one-line review that names the catch.",
        "2. Run `python3 scripts/build.py`. It checks the data and regenerates this README and the website in `docs/`.",
        "3. Optional: `python3 scripts/check_links.py` re-checks every link and updates `audit.md`.",
        "",
        "## About",
        "",
        "Hey, I'm m0h. Researcher and content creator on X, 5+ years in. I write daily about AI, agents and the tools shaping the new world, "
        "in a way that actually helps you use them. Follow [@exploraX_](https://x.com/exploraX_) for more lists like this.",
        "",
        '<div align="center"><sub>If this list saved you a search, a ⭐ helps other people find it.</sub></div>',
        "",
    ]
    return "\n".join(out)


def build_site(tools, cats, meta, featured):
    title = f"{len(tools)} Free Resource Websites · every link checked"
    desc = (f"{len(tools)} hand-picked free websites across {len(cats)} categories, each with an honest one-line review. "
            "Free tiers and legally grey sites are labelled.")
    app = {
        "title": title, "repo": REPO, "pages": PAGES,
        "tools": tools, "cats": cats, "inks": INKS, "picks": featured["picks"], "quick": featured["quick"],
        "meta": {"checked": meta.get("checked"), "links": meta.get("links", {})},
    }
    noscript = "<h1>" + html.escape(title) + "</h1>" + "".join(
        f'<h2>{html.escape(c["name"])}</h2><ul>' + "".join(
            f'<li><a href="{html.escape(t["url"])}">{html.escape(t["name"])}</a>: {html.escape(t["review"])}</li>'
            for t in tools if t["cat"] == c["slug"]) + "</ul>"
        for c in cats)
    tpl = (ROOT / "scripts/template.html").read_text(encoding="utf-8")
    data = json.dumps(app, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = (tpl.replace("__APP__", data)
               .replace("__TITLE__", html.escape(title))
               .replace("__DESC__", html.escape(desc))
               .replace("__PAGES__", PAGES)
               .replace("__REPO__", REPO)
               .replace("__NOSCRIPT__", noscript))
    (ROOT / "docs/assets").mkdir(parents=True, exist_ok=True)
    (ROOT / "docs/index.html").write_text(page, encoding="utf-8")
    (ROOT / "docs/assets/favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
        '<defs><clipPath id="r"><circle cx="25" cy="32" r="20"/></clipPath></defs>'
        '<circle cx="39" cy="32" r="20" fill="#2f56e8"/>'
        '<circle cx="25" cy="32" r="20" fill="#ff3d2e"/>'
        '<circle cx="39" cy="32" r="20" fill="#2f152a" clip-path="url(#r)"/>'
        "</svg>\n", encoding="utf-8")


def main():
    tools, cats = load("tools.json"), load("categories.json")
    featured, meta = load("featured.json"), load("meta.json", {})
    validate(tools, cats, featured)
    build_site(tools, cats, meta, featured)
    (ROOT / "README.md").write_text(build_readme(tools, cats, meta), encoding="utf-8")
    print(f"built README.md and docs/index.html: {len(tools)} sites, {len(cats)} categories")


if __name__ == "__main__":
    main()
