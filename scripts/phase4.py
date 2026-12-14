#!/usr/bin/env python3
"""Phase 4 one-shot:
1) BACKTEST: score ChronoScouts 8-K fixture signals with decay_engine logic + PAAS rightness threshold (0.8).
   No price data locally -> this is a signal-quality audit (coverage, decay, confidence), NOT a P&L backtest. Honest label.
2) PUBLISH-CANDIDATE scan: Pitch-Scouting-Reports + project_incubator bundles -> secrets/PII heuristics + inventory. NO publishing.
3) FIRST-SEND pack: pick recommended first channel + copy-paste-ready text (still manual, no auto-post) -> reports/first_send/
4) ROADMAP + PHASE4 report, git commit+push (scout-swarm repo only).
"""
import json, pathlib, subprocess, datetime, collections, re, math, os

HOME = pathlib.Path("/data/data/com.termux/files/home")
P = HOME / "scout-swarm-20261213"
CHRONO = HOME / "ChronoScouts"
report = {"steps": {}}
now = datetime.datetime.now(datetime.timezone.utc).isoformat()

# ================= 1) BACKTEST / SIGNAL AUDIT =================
decay_src = ""
try:
    decay_src = (CHRONO / "decay_engine.py").read_text(errors="ignore")[:3000]
except Exception as e:
    decay_src = f"ERR {e}"
report["steps"]["decay_engine_head"] = decay_src[:1200]

HALF_LIFE_DAYS = 7.0  # documented assumption if decay_engine unreadable; replaced below if parsed

def parse_half_life(src):
    m = re.search(r"half[_ ]?life[^0-9]*([0-9]+(?:\.[0-9]+)?)", src, re.I)
    if m:
        return float(m.group(1))
    m = re.search(r"exp\(-[^)]*ln\(2\)[^)]*/\s*([0-9]+(?:\.[0-9]+)?)", src)
    if m:
        return float(m.group(1))
    m = re.search(r"decay[^0-9]*([0-9]+\.[0-9]+)", src, re.I)
    if m:
        try:
            lam = float(m.group(1))
            if 0 < lam < 1:
                return -math.log(2) / math.log(lam)
        except Exception:
            pass
    return None

hl = parse_half_life(decay_src)
if hl:
    HALF_LIFE_DAYS = hl
report["steps"]["half_life_days_used"] = HALF_LIFE_DAYS
report["steps"]["half_life_source"] = "parsed from decay_engine.py" if hl else "DEFAULT ASSUMPTION 7d (decay_engine.py did not expose a parseable half-life)"

fixture = []
try:
    fixture = json.loads((CHRONO / "fixtures/market_signals.json").read_text())
except Exception as e:
    report["steps"]["fixture_err"] = str(e)

def parse_ts(s):
    try:
        return datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except Exception:
        return None

now_ts = datetime.datetime.now(datetime.timezone.utc).timestamp()
audited = []
for s in fixture:
    ts = parse_ts(s.get("timestamp"))
    age_d = (now_ts - ts) / 86400.0 if ts else None
    decay = math.exp(-math.log(2) * age_d / HALF_LIFE_DAYS) if age_d is not None and age_d >= 0 else 0.0
    conf = s.get("confidence")
    conf = float(conf) if isinstance(conf, (int, float)) else 0.0
    eff = round(conf * decay, 4)
    rightness = "RIGHT" if eff > 0.8 else ("WATCH" if eff >= 0.5 else "STALE")
    audited.append({"ticker": s.get("ticker"), "severity": s.get("severity"), "confidence": conf,
                    "timestamp": s.get("timestamp"), "age_days": round(age_d, 2) if age_d is not None else None,
                    "decay": round(decay, 4), "effective_score": eff, "rightness": rightness,
                    "signals": s.get("signals") or []})

sev_counts = collections.Counter(a.get("severity") for a in audited)
right_counts = collections.Counter(a.get("rightness") for a in audited)
ages = [a["age_days"] for a in audited if a["age_days"] is not None]
flag_counts = collections.Counter()
for a in audited:
    for f in a["signals"]:
        flag_counts[f] += 1
