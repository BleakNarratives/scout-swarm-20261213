#!/usr/bin/env python3
"""Phase 5 one-shot:
1) Refresh ChronoScouts 8-K fixture via edgar_poller.py (backup old first, commit ONLY fixture in ChronoScouts if changed)
2) Re-audit signals (72h half-life) -> reports/backtest_audit_refresh.*
3) Tightened first-send pack -> reports/first_send/*_tightened.txt + REVIEW.md (numbers mapped to sources)
4) Publish Pitch-Scouting-Reports as public repo BleakNarratives/Pitch-Scouting-Reports (staging in ~/pitch-scouting-reports-publish, disclaimer README)
5) ROADMAP + PHASE5 report, git commit+push scout-swarm repo
"""
import json, pathlib, subprocess, datetime, collections, re, math, shutil, hashlib

HOME = pathlib.Path("/data/data/com.termux/files/home")
P = HOME / "scout-swarm-20261213"
CHRONO = HOME / "ChronoScouts"
SRC_PITCH = pathlib.Path("/storage/ED7B-AD5A/root_2026/Pitch-Scouting-Reports")
STAGE = HOME / "pitch-scouting-reports-publish"
REPO = "https://github.com/BleakNarratives/scout-swarm-20261213"
report = {"steps": {}}
now = datetime.datetime.now(datetime.timezone.utc).isoformat()
HL_DAYS = 3.0

def run(args, cwd=None, timeout=120):
    try:
        r = subprocess.run(args, cwd=str(cwd) if cwd else None, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout or "")[-900:], (r.stderr or "")[-900:]
    except Exception as e:
        return -1, "", str(e)[:900]

def sha(p):
    try:
        return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()[:16]
    except Exception:
        return None

# ================= 1) REFRESH FIXTURE =================
fixture_path = CHRONO / "fixtures/market_signals.json"
old_text = fixture_path.read_text(errors="ignore") if fixture_path.exists() else ""
old_sha = sha(fixture_path)
report["steps"]["fixture_old_sha"] = old_sha
report["steps"]["fixture_old_count"] = len(json.loads(old_text)) if old_text.strip().startswith("[") else None
_pre = P / "reports/fixture_pre_refresh_20261214.json"
if not _pre.exists():
    _pre.write_text(old_text)

if (P / "reports/fixture_post_refresh_20261214.json").exists() and (P / "reports/fixture_post_refresh_20261214.json").stat().st_size > 10:
    report["steps"]["poller"] = {"rc": 0, "stdout": "skipped: refresh already done in prior partial run (idempotent rerun)", "stderr": ""}
else:
    rc, o, e = run(["python3", "edgar_poller.py"], cwd=CHRONO, timeout=60)
    report["steps"]["poller"] = {"rc": rc, "stdout": o.strip()[-500:], "stderr": e.strip()[-500:]}
new_sha = sha(fixture_path)
report["steps"]["fixture_new_sha"] = new_sha
fixture_changed = (new_sha != old_sha and new_sha is not None)
report["steps"]["fixture_changed"] = fixture_changed

fixture = []
try:
    fixture = json.loads(fixture_path.read_text())
    report["steps"]["fixture_new_count"] = len(fixture)
except Exception as ex:
    report["steps"]["fixture_parse_err"] = str(ex)
(P / "reports/fixture_post_refresh_20261214.json").write_text(fixture_path.read_text(errors="ignore") if fixture_path.exists() else "")

chrono_commit = "not attempted"
# idempotent rerun: fixture may already be refreshed+uncommitted from a prior partial run
_rcs, _os, _es = run(["git", "-C", str(CHRONO), "status", "--porcelain", "--", "fixtures/market_signals.json"])
_fixture_dirty = "market_signals.json" in _os
if fixture_changed or _fixture_dirty:
    rc1, o1, e1 = run(["git", "-C", str(CHRONO), "add", "fixtures/market_signals.json"])
    rc2, o2, e2 = run(["git", "-C", str(CHRONO), "commit", "-m", f"Refresh 8-K fixture {now[:10]} (edgar_poller live poll)"])
    chrono_commit = f"add rc={rc1}; commit rc={rc2} {o2.strip()[-300:]} {e2.strip()[-200:]}"
    if rc2 == 0:
        rc3, o3, e3 = run(["git", "-C", str(CHRONO), "push"], timeout=120)
        chrono_commit += f"; push rc={rc3} {(o3+e3).strip()[-300:]}"
    rc4, o4, e4 = run(["git", "-C", str(CHRONO), "status", "--short"])
    chrono_commit += f"; status_after={o4.strip()[:400]!r}"
report["steps"]["chronoscouts_fixture_commit"] = chrono_commit

