#!/usr/bin/env python3
"""Phase 1.1 one-shot: rewrite scraper (robust Reddit/Lemmy), rerun it,
retag snippets v2 (word-boundary fixes), write report, git commit+push."""
import json, pathlib, re, subprocess, csv, datetime, collections

HOME = pathlib.Path("/data/data/com.termux/files/home")
P = HOME / "scout-swarm-20261213"
SCRAPER = P / "scripts/social_signal_scraper.py"
report = {"steps": {}}

NEW_SCRAPER = r'''#!/usr/bin/env python3
"""Phase 0/1 READ-ONLY social signal scraper. No posting, no auth, no writes outside logs/.
Sources: HN Algolia, Reddit RSS (rss.reddit.com multi-sub + www fallback, HTML-block-page aware),
Lemmy fallback, public RSS (BBC/NPR/Guardian/AlJazeera/HN). Reuters/AP kept optional (DNS may fail).
Usage: python3 social_signal_scraper.py [--outdir DIR] [--hn-limit 20] [--reddit-limit 20] [--rss-limit 10]
"""
import argparse, json, pathlib, datetime, urllib.request, urllib.parse, urllib.error, xml.etree.ElementTree as ET

UA = {"User-Agent": "scout-swarm-phase0/0.1 by /u/BleakNarratives (local research; read-only)",
      "Accept": "application/rss+xml, application/atom+xml, application/json, text/xml;q=0.9, */*;q=0.8"}
RSS_FEEDS = {
  "BBC World": "http://feeds.bbci.co.uk/news/world/rss.xml",
  "NPR News": "https://feeds.npr.org/1001/rss.xml",
  "Guardian World": "https://www.theguardian.com/world/rss",
  "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
  "HN frontpage (rss)": "https://hnrss.org/frontpage",
  "Reuters World": "https://feeds.reuters.com/Reuters/worldNews",
  "AP Top News": "https://feeds.apnews.com/apnews/topnews",
}

def fetch_bytes(url, headers=None, timeout=15):
    req = urllib.request.Request(url, headers=headers or UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read(), (r.headers.get_content_type() if r.headers else ""), r.status
    except urllib.error.HTTPError as e:
        body = e.read() if getattr(e, "fp", None) else b""
        ct = e.headers.get_content_type() if getattr(e, "headers", None) else ""
        return body, ct, e.code

def fetch(url, timeout=15):
    body, ct, status = fetch_bytes(url, UA, timeout)
    if status >= 400 and not body:
        raise RuntimeError(f"HTTP {status} empty body for {url}")
    return body

def hn(limit):
    url = "https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode({"tags": "front_page", "hitsPerPage": limit})
    data = json.loads(fetch(url))
    return [{"source": "Hacker News (Algolia)", "title": h.get("title"),
             "url": h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}",
             "points": h.get("points"), "comments": h.get("num_comments"), "author": h.get("author")}
            for h in data.get("hits", [])]

def _local(tag):
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag

def _child_text(el, name):
    for ch in el:
        if _local(ch.tag) == name:
            if ch.text and ch.text.strip():
                return ch.text.strip()
            for sub in ch:
                if sub.text and sub.text.strip():
                    return sub.text.strip()
    return ""

def _child_href(el, name="link"):
    for ch in el:
        if _local(ch.tag) == name:
            href = ch.get("href")
            if href:
                return href
            if ch.text and ch.text.strip():
                return ch.text.strip()
    return ""

def parse_reddit_or_lemmy(body, url, limit, status, ct):
    text = body[:600].decode("utf-8", "ignore").lstrip()
    low = text.lower()
    if low.startswith("<!doctype") or low.startswith("<html"):
        raise RuntimeError(f"HTML block page status={status} ct={ct} url={url}")
    if text.startswith("{"):
        data = json.loads(body)
        if isinstance(data.get("posts"), list):  # Lemmy
            out = []
            for p in data["posts"][:limit]:
                post = p.get("post", {}) or {}
                creator = p.get("creator", {}) or {}
                out.append({"source": "Lemmy (fallback)", "title": post.get("name"),
                            "url": post.get("url") or post.get("ap_id") or "",
                            "author": creator.get("preferred_username") or creator.get("actor_id", "")})
            return out
        children = (data.get("data") or {}).get("children") or []
        out = []
        for ch in children[:limit]:
            d = ch.get("data", {}) or {}
            out.append({"source": "Reddit (JSON)", "title": d.get("title"),
                        "url": "https://www.reddit.com" + d.get("permalink", ""),
                        "author": d.get("author"), "points": d.get("score")})
        return out
    if text.startswith("<"):
        root = ET.fromstring(body)
        out = []
        for el in root.iter():
            if _local(el.tag) in ("entry", "item"):
                out.append({"source": "Reddit (RSS)", "title": _child_text(el, "title"),
                            "url": _child_href(el, "link") or _child_text(el, "link"),
                            "author": _child_text(el, "author") or _child_text(el, "creator")})
                if len(out) >= limit:
                    break
        return out
    raise RuntimeError(f"unrecognized body status={status} ct={ct} first={text[:120]!r} url={url}")

def reddit(limit):
    urls = []
    for sub in ["news", "worldnews", "technology", "programming"]:
        urls.append(f"https://rss.reddit.com/r/{sub}/.rss")
        urls.append(f"https://www.reddit.com/r/{sub}/.rss")
    urls += [
        "https://old.reddit.com/r/news/.rss",
        "https://sh.reddit.com/r/news/.rss",
        "https://www.reddit.com/r/news/top.json?limit=20&raw_json=1",
        "https://lemmy.world/api/v3/post/list?limit=20&type=All&sort=Hot",
        "https://lemmy.ml/api/v3/post/list?limit=20&type=All&sort=Hot",
    ]
    errors = []
    for url in urls:
        try:
            body, ct, status = fetch_bytes(url, UA, timeout=15)
            items = parse_reddit_or_lemmy(body, url, limit, status, ct)
            if items:
                return items
            errors.append(f"{url} status={status} ct={ct} empty/unparsed first={body[:100]!r}")
        except Exception as e:
            errors.append(f"{url} :: {str(e)[:220]}")
    raise RuntimeError(" | ".join(errors)[:1200])

def rss_feed(name, url, limit):
    body, ct, status = fetch_bytes(url, UA, timeout=20)
    text = body[:400].decode("utf-8", "ignore").lstrip().lower()
    if text.startswith("<!doctype") or text.startswith("<html"):
        raise RuntimeError(f"HTML block page status={status} ct={ct}")
    root = ET.fromstring(body)
    out = []
    for it in root.iter():
        if _local(it.tag) == "item":
            out.append({"source": name, "title": _child_text(it, "title"),
                        "url": _child_text(it, "link"), "pubDate": _child_text(it, "pubDate")})
            if len(out) >= limit:
                break
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default=str(pathlib.Path(__file__).resolve().parent.parent / "logs"))
    ap.add_argument("--hn-limit", type=int, default=20)
    ap.add_argument("--reddit-limit", type=int, default=20)
    ap.add_argument("--rss-limit", type=int, default=10)
    a = ap.parse_args()
    outdir = pathlib.Path(a.outdir); outdir.mkdir(parents=True, exist_ok=True)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    results, errors = [], []
    for label, fn in [("hn", lambda: hn(a.hn_limit)), ("reddit", lambda: reddit(a.reddit_limit))]:
        try:
            results += fn()
        except Exception as e:
            errors.append({"source": label, "error": str(e)[:1200]})
    for name, url in RSS_FEEDS.items():
        try:
            results += rss_feed(name, url, a.rss_limit)
        except Exception as e:
            errors.append({"source": name, "error": str(e)[:400]})
    payload = {"generated": now, "mode": "READ-ONLY Phase 0/1 (no posting)", "count": len(results), "errors": errors, "items": results}
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    (outdir / f"social_signals_{stamp}.json").write_text(json.dumps(payload, indent=2))
    md = [f"# Social Signals - {now} (READ-ONLY)", f"Items: {len(results)} | Source errors: {len(errors)}", ""]
    for e in errors:
        md.append(f"- ERROR {e['source']}: {e['error']}")
    md.append("")
    for it in results[:150]:
        md.append(f"- [{it.get('source')}] [{it.get('title')}]({it.get('url')})" + (f" - {it['points']}pts" if it.get('points') else ""))
    (outdir / f"social_signals_{stamp}.md").write_text("\n".join(md) + "\n")
    print(json.dumps({"count": len(results), "errors": errors,
                      "json": str(outdir / f"social_signals_{stamp}.json"),
                      "md": str(outdir / f"social_signals_{stamp}.md")}, indent=2))

if __name__ == "__main__":
    main()
'''

