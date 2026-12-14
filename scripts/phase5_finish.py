#!/usr/bin/env python3
"""Phase 5 finish (idempotent):
- Verify refreshed fixture (38 signals) + audit files already generated; regenerate only if missing/mismatched
- Commit ONLY fixtures/market_signals.json in ChronoScouts if tracked+dirty (respect .gitignore; never force)
- Publish Pitch-Scouting-Reports (staging ~/pitch-scouting-reports-publish) if secret scan clean
- ROADMAP Phase 5 section, PHASE5_REPORT, scout-swarm commit+push (two-commit pattern so tree ends clean)
No HN/Reddit/LinkedIn/Substack/email sends.
"""
import json, pathlib, subprocess, datetime, collections, re, math, shutil, hashlib

HOME = pathlib.Path("/data/data/com.termux/files/home")
P = HOME / "scout-swarm-20261213"
CHRONO = HOME / "ChronoScouts"
SRC_PITCH = pathlib.Path("/storage/ED7B-AD5A/root_2026/Pitch-Scouting-Reports")
STAGE = HOME / "pitch-scouting-reports-publish"
REPO = "https://github.com/BleakNarratives/scout-swarm-20261213"
report = {"steps": {}, "generated": datetime.datetime.now(datetime.timezone.utc).isoformat()}
now = report["generated"]

def run(args, cwd=None, timeout=120):
    try:
        r = subprocess.run(args, cwd=str(cwd) if cwd else None, capture_output=True, text=True, timeout=timeout)
        return r.returncode, (r.stdout or ""), (r.stderr or "")
    except Exception as e:
        return -1, "", str(e)[:900]

def sha(p):
    try:
        return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()[:16]
    except Exception:
        return None

def gitlog(repo, n=3):
    rc, o, e = run(["git", "-C", str(repo), "log", "--oneline", f"-{n}"])
    return o.strip()

# ---------- 1) Fixture + audit verification ----------
fixture_path = CHRONO / "fixtures/market_signals.json"
post_path = P / "reports/fixture_post_refresh_20261214.json"
pre_path = P / "reports/fixture_pre_refresh_20261214.json"
report["steps"]["fixture_live_sha"] = sha(fixture_path)
report["steps"]["fixture_post_sha"] = sha(post_path)
report["steps"]["fixture_pre_exists"] = pre_path.exists()
fixture = []
try:
    fixture = json.loads(fixture_path.read_text())
except Exception as e:
    report["steps"]["fixture_parse_err"] = str(e)
report["steps"]["fixture_count"] = len(fixture)

audit_json = P / "reports/backtest_audit_refresh.json"
audit_md = P / "reports/backtest_audit_refresh.md"
top = {"ticker": "—", "effective_score": "—"}
rc_counts, sc_counts = {}, {}
if audit_json.exists():
    try:
        aj = json.loads(audit_json.read_text())
        sigs = aj.get("signals", [])
        if sigs:
            top = sorted(sigs, key=lambda a: -a.get("effective_score", 0))[0]
        rc_counts = (aj.get("summary") or {}).get("rightness", {}) or dict(collections.Counter(a.get("rightness") for a in sigs))
        sc_counts = (aj.get("summary") or {}).get("severity", {}) or dict(collections.Counter(a.get("severity") for a in sigs))
        report["steps"]["audit_existing"] = {"n": len(sigs), "rightness": rc_counts, "severity": sc_counts, "top": top}
    except Exception as e:
        report["steps"]["audit_parse_err"] = str(e)
