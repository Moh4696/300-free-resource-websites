#!/usr/bin/env python3
"""Check every link in data/tools.json and write results.tsv + audit.md.

For each site: follow redirects with a normal browser user agent and record the
final HTTP status and URL. A site that fails is retried once over DNS-over-HTTPS,
so a flaky local resolver can't mark a live site dead. A site this machine can't
connect to at all is fetched once more through a public reader (r.jina.ai) from
another network, so a local network that drops a CDN range can't either.

    python3 scripts/check_links.py            # all 300, ~1 minute
    python3 scripts/check_links.py 25 160     # only these numbers

Status meanings:
  ok        2xx after redirects
  moved     lands on a different domain, or on a parked / blank page. Usually
            a shutdown or an acquisition; needs a human look.
  bot-wall  401 / 403 / 429 / 503: bot protection (Cloudflare etc.). These sites
            load fine in a real browser; they only refuse scripts.
  broken    404 / 410 / other 4xx-5xx, or no response at all. Needs a human look.
"""
import datetime as dt
import json
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/17.0 Safari/605.1.15")
BOT_WALL = {401, 403, 429, 503}


PARKED = ("welcome to nginx", "domain is for sale", "buy this domain", "parked free", "domain parking",
          "this domain may be for sale", "account suspended", "default web page")
MARK = "\n@@CHECK@@"


def host(url):
    h = (urlparse(url).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


def fetch(url, doh=False):
    cmd = ["curl", "-sS", "-L", "--max-time", "25", "--retry", "1", "-A", UA,
           "-H", "Accept: text/html,application/xhtml+xml,*/*;q=0.8",
           "-H", "Accept-Language: en-US,en;q=0.9",
           "-w", MARK + "%{http_code} %{url_effective}", url]
    if doh:
        cmd[1:1] = ["--doh-url", "https://cloudflare-dns.com/dns-query"]
    raw = subprocess.run(cmd, capture_output=True).stdout.decode("utf-8", "ignore")
    body, _, tail = raw.rpartition(MARK)
    code, _, final = tail.strip().partition(" ")
    m = re.search(r"<title[^>]*>(.*?)</title>", body[:400000], re.S | re.I)
    title = re.sub(r"\s+", " ", m.group(1)).strip()[:90] if m else ""
    return int(code) if code.isdigit() else 0, final or url, title


def classify(code, url="", final="", title=""):
    if code in BOT_WALL:
        status = "bot-wall"
    elif 200 <= code < 300:
        status = "ok"
    else:
        return "broken"
    a, b = host(url), host(final)
    if url and b and a != b and not b.endswith("." + a) and not a.endswith("." + b):
        return "moved"
    if any(p in title.lower() for p in PARKED):
        return "moved"
    return status


READER = "https://r.jina.ai/"
reader_lock = threading.Lock()


def fetch_via_reader(url):
    """Second opinion from another network, for links this machine cannot connect to at all.

    Some local networks drop whole CDN ranges (GitHub Pages, Fastly), which would otherwise
    mark live sites as broken. The public reader fetches the page from its own servers and
    reports the target's title, or the error status the target returned."""
    with reader_lock:  # one at a time: the anonymous reader allows about 20 requests a minute
        cmd = ["curl", "-sS", "--max-time", "60", "-H", "Accept: application/json", READER + url]
        raw = subprocess.run(cmd, capture_output=True).stdout.decode("utf-8", "ignore")
        time.sleep(3)
    try:
        d = json.loads(raw)
    except ValueError:
        return 0, url, ""
    data = d.get("data") or {}
    if d.get("code") != 200:
        return 0, url, ""
    m = re.search(r"returned error (\d{3})", str(data.get("warning") or ""))
    title = re.sub(r"\s+", " ", data.get("title") or "").strip()[:90]
    return (int(m.group(1)) if m else 200), data.get("url") or url, title


def check(tool):
    via = "direct"
    code, final, title = fetch(tool["url"])
    if classify(code) not in ("ok",):
        code2, final2, title2 = fetch(tool["url"], doh=True)
        if code2 and (classify(code2) == "ok" or code == 0):
            code, final, title, via = code2, final2, title2, "doh"
    if code == 0:
        code3, final3, title3 = fetch_via_reader(tool["url"])
        if code3:
            code, final, title, via = code3, final3, title3, "reader"
    status = classify(code, tool["url"], final, title)
    return {**tool, "code": code, "final": final, "title": title, "status": status, "via": via}


def main():
    tools = json.loads((ROOT / "data/tools.json").read_text(encoding="utf-8"))
    only = {int(a) for a in sys.argv[1:]}
    todo = [t for t in tools if not only or t["n"] in only]
    with ThreadPoolExecutor(max_workers=16) as pool:
        results = list(pool.map(check, todo))
    for r in results:
        print(f'{r["n"]:>3} {r["status"]:<8} {r["code"]} {r["final"]}' + (' (via reader)' if r["via"] == "reader" else ''))
    if only:
        return

    today = dt.date.today().isoformat()
    tsv = ["n\tsite\tstatus\thttp\tfinal_url\tpage_title\tchecked_via"]
    tsv += [f'{r["n"]}\t{r["name"]}\t{r["status"]}\t{r["code"]}\t{r["final"]}\t{r["title"]}\t{r["via"]}' for r in results]
    (ROOT / "results.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8")

    count = {s: sum(r["status"] == s for r in results) for s in ("ok", "bot-wall", "moved", "broken")}
    lines = [
        "# Link audit", "",
        f"Last run: **{today}**, all {len(results)} links, by `scripts/check_links.py`.", "",
        "Method: a request with a normal Safari user agent that follows redirects, retried once "
        "over DNS-over-HTTPS if it fails. A link the checker's network can't connect to at all is "
        "fetched through a public reader ([r.jina.ai](https://r.jina.ai/)) from another network. "
        "Raw results are in [results.tsv](results.tsv).", "",
        "| Result | Count | Meaning |", "|---|---|---|",
        f'| ok | {count["ok"]} | Loads and returns a page |',
        f'| bot-wall | {count["bot-wall"]} | Refuses scripts (Cloudflare and similar); opens normally in a browser |',
        f'| moved | {count["moved"]} | Lands on another domain or a parked page; listed below |',
        f'| broken | {count["broken"]} | No page returned; listed below |', "",
    ]
    walls = [r for r in results if r["status"] == "bot-wall"]
    if walls:
        lines += ["## Bot-walled (live in a browser)", "",
                  ", ".join(f'`{r["name"]}` ({r["code"]})' for r in walls), ""]
    relayed = [r for r in results if r["via"] == "reader"]
    if relayed:
        lines += ["## Checked from another network", "",
                  "No connection from the checker's own network, so these were fetched through the reader: "
                  + ", ".join(f'`{r["name"]}` ({r["status"]})' for r in relayed), ""]
    for status, head in (("moved", "Moved or parked"), ("broken", "Broken")):
        bad = [r for r in results if r["status"] == status]
        lines += [f"## {head}", ""]
        lines += ([f'- #{r["n"]} `{r["name"]}`: HTTP {r["code"]}, lands on {r["final"]}'
                   + (f' ("{r["title"]}")' if r["title"] else "") for r in bad] or ["None."])
        lines.append("")
    (ROOT / "audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    meta = ROOT / "data/meta.json"
    m = json.loads(meta.read_text()) if meta.exists() else {}
    m.update({"checked": today, "links": {k.replace("-", "_"): v for k, v in count.items()}})
    meta.write_text(json.dumps(m, indent=2) + "\n")
    print(count)


if __name__ == "__main__":
    main()