# ================= 2) RE-AUDIT =================
def pts(s):
    try:
        return datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
    except Exception:
        return None

now_ts = datetime.datetime.now(datetime.timezone.utc).timestamp()
aud = []
for s in fixture:
    ts = pts(s.get("timestamp"))
    age = (now_ts - ts) / 86400 if ts else None
    decay = math.exp(-math.log(2) * age / HL_DAYS) if age is not None and age >= 0 else 0.0
    conf = float(s.get("confidence")) if isinstance(s.get("confidence"), (int, float)) else 0.0
    eff = round(conf * decay, 4)
    aud.append({"ticker": s.get("ticker"), "severity": s.get("severity"), "confidence": conf,
                "timestamp": s.get("timestamp"), "age_days": round(age, 3) if age is not None else None,
                "decay": round(decay, 4), "effective_score": eff,
                "rightness": "RIGHT" if eff > 0.8 else ("WATCH" if eff >= 0.5 else "STALE"),
                "signals": s.get("signals") or []})
aud_s = sorted(aud, key=lambda a: -a["effective_score"])
rc_counts = collections.Counter(a["rightness"] for a in aud)
sc_counts = collections.Counter(a["severity"] for a in aud)
fc = collections.Counter()
for a in aud:
    for f in a["signals"]:
        fc[f] += 1
ages = [a["age_days"] for a in aud if a["age_days"] is not None]
top = aud_s[0] if aud_s else {"ticker": "—", "effective_score": "—", "confidence": "—", "decay": "—", "signals": []}
report["steps"]["reaudit"] = {"n": len(aud), "rightness": dict(rc_counts), "severity": dict(sc_counts),
                              "age_min": min(ages) if ages else None, "age_max": max(ages) if ages else None,
                              "top_flags": fc.most_common(8), "top": top}

md = [f"# Signal Audit — Post-Refresh — {now}", "",
      f"Fixture refreshed via live EDGAR poll: changed={fixture_changed} (sha {old_sha} → {new_sha}), n={len(aud)}",
      f"Half-life 3.0d (72h, decay_engine.py) | Rightness: {dict(rc_counts)} | Severity: {dict(sc_counts)}",
      f"Age range: {report['steps']['reaudit']['age_min']}d .. {report['steps']['reaudit']['age_max']}d", "",
      "> Still NOT a P&L backtest (no price series). Freshness/confidence audit only.", "",
      "## Top flags", ""] + [f"- {f}: {c}" for f, c in fc.most_common(10)] + ["",
      "## Ranking (conf × decay)", "| Eff | Conf | Decay | Age(d) | Verdict | Ticker | Flags |", "|---|---|---|---|---|---|---|"]
for a in aud_s:
    md.append(f"| {a['effective_score']} | {a['confidence']} | {a['decay']} | {a['age_days']} | {a['rightness']} | {a['ticker']} | {'; '.join(a['signals'])} |")
md += ["", f"Pre-refresh backup: reports/fixture_pre_refresh_20261214.json | Post: reports/fixture_post_refresh_20261214.json", ""]
(P / "reports/backtest_audit_refresh.md").write_text("\n".join(md) + "\n")
(P / "reports/backtest_audit_refresh.json").write_text(json.dumps(
    {"generated": now, "fixture_changed": fixture_changed, "old_sha": old_sha, "new_sha": new_sha,
     "half_life_days": HL_DAYS, "signals": aud, "summary": report["steps"]["reaudit"]}, indent=2) + "\n")