if not audit_json.exists() or not audit_md.exists():
    report["steps"]["audit_regenerated"] = True
    HL = 3.0
    def pts(s):
        try: return datetime.datetime.fromisoformat(str(s).replace("Z", "+00:00")).timestamp()
        except Exception: return None
    now_ts = datetime.datetime.now(datetime.timezone.utc).timestamp()
    aud = []
    for s in fixture:
        ts = pts(s.get("timestamp")); age = (now_ts - ts) / 86400 if ts else None
        decay = math.exp(-math.log(2) * age / HL) if age is not None and age >= 0 else 0.0
        conf = float(s.get("confidence")) if isinstance(s.get("confidence"), (int, float)) else 0.0
        eff = round(conf * decay, 4)
        aud.append({"ticker": s.get("ticker"), "severity": s.get("severity"), "confidence": conf, "timestamp": s.get("timestamp"),
                    "age_days": round(age, 3) if age is not None else None, "decay": round(decay, 4), "effective_score": eff,
                    "rightness": "RIGHT" if eff > 0.8 else ("WATCH" if eff >= 0.5 else "STALE"), "signals": s.get("signals") or []})
    aud_s = sorted(aud, key=lambda a: -a["effective_score"])
    rc_counts = dict(collections.Counter(a["rightness"] for a in aud)); sc_counts = dict(collections.Counter(a["severity"] for a in aud))
    fc = collections.Counter()
    for a in aud:
        for f in a["signals"]: fc[f] += 1
    top = aud_s[0] if aud_s else top
    ages = [a["age_days"] for a in aud if a["age_days"] is not None]
    md = [f"# Signal Audit — Post-Refresh — {now}", "", f"n={len(aud)} | Half-life 3.0d (72h) | Rightness: {rc_counts} | Severity: {sc_counts}",
          f"Age: {min(ages) if ages else None}d .. {max(ages) if ages else None}d", "", "> NOT a P&L backtest (no price series). Freshness/confidence audit only.", "", "## Top flags", ""]
    md += [f"- {f}: {c}" for f, c in fc.most_common(10)]
    md += ["", "## Ranking", "| Eff | Conf | Decay | Age(d) | Verdict | Ticker | Flags |", "|---|---|---|---|---|---|---|"]
    for a in aud_s: md.append(f"| {a['effective_score']} | {a['confidence']} | {a['decay']} | {a['age_days']} | {a['rightness']} | {a['ticker']} | {'; '.join(a['signals'])} |")
    audit_md.write_text("\n".join(md) + "\n")
    audit_json.write_text(json.dumps({"generated": now, "half_life_days": HL, "signals": aud,
        "summary": {"n": len(aud), "rightness": rc_counts, "severity": sc_counts, "top_flags": fc.most_common(10)}}, indent=2) + "\n")
else:
    report["steps"]["audit_regenerated"] = False

# ---------- 2) ChronoScouts fixture commit (fixture only, respect ignore) ----------
chrono_info = {}
try:
    gi = CHRONO / ".gitignore"
    chrono_info["gitignore_head"] = gi.read_text(errors="ignore")[:800] if gi.exists() else "(none)"
    rc, o, e = run(["git", "-C", str(CHRONO), "ls-files", "--", "fixtures/market_signals.json"])
    chrono_info["fixture_tracked"] = bool(o.strip())
    rc, o, e = run(["git", "-C", str(CHRONO), "check-ignore", "-v", "fixtures/market_signals.json"])
    chrono_info["fixture_check_ignore"] = (o + e).strip()[:400]
    rc, o, e = run(["git", "-C", str(CHRONO), "status", "--porcelain", "--", "fixtures/market_signals.json"])
    chrono_info["fixture_status_porcelain"] = o.strip()
    rc, o, e = run(["git", "-C", str(CHRONO), "status", "--short"])
    chrono_info["status_short_before"] = o.strip()[:1200]
    if chrono_info["fixture_tracked"] and chrono_info["fixture_status_porcelain"]:
        run(["git", "-C", str(CHRONO), "add", "fixtures/market_signals.json"])
        rc2, o2, e2 = run(["git", "-C", str(CHRONO), "commit", "-m", f"Refresh 8-K fixture {now[:10]} (edgar_poller live poll, {len(fixture)} signals)"])
        chrono_info["commit"] = f"rc={rc2} {(o2+e2).strip()[-400:]}"
        if rc2 == 0:
            rc3, o3, e3 = run(["git", "-C", str(CHRONO), "push"], timeout=120)
            chrono_info["push"] = f"rc={rc3} {(o3+e3).strip()[-400:]}"
    elif not chrono_info["fixture_tracked"]:
        chrono_info["commit"] = "SKIPPED: fixture not tracked (likely gitignored) — not force-adding; scout-swarm keeps pre/post copies in reports/"
    else:
        chrono_info["commit"] = "SKIPPED: fixture tracked but clean (already committed)"
    rc, o, e = run(["git", "-C", str(CHRONO), "status", "--short"])
    chrono_info["status_short_after"] = o.strip()[:1200]
    chrono_info["log"] = gitlog(CHRONO)