SCRAPER.write_text(NEW_SCRAPER)
report["steps"]["scraper_rewrite"] = "ok: rss.reddit.com multi-sub, HTML-block aware, HTTPError-body parse, Lemmy fallback, Guardian/AlJazeera added"

# ---------- rerun scraper ----------
r = subprocess.run(["python3", str(SCRAPER)], capture_output=True, text=True, timeout=240)
report["steps"]["scraper_rc"] = r.returncode
try:
    out = json.loads(r.stdout)
    report["steps"]["scraper_count"] = out.get("count")
    report["steps"]["scraper_errors"] = out.get("errors")
    report["steps"]["scraper_json"] = out.get("json")
    sig = json.loads(pathlib.Path(out["json"]).read_text())
    by_src = collections.Counter(i.get("source") for i in sig.get("items", []))
    report["steps"]["by_source"] = dict(by_src)
    reddit_items = [i for i in sig.get("items", []) if "Reddit" in (i.get("source") or "") or "Lemmy" in (i.get("source") or "")]
    report["steps"]["reddit_lemmy_items"] = len(reddit_items)
    report["steps"]["reddit_sample"] = [i.get("title") for i in reddit_items[:4]]
except Exception as e:
    report["steps"]["scraper_parse_error"] = str(e)
    report["steps"]["stdout_tail"] = (r.stdout or "")[-800:]
    report["steps"]["stderr_tail"] = (r.stderr or "")[-800:]

