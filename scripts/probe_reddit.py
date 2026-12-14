#!/usr/bin/env python3
"""Probe Reddit/Lemmy endpoints: status, content-type, first bytes. Read-only."""
import urllib.request, urllib.error, json

HEADERS = [
    ("reddit-UA", {"User-Agent": "scout-swarm-phase0/0.1 by /u/BleakNarratives (local research; read-only)"}),
    ("mozilla-UA", {"User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36",
                    "Accept": "application/json, application/rss+xml, text/html;q=0.8"}),
]
URLS = [
    "https://www.reddit.com/r/news/.rss",
    "https://old.reddit.com/r/news/.rss",
    "https://sh.reddit.com/r/news/.rss",
    "https://www.reddit.com/r/news/top.json?limit=5&raw_json=1",
    "https://old.reddit.com/r/news/top.json?limit=5&raw_json=1",
    "https://api.reddit.com/r/news/top?raw_json=1&limit=5",
    "https://lemmy.world/api/v3/posts?limit=5",
    "https://lemmy.world/c/news.rss",
]

for label, hdrs in HEADERS:
    print(f"===== UA: {label} =====")
    for url in URLS:
        try:
            req = urllib.request.Request(url, headers=hdrs)
            with urllib.request.urlopen(req, timeout=12) as r:
                body = r.read(600)
                print(f"{r.status} {r.headers.get_content_type()} {url}")
                print("   ", body[:300].decode("utf-8", "ignore").replace("\n", " ")[:300])
        except urllib.error.HTTPError as e:
            body = e.read(300) if e.fp else b""
            print(f"HTTP {e.code} {url} :: {body[:200].decode('utf-8','ignore').replace(chr(10),' ')[:200]}")
        except Exception as e:
            print(f"ERR {url} :: {e}")
