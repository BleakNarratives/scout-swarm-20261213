#!/usr/bin/env python3
"""Fix half-life units: decay_engine HALF_LIFE_HOURS=72 -> 3.0 days. Recompute audit + first-send numbers."""
import json, pathlib, subprocess, datetime, collections, math
HOME = pathlib.Path("/data/data/com.termux/files/home")
P = HOME / "scout-swarm-20261213"
CHRONO = HOME / "ChronoScouts"
now = datetime.datetime.now(datetime.timezone.utc).isoformat()
HL_DAYS = 72.0/24.0
fixture = json.loads((CHRONO/"fixtures/market_signals.json").read_text())
def pts(s):
    try: return datetime.datetime.fromisoformat(str(s).replace("Z","+00:00")).timestamp()
    except Exception: return None
now_ts = datetime.datetime.now(datetime.timezone.utc).timestamp()
aud=[]
for s in fixture:
    ts=pts(s.get("timestamp")); age=(now_ts-ts)/86400 if ts else None
    decay=math.exp(-math.log(2)*age/HL_DAYS) if age is not None and age>=0 else 0.0
    conf=float(s.get("confidence")) if isinstance(s.get("confidence"),(int,float)) else 0.0
    eff=round(conf*decay,4)
    aud.append({"ticker":s.get("ticker"),"severity":s.get("severity"),"confidence":conf,"timestamp":s.get("timestamp"),
                "age_days":round(age,2) if age is not None else None,"decay":round(decay,4),"effective_score":eff,
                "rightness":"RIGHT" if eff>0.8 else ("WATCH" if eff>=0.5 else "STALE"),"signals":s.get("signals") or []})
aud_s=sorted(aud,key=lambda a:-a["effective_score"])
rc=collections.Counter(a["rightness"] for a in aud); sc=collections.Counter(a["severity"] for a in aud)
fc=collections.Counter()
for a in aud:
    for f in a["signals"]: fc[f]+=1
ages=[a["age_days"] for a in aud if a["age_days"] is not None]
summary={"n_signals":len(aud),"severity_counts":dict(sc),"rightness_counts":dict(rc),
         "age_days_min":min(ages) if ages else None,"age_days_max":max(ages) if ages else None,
         "top_flags":fc.most_common(10),
         "label":"SIGNAL-QUALITY AUDIT (no local price series -> no P&L/edge claim). Effective = confidence x decay, half-life 72h=3d from decay_engine.py, PAAS threshold 0.8."}
md=[f"# Signal-Quality Audit — {now} (CORRECTED)", "",
    "> ⚠️ CORRECTION: half-life is 72 **hours** = 3 days (decay_engine.py `HALF_LIFE_HOURS=72.0`), not 72 days. Earlier version overstated freshness. This is NOT a P&L backtest: no local price series, no return/edge claim.", "",
    f"- Signals audited: **{len(aud)}** | Half-life: **3.0d (72h)** | Severity: {dict(sc)} | Rightness: {dict(rc)}",
    f"- Age range: {summary['age_days_min']}d .. {summary['age_days_max']}d", "",
    "## Top flags",""]+[f"- {f}: {c}" for f,c in fc.most_common(10)]+["",
    "## Effective-score ranking (conf x decay, 3d half-life)","| Eff | Conf | Decay | Age(d) | Verdict | Ticker |","|---|---|---|---|---|---|"]