# ---------- retag v2 ----------
def count_word(hay, w):
    return len(re.findall(r"(?<![a-z])" + re.escape(w) + r"(?![a-z])", hay))

def score(hay, specs):
    s = 0
    for kind, val in specs:
        s += count_word(hay, val) if kind == "word" else hay.count(val)
    return s

AUDIENCES = {
    "portfolio_managers": [("sub", "portfolio"), ("word", "fund"), ("sub", "quant"), ("sub", "backtest"),
                           ("sub", "predict"), ("sub", "forecast"), ("sub", "market simulation"), ("sub", "market-sim"),
                           ("sub", "kronos"), ("sub", "chronoscout"), ("sub", "8-k"), ("word", "sec"),
                           ("sub", "securit"), ("sub", "oracle"), ("sub", "signal"), ("sub", "analytic"),
                           ("sub", "modeling"), ("sub", "modelling"), ("word", "risk"), ("sub", "simulat")],
    "executives": [("sub", "executive"), ("word", "ceo"), ("sub", "chief"), ("sub", "boardroom"),
                   ("sub", "enterprise"), ("sub", "corporate"), ("sub", "leadership"), ("sub", "dashboard"),
                   ("sub", "orchestrat"), ("word", "saas"), ("word", "paas"), ("sub", "pitch")],
    "angel_investors": [("word", "angel"), ("sub", "investor"), ("sub", "venture"), ("sub", "fundrais"),
                        ("word", "seed"), ("sub", "startup"), ("sub", "scouting report"), ("sub", "scouting-report"),
                        ("sub", "pitch"), ("word", "capital"), ("sub", "deal flow"), ("sub", "sovereign edge")],
    "distributors": [("sub", "distribut"), ("sub", "channel"), ("sub", "reseller"), ("sub", "wholesale"),
                     ("sub", "marketplace"), ("sub", "go-to-market"), ("word", "gtm"), ("sub", "outreach"),
                     ("sub", "pipeline"), ("sub", "passive income"), ("sub", "passive_income"), ("sub", "monetiz"),
                     ("sub", "affiliate"), ("sub", "partner"), ("word", "sales")],
}
CAPS = {
    "predictive_modeling": [("sub", "predict"), ("sub", "forecast"), ("sub", "model"), ("sub", "oracle"),
                            ("sub", "kronos"), ("sub", "chronoscout"), ("sub", "signal"), ("sub", "analytic")],
    "market_simulation": [("sub", "simulat"), ("sub", "market-sim"), ("word", "engine")],
    "passive_income_pipeline": [("sub", "passive"), ("sub", "distribut"), ("word", "sales"),
                                ("sub", "pipeline"), ("sub", "monetiz"), ("sub", "income")],
    "scout_engine": [("sub", "scout")],
    "swarm_orchestration": [("sub", "swarm"), ("sub", "orchestrat")],
}