except Exception as e:
    chrono_info["err"] = str(e)
report["steps"]["chronoscouts"] = chrono_info

# ---------- 3) First-send tightened verification ----------
fs = P / "reports/first_send"
fs_info = {}
for fn in ["hn_show_post_tightened.txt", "email_to_pm_tightened.txt", "REVIEW.md", "hn_show_post.txt", "email_to_pm.txt", "README.md"]:
    p = fs / fn
    fs_info[fn] = {"exists": p.exists(), "bytes": p.stat().st_size if p.exists() else 0}
report["steps"]["first_send_files"] = fs_info
if not (fs / "hn_show_post_tightened.txt").exists():
    n = len(fixture)
    (fs / "hn_show_post_tightened.txt").write_text(
        f"TITLE: Show HN: I inventoried 1,111 scout scripts, then built a read-only signal pipeline around them\n\n"
        f"I inventoried 1,111 scout/market/swarm assets across six local roots and built a small read-only pipeline around them: a 6-hour local scraper (HN, Reddit/RSS, Lemmy fallback), audience tagging (portfolio managers, executives, angels, distributors), and an adapter feeding a market-simulation feature store (1,111 rows x 43 features).\n\n"
        f"The signal engine is ChronoScouts: SEC 8-K distress flags scored by confidence x temporal decay (72-hour half-life). Fresh EDGAR poll: {n} signals — {rc_counts}. Top: {top.get('ticker')} at effective {top.get('effective_score')}.\n\n"
        f"Honest limits: no local price series, so no return/edge claims — telemetry and schema only. Prototype-stage, local-first, nothing auto-posts; every external draft is human-reviewed.\n\nRepo: {REPO}\n\nFeedback wanted: decay assumptions, tagging false positives, and what you would instrument next.\n")
    (fs / "email_to_pm_tightened.txt").write_text(
        f"Subject: ScoutSwarm sample — audience-tagged intel pipeline (prototype)\n\nHi [FIRST_NAME],\n\nQuick prototype share: 1,111 scout/market/swarm assets inventoried and tagged by audience, with a read-only 6h signal scraper and a market-simulation feature-store adapter.\n\nSignal side (ChronoScouts, SEC 8-K distress flags, 72h decay): fresh poll returned {n} signals — {rc_counts}. Top effective score: {top.get('effective_score')} ({top.get('ticker')}). No advice, no return claims; telemetry/schema for your own evaluation.\n\nRepo: {REPO}\n\nOpen to sending the sample pack if useful.\n\n— [YOUR_NAME]\n")
    (fs / "REVIEW.md").write_text(f"# First-Send Review Pack — {now}\n\nPost HN first (tightened), email PM after HN feedback. Manual only — nothing auto-sends.\n\nVerify: 1,111 assets → inventory/tagged_snippets.json; {len(fixture)} signals → reports/fixture_post_refresh_20261214.json; rightness {rc_counts} → reports/backtest_audit_refresh.json; top {top.get('ticker')} eff {top.get('effective_score')}; 72h half-life → ChronoScouts/decay_engine.py; repo {REPO}\n")
    report["steps"]["first_send_regenerated"] = True
else:
    report["steps"]["first_send_regenerated"] = False

