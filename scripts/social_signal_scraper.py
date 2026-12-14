#!/usr/bin/env python3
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