# v1 counts for delta
v1_counts = {}
try:
    v1_counts = json.loads((P / "reports/PHASE1_REPORT.json").read_text()).get("steps", {}).get("audience_counts", {})
except Exception:
    pass

inv = json.loads((P / "inventory/scout_snippets.json").read_text())
items, aud_counts, cap_counts = [], collections.Counter(), collections.Counter()
for block in inv.get("scan", []):
    root = block.get("root", "")
    for h in block.get("hits", []):
        hay = (h.get("name", "") + " " + h.get("path", "")).lower()
        scores = {}
        for aud, specs in AUDIENCES.items():
            s = score(hay, specs)
            if s > 0:
                scores[aud] = s
        caps = [c for c, specs in CAPS.items() if score(hay, specs) > 0]
        primary = max(scores, key=scores.get) if scores else "general_swarm_intel"
        for a in scores:
            aud_counts[a] += 1
        for c in caps:
            cap_counts[c] += 1
        items.append({"name": h.get("name"), "path": h.get("path"), "is_dir": h.get("is_dir"),
                      "root": root, "primary_audience": primary,
                      "audience_scores": dict(sorted(scores.items(), key=lambda x: -x[1])),
                      "capabilities": caps})
aud_counts["general_swarm_intel"] = sum(1 for i in items if i["primary_audience"] == "general_swarm_intel")
now = datetime.datetime.now(datetime.timezone.utc).isoformat()
tagged = {"generated": now, "version": "v2-word-boundary", "total": len(items),
          "audience_counts": dict(aud_counts), "capability_counts": dict(cap_counts),
          "v1_audience_counts": v1_counts, "items": items}
(P / "inventory/tagged_snippets.json").write_text(json.dumps(tagged, indent=1))
report["steps"]["tagged_total"] = len(items)
report["steps"]["audience_counts_v2"] = dict(aud_counts)
report["steps"]["audience_counts_v1"] = v1_counts
report["steps"]["capability_counts"] = dict(cap_counts)