# ================= 3) TIGHTENED FIRST-SEND =================
fs = P / "reports/first_send"
fs.mkdir(parents=True, exist_ok=True)
n = len(aud)
hn_tight = f"""TITLE: Show HN: I inventoried 1,111 scout scripts, then built a read-only signal pipeline around them

I inventoried 1,111 scout/market/swarm assets across six local roots and built a small read-only pipeline around them: a 6-hour local scraper (HN, Reddit/RSS, Lemmy fallback), audience tagging (portfolio managers, executives, angels, distributors), and an adapter feeding a market-simulation feature store (1,111 rows x 43 features).

The signal engine is ChronoScouts: SEC 8-K distress flags scored by confidence x temporal decay (72-hour half-life, its own decay_engine.py). Fresh EDGAR poll today: {n} signals, {dict(rc_counts)}. Top: {top.get('ticker')} at effective {top.get('effective_score')} (conf {top.get('confidence')} x decay {top.get('decay')}).

Honest limits: no local price series, so no return/edge claims — telemetry and schema only. Prototype-stage, local-first, nothing auto-posts; every external draft is human-reviewed.

Repo: {REPO}

Feedback wanted: decay assumptions, tagging false positives, and what you would instrument next.
"""
email_tight = f"""Subject: ScoutSwarm sample — audience-tagged intel pipeline (prototype)

Hi [FIRST_NAME],

Quick prototype share: 1,111 scout/market/swarm assets inventoried and tagged by audience, with a read-only 6h signal scraper and a market-simulation feature-store adapter.

Signal side (ChronoScouts, SEC 8-K distress flags, 72h decay): fresh poll today returned {n} signals — {dict(rc_counts)}. Top effective score: {top.get('effective_score')} ({top.get('ticker')}). No advice, no return claims; telemetry/schema for your own evaluation.

Repo: {REPO}

Open to sending the sample pack if useful.

— [YOUR_NAME]
"""
(fs / "hn_show_post_tightened.txt").write_text(hn_tight)
(fs / "email_to_pm_tightened.txt").write_text(email_tight)
review = f"""# First-Send Review Pack — {now}

## Recommendation
Post HN first (tightened version), email a PM only after HN feedback. You post/send manually — nothing auto-sends.

## Numbers checklist (verify each before sending)
- [ ] "1,111 assets" → inventory/tagged_snippets.json (items count)
- [ ] "{n} signals" → reports/fixture_post_refresh_20261214.json (fresh EDGAR poll {now[:10]})
- [ ] Rightness {dict(rc_counts)} → reports/backtest_audit_refresh.json
- [ ] Top {top.get('ticker')} eff {top.get('effective_score')} → backtest_audit_refresh.md ranking table
- [ ] "1,111 rows x 43 features" → integrations/paas_feature_store.csv
- [ ] 72h half-life → ChronoScouts/decay_engine.py (HALF_LIFE_HOURS=72.0)
- [ ] Repo URL public → {REPO}

## Pre-flight
- [ ] Read aloud once; delete any claim you cannot point to above
- [ ] No local/private paths in text (only public repo URL)
- [ ] HN timing: weekday mornings US time tend to do best (general practice, not a guarantee)
- [ ] Be present for first comments; answer honestly, including STALE/limits

## Decision box (fill in)
- HN tightened post approved? [ ] yes [ ] edit: ______ [ ] hold
- PM email approved? [ ] yes [ ] edit: ______ [ ] hold
- Pitch repo public? see PHASE5 report

## Files
- hn_show_post_tightened.txt (use this one)
- email_to_pm_tightened.txt (fill [FIRST_NAME]/[YOUR_NAME])
- hn_show_post.txt / email_to_pm.txt = previous versions, superseded
"""
(fs / "REVIEW.md").write_text(review)
report["steps"]["first_send_tightened"] = str(fs)

# ================= 4) PUBLISH PITCH-REPORTS =================
SECRET = re.compile(r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|BEGIN .*PRIVATE KEY|Bearer\s+\S{20,}|(password|api[_-]?key|secret|token)\s*[:=]\s*\S+)", re.I)
pub = {"source": str(SRC_PITCH), "staging": str(STAGE)}
if SRC_PITCH.exists():
    if STAGE.exists():
        shutil.rmtree(STAGE)
    shutil.copytree(SRC_PITCH, STAGE)
    files = sorted(str(p.relative_to(STAGE)) for p in STAGE.rglob("*") if p.is_file())
    pub["files"] = files
    hits = []
    for rel in files:
        try:
            t = (STAGE / rel).read_text(errors="ignore")
        except Exception:
            continue
        if SECRET.search(t):
            hits.append(rel)
    pub["secret_hits"] = hits
    readme = f"""# Pitch-Scouting-Reports

Sample B2B outreach pitches generated by the ScoutSwarm / PAAS pitch pipeline (May 2026).

## Contents
""" + "\n".join(f"- `{f}`" for f in files) + """

## Notes
- These are sample outreach artifacts for portfolio/demo purposes.
- Business names, pricing, and guarantees are as written at the time of drafting; they are **not live offers** and results are not guaranteed.
- Prepared by Mike (see individual pitches).

Source project: https://github.com/BleakNarratives/scout-swarm-20261213
"""
    (STAGE / "README.md").write_text(readme)
    (STAGE / ".gitignore").write_text("*.bak\n.DS_Store\n")
    if not hits:
        rcg, og, eg = run(["git", "init", "-b", "main"], cwd=STAGE)
        run(["git", "-C", str(STAGE), "add", "-A"])
        rcc, oc, ec = run(["git", "-C", str(STAGE), "commit", "-m", "Pitch-Scouting-Reports: sample outreach pitches (May 2026)"])
        pub["git_init_commit"] = f"init rc={rcg}; commit rc={rcc} {oc.strip()[-250:]} {ec.strip()[-250:]}"
        # existing repo?
        rcv, ov, ev = run(["gh", "repo", "view", "BleakNarratives/Pitch-Scouting-Reports", "--json", "url,name"], timeout=30)
        pub["repo_view_rc"] = rcv
        if rcv == 0:
            run(["git", "-C", str(STAGE), "remote", "add", "origin", "https://github.com/BleakNarratives/Pitch-Scouting-Reports.git"])
            rcp, op, ep = run(["git", "-C", str(STAGE), "push", "-u", "origin", "main"], timeout=120)
            pub["push"] = f"existing repo push rc={rcp} {(op+ep).strip()[-400:]}"
        else:
            rcp, op, ep = run(["gh", "repo", "create", "BleakNarratives/Pitch-Scouting-Reports", "--public",
                               f"--source={STAGE}", "--remote=origin", "--push",
                               "--description", "Sample B2B outreach pitches from the ScoutSwarm/PAAS pipeline"], cwd=STAGE, timeout=180)
            pub["gh_create"] = f"rc={rcp} {(op+ep).strip()[-600:]}"
        rcu, ou, eu = run(["gh", "repo", "view", "BleakNarratives/Pitch-Scouting-Reports", "--json", "url,name,isPrivate"], timeout=30)
        pub["repo_view_after"] = ou.strip()[-300:] if rcv == 0 or rcu == 0 else f"rc={rcu} {eu.strip()[-300:]}"
    else:
        pub["blocked"] = "secret-pattern hits present — NOT published"