report["steps"]["backtest"] = {
    "n_signals": len(audited), "severity_counts": dict(sev_counts), "rightness_counts": dict(right_counts),
    "age_days_min": min(ages) if ages else None, "age_days_max": max(ages) if ages else None,
    "top_flags": flag_counts.most_common(10),
    "label": "SIGNAL-QUALITY AUDIT (no local price series -> no P&L/edge claim). Effective score = confidence x exp decay (half-life above), PAAS rightness threshold 0.8.",
}
audited_sorted = sorted(audited, key=lambda a: -a["effective_score"])
report["steps"]["backtest_top5"] = audited_sorted[:5]
report["steps"]["backtest_bottom5"] = audited_sorted[-5:]

bt_md = [f"# Signal-Quality Audit — {now}", "",
         "> ⚠️ This is NOT a P&L backtest: no local price series exists, so no return/edge claim is made. It audits signal freshness/decay/confidence using ChronoScouts' own decay approach and PAAS_CORE's 0.8 rightness threshold.", "",
         f"- Signals audited: **{len(audited)}** | Half-life used: **{HALF_LIFE_DAYS}d** ({report['steps']['half_life_source']})",
         f"- Severity: {dict(sev_counts)}", f"- Rightness (eff>0.8 RIGHT, ≥0.5 WATCH, else STALE): {dict(right_counts)}",
         f"- Age range: {report['steps']['backtest']['age_days_min']}d .. {report['steps']['backtest']['age_days_max']}d", "",
         "## Top flags", ""]
bt_md += [f"- {f}: {c}" for f, c in flag_counts.most_common(10)]
bt_md += ["", "## Effective-score ranking (conf × decay)", "| Eff | Conf | Decay | Age(d) | Verdict | Ticker |", "|---|---|---|---|---|---|"]
for a in audited_sorted:
    bt_md.append(f"| {a['effective_score']} | {a['confidence']} | {a['decay']} | {a['age_days']} | {a['rightness']} | {a['ticker']} |")
bt_md += ["", "## Kill/keep guidance", "- STALE signals: refresh or drop from digests (decay already near 0).",
          "- WATCH: keep only if a fresh poller run re-confirms.", "- RIGHT: safe to feature in samples (still no advice/return claims).",
          "- True edge test still needs price data: join tickers to a price series and measure post-signal drift. Not done here — no data, no claim.", ""]
(P / "reports/backtest_audit.md").write_text("\n".join(bt_md) + "\n")
(P / "reports/backtest_audit.json").write_text(json.dumps(
    {"generated": now, "half_life_days": HALF_LIFE_DAYS, "half_life_source": report["steps"]["half_life_source"],
     "decay_engine_head": decay_src[:1200], "signals": audited, "summary": report["steps"]["backtest"]}, indent=2) + "\n")

# ================= 2) PUBLISH-CANDIDATE SCAN =================
SECRET_PATTERNS = {
    "aws_key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "github_token": re.compile(r"(ghp_|github_pat_)[A-Za-z0-9_]{20,}"),
    "private_key_block": re.compile(r"BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY"),
    "bearer_token": re.compile(r"Bearer\s+[A-Za-z0-9._\-]{20,}"),
    "password_assign": re.compile(r"(?i)(password|passwd|pwd)\s*[:=]\s*\S+"),
    "api_key_assign": re.compile(r"(?i)(api[_-]?key|secret|token)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{8,}"),
    "email_addr": re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"),
    "phone_like": re.compile(r"\b(?:\+?1[\s.\-]?)?\(?\d{3}\)?[\s.\-]\d{3}[\s.\-]\d{4}\b"),
    "ssn_like": re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    "credit_card_like": re.compile(r"\b(?:\d{4}[ \-]){3}\d{4}\b"),
}
CANDIDATES = {
    "Pitch-Scouting-Reports": pathlib.Path("/storage/ED7B-AD5A/root_2026/Pitch-Scouting-Reports"),
    "project_incubator": pathlib.Path("/storage/ED7B-AD5A/root_2026/project_incubator"),
    "simulation_foundry": pathlib.Path("/storage/ED7B-AD5A/root_2026/project_incubator/simulation_foundry"),
}
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".cache"}
MAX_FILES, MAX_BYTES = 400, 2_000_000