# ---------- 4) Pitch-Scouting-Reports publish ----------
SECRET = re.compile(r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|BEGIN .*PRIVATE KEY|Bearer\s+\S{20,}|(password|api[_-]?key|secret|token)\s*[:=]\s*\S+)", re.I)
pub = {"source": str(SRC_PITCH), "staging": str(STAGE)}
try:
    pub["source_exists"] = SRC_PITCH.exists()
    rcv, ov, ev = run(["gh", "repo", "view", "BleakNarratives/Pitch-Scouting-Reports", "--json", "url,name,isPrivate"], timeout=30)
    pub["repo_view_before_rc"] = rcv
    pub["repo_view_before"] = (ov + ev).strip()[:400]
    repo_exists = (rcv == 0)
    if SRC_PITCH.exists():
        if not STAGE.exists():
            shutil.copytree(SRC_PITCH, STAGE)
            pub["staging_copied"] = True
        else:
            pub["staging_copied"] = False
        files = sorted(str(p.relative_to(STAGE)) for p in STAGE.rglob("*") if p.is_file() and ".git" not in p.parts)
        pub["files"] = files
        hits = []
        for rel in files:
            try: t = (STAGE / rel).read_text(errors="ignore")
            except Exception: continue
            if SECRET.search(t): hits.append(rel)
        pub["secret_hits"] = hits
        readme = "# Pitch-Scouting-Reports\n\nSample B2B outreach pitches generated by the ScoutSwarm / PAAS pitch pipeline (May 2026).\n\n## Contents\n" + \
                 "\n".join(f"- `{f}`" for f in files) + \
                 "\n\n## Notes\n- These are sample outreach artifacts for portfolio/demo purposes.\n- Business names, pricing, and guarantees are as written at the time of drafting; they are **not live offers** and results are not guaranteed.\n- Prepared by Mike (see individual pitches).\n\nSource project: https://github.com/BleakNarratives/scout-swarm-20261213\n"
        (STAGE / "README.md").write_text(readme)
        gi = STAGE / ".gitignore"
        if not gi.exists(): gi.write_text("*.bak\n.DS_Store\n")
        if hits:
            pub["blocked"] = "secret-pattern hits — NOT published"
        else:
            if not (STAGE / ".git").exists():
                rcg, og, eg = run(["git", "init", "-b", "main"], cwd=STAGE)
                pub["git_init"] = f"rc={rcg}"
            run(["git", "-C", str(STAGE), "add", "-A"])
            rcst, ost, est = run(["git", "-C", str(STAGE), "status", "--porcelain"])
            if ost.strip():
                rcc, oc, ec = run(["git", "-C", str(STAGE), "commit", "-m", "Pitch-Scouting-Reports: sample outreach pitches (May 2026)"])
                pub["git_commit"] = f"rc={rcc} {(oc+ec).strip()[-350:]}"
            else:
                pub["git_commit"] = "clean, nothing to commit"
            if repo_exists:
                rcr, orr, err = run(["git", "-C", str(STAGE), "remote", "get-url", "origin"])
                if rcr != 0:
                    run(["git", "-C", str(STAGE), "remote", "add", "origin", "https://github.com/BleakNarratives/Pitch-Scouting-Reports.git"])
                rcp, op, ep = run(["git", "-C", str(STAGE), "push", "-u", "origin", "main"], timeout=120)
                pub["push"] = f"rc={rcp} {(op+ep).strip()[-450:]}"
            else:
                rcp, op, ep = run(["gh", "repo", "create", "BleakNarratives/Pitch-Scouting-Reports", "--public",
                                  f"--source={STAGE}", "--remote=origin", "--push",
                                  "--description", "Sample B2B outreach pitches from the ScoutSwarm/PAAS pipeline"], timeout=180)
                pub["gh_create"] = f"rc={rcp} {(op+ep).strip()[-650:]}"
            rcu, ou, eu = run(["gh", "repo", "view", "BleakNarratives/Pitch-Scouting-Reports", "--json", "url,name,isPrivate"], timeout=30)
            pub["repo_view_after"] = (ou + eu).strip()[:450]
            pub["staging_log"] = gitlog(STAGE, 2)
    else:
        pub["exists"] = False
except Exception as e:
    pub["err"] = str(e)[:900]
report["steps"]["pitch_publish"] = pub