with open(P / "inventory/audience_feed.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "path", "is_dir", "root", "primary_audience", "audiences", "capabilities"])
    for i in items:
        w.writerow([i["name"], i["path"], i["is_dir"], i["root"], i["primary_audience"],
                    ";".join(f"{k}:{v}" for k, v in i["audience_scores"].items()), ";".join(i["capabilities"])])

md = [f"# Audience Tags v2 - {now}", f"Total tagged: {len(items)}", "",
      "Fixes vs v1: word-boundary matching (changelog no longer matches angel), generic swarm/analytics/management removed from executives.", "",
      "## Audience counts v2 (multi-label) vs v1", ""]
for a, c in aud_counts.most_common():
    md.append(f"- **{a}**: {c} (v1: {v1_counts.get(a, 0)})")
md += ["", "## Capability counts", ""]
for c, n in cap_counts.most_common():
    md.append(f"- **{c}**: {n}")
md += ["", "## Root x primary audience", ""]
for block in inv.get("scan", []):
    root = block.get("root", "?")
    prim = collections.Counter(i["primary_audience"] for i in items if i["root"] == root)
    md.append(f"### {root} (exists={block.get('exists')}, hits={block.get('hit_count')})")
    for a, c in prim.most_common():
        md.append(f"- {a}: {c}")
    md.append("")
for aud in ["portfolio_managers", "executives", "angel_investors", "distributors"]:
    top = sorted([i for i in items if aud in i["audience_scores"]], key=lambda i: -i["audience_scores"][aud])[:12]
    md.append(f"## Top {aud} (v2)")
    for i in top:
        md.append(f"- `{i['name']}` (score {i['audience_scores'][aud]}) - {i['path']}")
    md.append("")
(P / "inventory/audience_tags.md").write_text("\n".join(md) + "\n")

# ---------- report ----------
lines = [f"# Phase 1.1 Report - {now}", "",
         f"- Scraper rewrite: {report['steps'].get('scraper_rewrite')}",
         f"- Scraper rc: {report['steps'].get('scraper_rc')} | items: {report['steps'].get('scraper_count')} | reddit/lemmy items: {report['steps'].get('reddit_lemmy_items')}",
         f"- By source: {report['steps'].get('by_source')}",
         f"- Reddit/Lemmy sample: {report['steps'].get('reddit_sample')}",
         f"- Scraper errors: {report['steps'].get('scraper_errors')}",
         f"- Tagged total: {len(items)}", "",
         "## Audience v2 vs v1", ""]
for a, c in aud_counts.most_common():
    lines.append(f"- **{a}**: {c} (v1: {v1_counts.get(a, 0)})")
lines += ["", "## Capabilities", ""]
for c, n in cap_counts.most_common():
    lines.append(f"- **{c}**: {n}")
lines += ["", "Cron: `scoutswarm-social-signals-6h` registered via ZeroClaw cron_add (shell, 0 */6 * * * America/Chicago, local logs only).",
          "Outputs: inventory/tagged_snippets.json, inventory/audience_tags.md, inventory/audience_feed.csv", ""]
(P / "reports/PHASE1_1_REPORT.md").write_text("\n".join(lines))
(P / "reports/PHASE1_1_REPORT.json").write_text(json.dumps(report, indent=2, default=str) + "\n")

# ---------- git ----------
def git(*args, timeout=120):
    r = subprocess.run(["git", "-C", str(P), *args], capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "")[-600:], (r.stderr or "")[-600:]
rc, o, e = git("add", "-A"); report["steps"]["git_add_rc"] = rc
rc, o, e = git("add", "-f", "inventory/tagged_snippets.json", "inventory/audience_feed.csv", "inventory/audience_tags.md")
report["steps"]["git_add_force_rc"] = rc
rc, o, e = git("commit", "-m", "Phase 1.1: robust Reddit/Lemmy fallback, HTML-block aware scraper, retag v2 word-boundary fixes")
report["steps"]["git_commit"] = f"rc={rc} {o} {e}"
if rc == 0:
    rc2, o2, e2 = git("push")
    report["steps"]["git_push"] = f"rc={rc2} {o2} {e2}"
rc, o, e = git("status", "--short"); report["steps"]["git_status_after"] = o
rc, o, e = git("log", "--oneline", "-3"); report["steps"]["git_log"] = o
(P / "reports/PHASE1_1_REPORT.json").write_text(json.dumps(report, indent=2, default=str) + "\n")

print(json.dumps(report, indent=2, default=str))
print("\n=== PHASE1_1_REPORT.md ===")
print("\n".join(lines))