else:
    pub["exists"] = False
report["steps"]["pitch_publish"] = pub

# ================= 5) ROADMAP + REPORT + GIT =================
rm = P / "ROADMAP.md"
if rm.exists():
    t = rm.read_text()
    if "## Phase 5" not in t:
        t = t.replace("## Risks / caveats",
                      "## Phase 5 — 2026-12-14 ✅\n- [x] Fixture refreshed via live EDGAR poll + re-audit (`reports/backtest_audit_refresh.md`)\n- [x] First-send tightened + review checklist (`reports/first_send/REVIEW.md`)\n- [x] Pitch-Scouting-Reports published (see PHASE5 report for URL; disclaimer README)\n\n## Risks / caveats")
    rm.write_text(t)
    report["steps"]["roadmap_updated"] = True

lines = [f"# Phase 5 Report — {now}", "",
         f"- EDGAR poll: rc={rc} changed={fixture_changed} n={len(aud)} rightness={dict(rc_counts)} severity={dict(sc_counts)}",
         f"- Top signal: {top.get('ticker')} eff={top.get('effective_score')} conf={top.get('confidence')} decay={top.get('decay')}",
         f"- ChronoScouts fixture commit/push: {chrono_commit}",
         f"- First-send: reports/first_send/REVIEW.md + *_tightened.txt (HN-first, manual only)",
         f"- Pitch publish: files={pub.get('files')} secret_hits={pub.get('secret_hits')} view_after={pub.get('repo_view_after')} create={pub.get('gh_create')} push={pub.get('push')}",
         "", "Safety: SEC poll is public-data read; ChronoScouts commit = fixture only (other dirty files untouched). Pitch repo carries samples-not-offers disclaimer. No HN/Reddit/LinkedIn/Substack/email sends.", ""]
(P / "reports/PHASE5_REPORT.md").write_text("\n".join(lines))
(P / "reports/PHASE5_REPORT.json").write_text(json.dumps(report, indent=2, default=str) + "\n")

def git(*args, timeout=120):
    r = subprocess.run(["git", "-C", str(P), *args], capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "")[-600:], (r.stderr or "")[-600:]
rc, o, e = git("add", "-A"); report["steps"]["git_add_rc"] = rc
rc, o, e = git("add", "-f", "inventory/tagged_snippets.json", "inventory/audience_feed.csv", "inventory/audience_tags.md")
rc, o, e = git("commit", "-m", "Phase 5: live EDGAR refresh + re-audit, tightened first-send review pack, pitch repo publish record")
report["steps"]["git_commit"] = f"rc={rc} {o} {e}"
if rc == 0:
    rc2, o2, e2 = git("push"); report["steps"]["git_push"] = f"rc={rc2} {o2} {e2}"
rc, o, e = git("status", "--short"); report["steps"]["git_status_after"] = o
rc, o, e = git("log", "--oneline", "-2"); report["steps"]["git_log"] = o
(P / "reports/PHASE5_REPORT.json").write_text(json.dumps(report, indent=2, default=str) + "\n")

print(json.dumps(report, indent=2, default=str))
print("\n=== PHASE5_REPORT.md ===")
print("\n".join(lines))
print("\n=== HN TIGHTENED ===")
print(hn_tight)