for a in aud_s: md.append(f"| {a['effective_score']} | {a['confidence']} | {a['decay']} | {a['age_days']} | {a['rightness']} | {a['ticker']} |")
md+=["","## Guidance","- All 21 fixture signals are STALE under the real 72h half-life (ages ~4.5-5.2d > 1.5 half-lives). Refresh via edgar_poller before featuring any in samples/digests.",
"- True edge test still needs a price series join. Not done — no data, no claim.",""]
(P/"reports/backtest_audit.md").write_text("\n".join(md)+"\n")
(P/"reports/backtest_audit.json").write_text(json.dumps({"generated":now,"corrected":True,"half_life_days":HL_DAYS,"half_life_source":"decay_engine.py HALF_LIFE_HOURS=72.0","signals":aud,"summary":summary},indent=2)+"\n")
# fix first-send numbers
top=aud_s[0]; REPO="https://github.com/BleakNarratives/scout-swarm-20261213"
fs=P/"reports/first_send"
hn=f"""TITLE:
Show HN: Local scout-swarm that tags 1,111 intel assets by audience (read-only)

BODY:
I inventoried 1,111 scout/market/swarm assets across six local roots and built a small read-only pipeline around them: a 6h local signal scraper (HN, Reddit/RSS, Lemmy fallback), word-boundary audience tagging, and a ChronoScouts-format adapter for predictive-modeling experiments.

Honest status: prototype. The signal side is a freshness/decay audit over 21 live 8-K signals — using ChronoScouts' own 72-hour half-life, all 21 are currently STALE (ages ~4.5-5.2 days; top effective score {top['effective_score']} for {top['ticker']}). No price data locally, so no return claims. Everything is local-first: no auto-posting, drafts are human-reviewed.

Repo: {REPO}

Feedback wanted: tagging heuristics, decay assumptions, and what you'd instrument next.
"""
(fs/"hn_show_post.txt").write_text(hn)
(fs/"email_to_pm.txt").write_text(f"""Subject: ScoutSwarm sample — audience-tagged intel pipeline (prototype)

Hi [FIRST_NAME],

Sharing a small prototype: 1,111 scout/market/swarm assets inventoried and tagged by audience (portfolio managers, executives, angels, distributors), with a read-only 6h signal scraper and a market-signal adapter for simulation experiments.

Current signal audit: 21 signals scored by confidence x decay (72h half-life) — all currently stale pending a fresh poll; top effective {top['effective_score']} ({top['ticker']}). No advice, no return claims; just telemetry/schema for your own evaluation.

Repo: {REPO}

Happy to send the sample pack if useful.

— [YOUR_NAME]
""")
readme=(fs/"README.md").read_text()
readme=readme.replace("confirm every number (1,111 assets, 21 signals, 0.7179)","confirm every number (1,111 assets, 21 signals, corrected effective scores in reports/backtest_audit.md)")
(fs/"README.md").write_text(readme)
# update PHASE4 report json/md with correction note
r=json.loads((P/"reports/PHASE4_REPORT.json").read_text())
r["steps"]["correction"]={"half_life_days":HL_DAYS,"note":"72 hours, not days; all signals STALE","rightness_counts":dict(rc),"top_effective":top}
(P/"reports/PHASE4_REPORT.json").write_text(json.dumps(r,indent=2)+"\n")
lines=[f"# Phase 4 Report — {now} (CORRECTED)", "",
 f"- Signal audit: n={len(aud)} | half-life=3.0d (72h, decay_engine.py) | rightness={dict(rc)} | severity={dict(sc)}",
 f"- Top effective: {top['ticker']} ({top['effective_score']}) — STALE; fixture needs fresh poller run before external featuring",
 f"- Publish scans: Pitch-Scouting-Reports 10 files/21KB clean; project_incubator 6 files clean; simulation_foundry 1 file clean (all tiny stubs — clean but thin)",
 f"- First-send pack: reports/first_send/ (HN-first, corrected numbers; manual only)",
 "", "Correction: earlier Phase 4 run misread 72 hours as 72 days. Fixed in reports/backtest_audit.* and first-send files.",
 "Safety: no publishing, no posting, no sending. Scout-swarm repo commit/push only.",""]
(P/"reports/PHASE4_REPORT.md").write_text("\n".join(lines))
def git(*a,timeout=120):
    x=subprocess.run(["git","-C",str(P),*a],capture_output=True,text=True,timeout=timeout); return x.returncode,(x.stdout or "")[-500:],(x.stderr or "")[-500:]
print(git("add","-A")); print(git("commit","-m","Fix audit half-life units: 72h=3d, signals STALE, correct first-send numbers"))
print(git("push")); print(git("status","--short")); print(git("log","--oneline","-2"))
print(json.dumps({"rightness":dict(rc),"top":top,"summary":summary},indent=2))