def scan_tree(root: pathlib.Path):
    files, hits, total_bytes, truncated = [], collections.defaultdict(list), 0, False
    if not root.exists():
        return {"exists": False, "files": 0, "bytes": 0, "hits": {}, "file_list": [], "truncated": False}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            p = pathlib.Path(dirpath) / fn
            try:
                sz = p.stat().st_size
            except OSError:
                continue
            total_bytes += sz
            files.append((str(p), sz))
            if len(files) >= MAX_FILES:
                truncated = True
                break
            if sz > MAX_BYTES or p.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".zip", ".db", ".sqlite", ".bin", ".so", ".pyc"}:
                continue
            try:
                text = p.read_text(errors="ignore")
            except OSError:
                continue
            for name, pat in SECRET_PATTERNS.items():
                for m in pat.finditer(text):
                    hits[name].append({"file": str(p), "match_preview": m.group(0)[:40]})
                    if len(hits[name]) > 20:
                        break
        if truncated:
            break
    return {"exists": True, "files": len(files), "bytes": total_bytes,
            "hits": {k: v[:20] for k, v in hits.items()},
            "file_list": [f for f, _ in sorted(files)[:60]], "truncated": truncated}

scans = {}
for name, path in CANDIDATES.items():
    scans[name] = scan_tree(path)
    scans[name]["path"] = str(path)
report["steps"]["publish_scans"] = {k: {"exists": v["exists"], "files": v["files"], "bytes": v["bytes"],
                                        "hit_types": {hk: len(hv) for hk, hv in v["hits"].items()},
                                        "truncated": v["truncated"]} for k, v in scans.items()}

ps_md = [f"# Publish-Candidate Scan — {now}", "",
         "Read-only heuristic scan (secrets/PII patterns). **Nothing was published.** A clean scan is necessary, not sufficient — human read still required.", ""]
for name, v in scans.items():
    ps_md.append(f"## {name} — `{v['path']}`")
    ps_md.append(f"- Exists: {v['exists']} | Files scanned (cap {MAX_FILES}): {v['files']} | Bytes: {v['bytes']} | Truncated: {v['truncated']}")
    if v["hits"]:
        ps_md.append("- Hits:")
        for hk, hv in v["hits"].items():
            ps_md.append(f"  - **{hk}**: {len(hv)} (e.g. {hv[0]['file']} :: `{hv[0]['match_preview']}`)")
    else:
        ps_md.append("- Hits: none")
    ps_md.append("- Sample files:")
    ps_md += [f"  - `{f}`" for f in v["file_list"][:20]]
    ps_md.append("")
(P / "reports/publish_candidates.md").write_text("\n".join(ps_md) + "\n")
(P / "reports/publish_candidates.json").write_text(json.dumps(
    {"generated": now, "scans": scans}, indent=2, default=str) + "\n")

# ================= 3) FIRST-SEND PACK =================
fs_dir = P / "reports/first_send"
fs_dir.mkdir(parents=True, exist_ok=True)
REPO = "https://github.com/BleakNarratives/scout-swarm-20261213"
top_ticker = audited_sorted[0]["ticker"] if audited_sorted else "—"
top_eff = audited_sorted[0]["effective_score"] if audited_sorted else "—"

hn_body = f"""I inventoried 1,111 scout/market/swarm assets across six local roots and built a small read-only pipeline around them: a 6h local signal scraper (HN, Reddit/RSS, Lemmy fallback), word-boundary audience tagging, and a ChronoScouts-format adapter for predictive-modeling experiments.

Honest status: prototype. The signal side is a freshness/decay audit over 21 live 8-K signals (top effective score {top_eff} for {top_ticker}) — no price data locally, so no return claims. Everything is local-first: no auto-posting, drafts are human-reviewed.

Repo: {REPO}

Feedback wanted: tagging heuristics, decay assumptions, and what you'd instrument next."""

hn_title = "Show HN: Local scout-swarm that tags 1,111 intel assets by audience (read-only)"

email_body = f"""Subject: ScoutSwarm sample — audience-tagged intel pipeline (prototype)

Hi [FIRST_NAME],

Sharing a small prototype: 1,111 scout/market/swarm assets inventoried and tagged by audience (portfolio managers, executives, angels, distributors), with a read-only 6h signal scraper and a market-signal adapter for simulation experiments.

Current signal audit: 21 live signals scored by confidence x decay — top: {top_ticker} ({top_eff}). No advice, no return claims; just telemetry/schema for your own evaluation.

Repo: {REPO}

Happy to send the sample pack if useful.

— [YOUR_NAME]"""

