#!/usr/bin/env python3
"""Phase 0 READ-ONLY social signal scraper. No posting, no auth, no writes outside logs/.
Sources: HN Algolia front page, Reddit r/news RSS, public RSS (BBC/Reuters/AP via news-aggregation skill list).
Usage: python3 social_signal_scraper.py [--outdir DIR] [--hn-limit 20] [--reddit-limit 20] [--rss-limit 10]
"""
import argparse, json, pathlib, datetime, urllib.request, urllib.parse, xml.etree.ElementTree as ET

UA = {"User-Agent": "scout-swarm-phase0/0.1 by /u/BleakNarratives (local research; read-only)"}
RSS_FEEDS = {
  "BBC World": "http://feeds.bbci.co.uk/news/world/rss.xml",
  "Reuters World": "https://feeds.reuters.com/Reuters/worldNews",
  "AP Top News": "https://feeds.apnews.com/apnews/topnews",
  "NPR News": "https://feeds.npr.org/1001/rss.xml",
  "HN frontpage (rss)": "https://hnrss.org/frontpage",
}
def fetch(url, timeout=12):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def hn(limit):
    url = "https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode({"tags":"front_page","hitsPerPage":limit})
    data = json.loads(fetch(url))
    return [{"source":"Hacker News (Algolia)","title":h.get("title"),"url":h.get("url") or f"https://news.ycombinator.com/item?id={h.get('objectID')}","points":h.get("points"),"comments":h.get("num_comments"),"author":h.get("author")} for h in data.get("hits",[])]

def reddit(limit):
    urls = [
        "https://www.reddit.com/r/news/.rss",
        "https://old.reddit.com/r/news/.rss",
        "https://www.reddit.com/r/news/top.json?limit=%d&raw_json=1" % limit,
        "https://old.reddit.com/r/news/top.json?limit=%d&raw_json=1" % limit,
    ]
    last_err = None
    for url in urls:
        try:
            raw = fetch(url)
            text = raw[:200].decode("utf-8", "ignore").lstrip()
            if text.startswith("{"):
                data = json.loads(raw)
                out = []
                for ch in data.get("data", {}).get("children", [])[:limit]:
                    d = ch.get("data", {})
                    out.append({"source": "Reddit r/news (JSON)", "title": d.get("title"),
                                "url": "https://www.reddit.com" + d.get("permalink", ""),
                                "author": d.get("author"), "points": d.get("score")})
                if out:
                    return out
            else:
                root = ET.fromstring(raw)
                ns = {"a": "http://www.w3.org/2005/Atom"}
                out = []
                for e in root.findall("a:entry", ns)[:limit]:
                    link_el = e.find("a:link", ns)
                    out.append({"source": "Reddit r/news (RSS)",
                                "title": (e.findtext("a:title", default="", namespaces=ns) or "").strip(),
                                "url": (link_el.get("href") if link_el is not None else ""),
                                "author": (e.findtext("a:author/a:name", default="", namespaces=ns) or "").strip()})
                if out:
                    return out
        except Exception as e:
            last_err = e
            continue
    raise last_err or RuntimeError("reddit: all endpoints failed")

def rss_feed(name, url, limit):
    root = ET.fromstring(fetch(url))
    out=[]
    for it in root.iter("item"):
        out.append({"source":name,"title":(it.findtext("title") or "").strip(),"url":(it.findtext("link") or "").strip(),"pubDate":(it.findtext("pubDate") or "").strip()})
        if len(out)>=limit: break
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default=str(pathlib.Path(__file__).resolve().parent.parent/"logs"))
    ap.add_argument("--hn-limit", type=int, default=20)
    ap.add_argument("--reddit-limit", type=int, default=20)
    ap.add_argument("--rss-limit", type=int, default=10)
    a = ap.parse_args()
    outdir = pathlib.Path(a.outdir); outdir.mkdir(parents=True, exist_ok=True)
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    results, errors = [], []
    for label, fn in [("hn", lambda: hn(a.hn_limit)), ("reddit", lambda: reddit(a.reddit_limit))]:
        try: results += fn()
        except Exception as e: errors.append({"source":label,"error":str(e)[:300]})
    for name,url in RSS_FEEDS.items():
        try: results += rss_feed(name,url,a.rss_limit)
        except Exception as e: errors.append({"source":name,"error":str(e)[:300]})
    payload = {"generated":now,"mode":"READ-ONLY Phase 0 (no posting)","count":len(results),"errors":errors,"items":results}
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    (outdir/f"social_signals_{stamp}.json").write_text(json.dumps(payload,indent=2))
    md = [f"# Social Signals — {now} (READ-ONLY)", f"Items: {len(results)} | Source errors: {len(errors)}", ""]
    for e in errors: md.append(f"- ERROR {e['source']}: {e['error']}")
    md.append("")
    for it in results[:120]:
        md.append(f"- [{it.get('source')}] [{it.get('title')}]({it.get('url')})" + (f" — {it['points']}pts" if it.get('points') else ""))
    (outdir/f"social_signals_{stamp}.md").write_text("\n".join(md)+"\n")
    print(json.dumps({"count":len(results),"errors":errors,"json":str(outdir/f"social_signals_{stamp}.json"),"md":str(outdir/f"social_signals_{stamp}.md")},indent=2))

if __name__=="__main__":
    main()