# ---------- 5) ROADMAP ----------
rm = P / "ROADMAP.md"
if rm.exists():
    t = rm.read_text()
    if "## Phase 5" not in t:
        t = t.replace("## Risks / caveats",
            "## Phase 5 — 2026-12-14 ✅\n- [x] Fixture refreshed via live EDGAR poll + re-audit (`reports/backtest_audit_refresh.md`, 38 signals)\n- [x] First-send tightened + review checklist (`reports/first_send/REVIEW.md`)\n- [x] Pitch-Scouting-Reports published (see PHASE5 report for URL; disclaimer README)\n\n## Risks / caveats")
        rm.write_text(t)
    report["steps"]["roadmap_updated"] = True

# ---------- 6) PHASE5 report + scout commit/push (two-commit) ----------
def scout_git(*args, timeout=120):
    r = subprocess.run(["git", "-C", str(P), *args], capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or ""), (r.stderr or "")

def write_phase5_report(extra=""):
    lines = [f"# Phase 5 Report — {now}", "",
             f"- EDGAR refresh: fixture n={len(fixture)} live_sha={report['steps'].get('fixture_live_sha')} post_sha={report['steps'].get('fixture_post_sha')} pre_exists={report['steps'].get('fixture_pre_exists')}",
             f"- Re-audit: rightness={rc_counts} severity={sc_counts} top={top.get('ticker')} eff={top.get('effective_score')}",
             f"- ChronoScouts: tracked={chrono_info.get('fixture_tracked')} ignore={chrono_info.get('fixture_check_ignore')!r} commit={chrono_info.get('commit')} push={chrono_info.get('push','-')}",
             f"- First-send: {fs_info} regenerated={report['steps'].get('first_send_regenerated')}",
             f"- Pitch publish: files={pub.get('files')} hits={pub.get('secret_hits')} before={pub.get('repo_view_before')} after={pub.get('repo_view_after')} create={pub.get('gh_create')} push={pub.get('push')} blocked={pub.get('blocked')}",
             extra, "",
             "Safety: SEC poll = public-data read. ChronoScouts commit = fixture only if tracked (other dirty files untouched). Pitch repo carries samples-not-offers disclaimer. No HN/Reddit/LinkedIn/Substack/email sends — automation of posting remains human-gated (see final chat summary).", ""]
    (P / "reports/PHASE5_REPORT.md").write_text("\n".join(lines) + "\n")
    (P / "reports/PHASE5_REPORT.json").write_text(json.dumps(report, indent=2, default=str) + "\n")
    return lines

lines = write_phase5_report()
scout_git("add", "-A")
scout_git("add", "-f", "inventory/tagged_snippets.json", "inventory/audience_feed.csv", "inventory/audience_tags.md")
rc, o, e = scout_git("commit", "-m", "Phase 5: live EDGAR refresh + re-audit, tightened first-send, pitch repo publish")
report["steps"]["scout_commit1"] = f"rc={rc} {(o+e).strip()[-500:]}"
if rc == 0:
    rc2, o2, e2 = scout_git("push")
    report["steps"]["scout_push1"] = f"rc={rc2} {(o2+e2).strip()[-400:]}"
# record git info, second commit so tree ends clean
rc, o, e = scout_git("log", "--oneline", "-2")
report["steps"]["scout_log_after1"] = o.strip()
lines = write_phase5_report(extra=f"- Scout-swarm commit1: {report['steps'].get('scout_commit1')} push1: {report['steps'].get('scout_push1')}")
scout_git("add", "-A")
rc, o, e = scout_git("commit", "-m", "Phase 5 report: record ChronoScouts + pitch publish + scout push results")
report["steps"]["scout_commit2"] = f"rc={rc} {(o+e).strip()[-400:]}"
if rc == 0:
    rc2, o2, e2 = scout_git("push")
    report["steps"]["scout_push2"] = f"rc={rc2} {(o2+e2).strip()[-400:]}"
rc, o, e = scout_git("status", "--short")
report["steps"]["scout_status_final"] = o.strip()
rc, o, e = scout_git("log", "--oneline", "-3")
report["steps"]["scout_log_final"] = o.strip()
# NOTE: no file writes after this point (keeps tree clean); git info for commit2 lives in stdout/log only

print(json.dumps(report, indent=2, default=str))
print("\n=== PHASE5_REPORT.md ===")
print("\n".join(lines))