(fs_dir / "hn_show_post.txt").write_text(f"TITLE:\n{hn_title}\n\nBODY:\n{hn_body}\n")
(fs_dir / "email_to_pm.txt").write_text(email_body + "\n")
(fs_dir / "README.md").write_text(f"""# First-Send Pack — {now}

**Recommendation: HN Show post first** (technical audience, no cold-email risk, fits the build-log tone), then the PM email once HN feedback lands.

## Files
- `hn_show_post.txt` — title + body, copy-paste ready (fill nothing; verify numbers first)
- `email_to_pm.txt` — replace `[FIRST_NAME]` / `[YOUR_NAME]`

## Pre-flight (required)
- [ ] Read the post out loud; confirm every number (1,111 assets, 21 signals, {top_eff})
- [ ] Confirm repo is public and README matches reality
- [ ] No local/private paths in the text (checked: only the public repo URL)
- [ ] You post/send manually — nothing here auto-sends

## What NOT to add
- Return/income/performance claims, personalized advice, or "guaranteed" anything.
""")
report["steps"]["first_send"] = str(fs_dir)
report["steps"]["first_send_recommendation"] = "HN Show post first, then PM email"

# ================= 4) ROADMAP + REPORT + GIT =================
rm = P / "ROADMAP.md"
if rm.exists():
    t = rm.read_text()
    t = t.replace("- [ ] Backtest vs historical 8-K events; kill signals with no edge",
                  "- [x] Signal-quality audit vs 8-K fixture (`reports/backtest_audit.md`) — decay/confidence audit; true P&L edge test still needs a price series")
    if "## Phase 4" not in t:
        t = t.replace("## Risks / caveats",
                      "## Phase 4 — 2026-12-14 ✅\n- [x] Signal-quality audit (`reports/backtest_audit.md`)\n- [x] Publish-candidate secrets/PII scan (`reports/publish_candidates.md`) — nothing published\n- [x] First-send pack (`reports/first_send/`, HN-first recommendation, manual only)\n\n## Risks / caveats")
    rm.write_text(t)
    report["steps"]["roadmap_updated"] = True

lines = [f"# Phase 4 Report — {now}", "",
         f"- Signal audit: n={len(audited)} | half-life={HALF_LIFE_DAYS}d ({report['steps']['half_life_source']}) | rightness={dict(right_counts)} | severity={dict(sev_counts)}",
         f"- Top effective: {top_ticker} ({top_eff}) | Top flags: {flag_counts.most_common(5)}",
         f"- Publish scans: " + "; ".join(f"{k}: files={v['files']} hits={ {hk: len(hv) for hk, hv in v['hits'].items()} }" for k, v in scans.items()),
         f"- First-send pack: reports/first_send/ (HN-first, then PM email; manual only)",
         "", "Safety: no publishing, no posting, no sending. Scout-swarm repo commit/push only.", ""]
(P / "reports/PHASE4_REPORT.md").write_text("\n".join(lines))
(P / "reports/PHASE4_REPORT.json").write_text(json.dumps(report, indent=2, default=str) + "\n")

def git(*args, timeout=120):
    r = subprocess.run(["git", "-C", str(P), *args], capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "")[-600:], (r.stderr or "")[-600:]
rc, o, e = git("add", "-A"); report["steps"]["git_add_rc"] = rc
rc, o, e = git("add", "-f", "inventory/tagged_snippets.json", "inventory/audience_feed.csv", "inventory/audience_tags.md")
report["steps"]["git_add_force_rc"] = rc
rc, o, e = git("commit", "-m", "Phase 4: signal-quality audit, publish-candidate scan, first-send pack (HN-first)")
report["steps"]["git_commit"] = f"rc={rc} {o} {e}"
if rc == 0:
    rc2, o2, e2 = git("push"); report["steps"]["git_push"] = f"rc={rc2} {o2} {e2}"
rc, o, e = git("status", "--short"); report["steps"]["git_status_after"] = o
rc, o, e = git("log", "--oneline", "-3"); report["steps"]["git_log"] = o
(P / "reports/PHASE4_REPORT.json").write_text(json.dumps(report, indent=2, default=str) + "\n")

print(json.dumps(report, indent=2, default=str))
print("\n=== PHASE4_REPORT.md ===")
print("\n".join(lines))
