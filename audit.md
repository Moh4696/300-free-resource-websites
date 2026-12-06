# Link audit

Last run: **2026-12-06**, all 300 links, by `scripts/check_links.py`.

Method: a request with a normal Safari user agent that follows redirects, retried once over DNS-over-HTTPS if it fails. A link the checker's network can't connect to at all is fetched through a public reader ([r.jina.ai](https://r.jina.ai/)) from another network. Raw results are in [results.tsv](results.tsv).

| Result | Count | Meaning |
|---|---|---|
| ok | 257 | Loads and returns a page |
| bot-wall | 43 | Refuses scripts (Cloudflare and similar); opens normally in a browser |
| moved | 0 | Lands on another domain or a parked page; listed below |
| broken | 0 | No page returned; listed below |

## Bot-walled (live in a browser)

`tunefind.com` (403), `summarize.tech` (503), `vocalremover.org` (403), `uppbeat.io` (429), `tineye.com` (403), `canva.com` (403), `flaticon.com` (403), `streamlinehq.com` (429), `uiverse.io` (403), `unsplash.com` (401), `pexels.com` (403), `pixabay.com` (403), `openverse.org` (403), `kaboompics.com` (403), `stocksnap.io` (403), `hathitrust.org` (403), `lichess.org` (403), `leetcode.com` (403), `classcentral.com` (403), `realpython.com` (403), `phind.com` (403), `codepen.io` (403), `dnschecker.org` (403), `temp-mail.org` (403), `10minutemail.com` (403), `privnote.com` (403), `whoer.net` (403), `securityheaders.com` (403), `alternativeto.net` (403), `downdetector.com` (403), `flightradar24.com` (403), `camelcamelcamel.com` (403), `manualslib.com` (403), `neal.fun` (403), `rome2rio.com` (403), `quillbot.com` (403), `claude.ai` (403), `chat.mistral.ai` (403), `powerthesaurus.org` (403), `ttsmaker.com` (403), `forvo.com` (403), `musclewiki.com` (403), `examine.com` (429)

## Checked from another network

No connection from the checker's own network, so these were fetched through the reader: `photopea.com` (ok), `undraw.co` (ok), `simpleicons.org` (ok), `heropatterns.com` (ok), `gratisography.com` (ok), `pandoc.org` (ok), `pdfdrive.com` (ok), `ocw.mit.edu` (ok), `fullstackopen.com` (ok), `apps.ankiweb.net` (ok), `sci-hub.al` (ok), `core.ac.uk` (ok), `codebeautify.org` (ok), `dbdiagram.io` (ok), `readme.so` (ok), `choosealicense.com` (ok), `gchq.github.io` (ok), `easings.net` (ok), `responsively.app` (ok), `mermaid.live` (ok), `joplinapp.org` (ok), `etymonline.com` (ok)

## Moved or parked

None.

## Broken

None.

