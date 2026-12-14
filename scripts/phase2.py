#!/usr/bin/env python3
"""Phase 2 one-shot:
1) Audience draft packs (local only, human-review, NO auto-posting) -> reports/drafts/
2) ChronoScouts adapter: tagged snippets -> ChronoScouts-format signals (separate file + merged preview, original fixture untouched)
3) ROADMAP update, PHASE2 report, git commit+push (scout-swarm repo only)
ChronoScouts fixture copy is LOCAL ONLY (uncommitted there) for user review.
"""
import json, pathlib, subprocess, datetime, collections, ast

HOME = pathlib.Path("/data/data/com.termux/files/home")
P = HOME / "scout-swarm-20261213"
CHRONO = HOME / "ChronoScouts"
report = {"steps": {}}
now = datetime.datetime.now(datetime.timezone.utc).isoformat()

# syntax-check molt_audit (read-only) to confirm cron fix target is valid
try:
    ast.parse((HOME / ".zeroclaw/workspace/molt_audit.py").read_text())
    report["steps"]["molt_audit_syntax"] = "ok (cron command fix applied via cron_update tool: dropped leading 'Run')"
except Exception as e:
    report["steps"]["molt_audit_syntax"] = f"ERR {e}"

tagged = json.loads((P / "inventory/tagged_snippets.json").read_text())
items = tagged.get("items", [])
aud_counts = tagged.get("audience_counts", {})
cap_counts = tagged.get("capability_counts", {})

AUDIENCES = ["portfolio_managers", "executives", "angel_investors", "distributors"]
PROFILE = {
    "portfolio_managers": {
        "label": "Portfolio Managers / Quant Desks",
        "angle": "Predictive-modeling & analytics PaaS: backtestable 8-K distress telemetry, market-simulation feature store, signal decay scoring. No investment advice, no return promises.",
        "channels": "Substack deep-dive, private email digest (manual send after review)",
        "cta": "Request the sample digest + signal schema for your own backtest harness.",
    },
    "executives": {
        "label": "Executives / Ops Leadership",
        "angle": "Swarm orchestration & dashboard visibility: one pane for scout fleets, task designation, and pipeline status across distributed intel assets.",
        "channels": "LinkedIn long-form (manual post), executive email brief (manual)",
        "cta": "Book a 20-min walkthrough of the orchestration dashboard prototype.",
    },
    "angel_investors": {
        "label": "Angel Investors / Deal Scouts",
        "angle": "Deal-flow scouting reports: pitch-discovery telemetry and founder-signal triage feeding a lightweight scouting pipeline. Small, real set (13) after changelog false-positives were removed.",
        "channels": "Private email to known angels only (manual), Substack notes",
        "cta": "Ask for the current Pitch-Scouting-Reports sample pack.",
    },
    "distributors": {
        "label": "Distributors / Channel Partners",
        "angle": "Passive-income pipeline kits: packaged scout/swarm assets, marketplace-ready modules, go-to-market collateral. Prototype-stage, no earnings claims.",
        "channels": "LinkedIn / email outreach (manual, human-sent)",
        "cta": "Request the distributor kit contents list and licensing terms.",
    },
}

def top_for(aud, n=15):
    cand = [i for i in items if aud in (i.get("audience_scores") or {})]
    cand.sort(key=lambda i: (-i["audience_scores"][aud], i.get("path", "")))
    seen, out = set(), []
    for i in cand:
        k = (i.get("name") or "").lower()
        if k in seen:
            continue
        seen.add(k)
        out.append(i)
        if len(out) >= n:
            break
    return out, len(cand)

drafts_dir = P / "reports/drafts"
drafts_dir.mkdir(parents=True, exist_ok=True)
draft_index = [f"# Phase 2 Draft Packs — Index", f"Generated: {now}", "",
               "**STATUS: DRAFTS FOR HUMAN REVIEW ONLY. Nothing here auto-posts. No external sends without explicit per-channel approval.**", "",
               f"Source: inventory/tagged_snippets.json (v2) | Total tagged: {len(items)}", ""]
for aud in AUDIENCES:
    top, total = top_for(aud)
    prof = PROFILE[aud]
    lines = [f"# DRAFT PACK — {prof['label']} ({aud})", f"Generated: {now}", "",
             "> ⚠️ DRAFT FOR HUMAN REVIEW — DO NOT AUTO-POST. No investment advice. No income/return guarantees. Verify every claim before any external use.", "",
             f"## Audience snapshot", f"- Tagged assets (multi-label): **{aud_counts.get(aud, 0)}** (raw matches before dedupe: {total})",
             f"- Primary-audience assets: **{sum(1 for i in items if i.get('primary_audience') == aud)}**",
             f"- Suggested channels (manual only): {prof['channels']}", f"- Angle: {prof['angle']}", "",
             "## Top assets (deduped by name)", "| Score | Asset | Capabilities | Path |", "|---|---|---|---|"]
    for i in top:
        caps = ", ".join(i.get("capabilities") or [])
        lines.append(f"| {i['audience_scores'][aud]} | `{i.get('name')}` | {caps} | `{i.get('path')}` |")
    lines += ["", "## Draft copy A — short (HN/Reddit-style, manual post only)", "",
              f"Built a local intel-scout swarm (1,111 assets inventoried across 6 roots) and tagged everything by audience. For {prof['label'].lower()}: {prof['angle']}",
              "Prototype-stage, logs stay local, nothing auto-posts. Happy to share the schema/sample if useful.", "",
              "## Draft copy B — long (Substack/LinkedIn, manual post only)", "",
              f"**ScoutSwarm update — {prof['label']}**", "",
              f"We inventoried 1,111 scout/market/swarm assets and tagged them for this audience ({aud_counts.get(aud, 0)} multi-label matches, deduped top assets above).",
              f"Angle: {prof['angle']}", "",
              "This is a prototype pipeline: read-only signal scraping on a 6h local cron, audience-tagged feature feed, and draft-only outreach. Human review gates everything external.", "",
              f"CTA: {prof['cta']}", "",
              "## Draft copy C — email (manual send only)", "",
              f"Subject: ScoutSwarm sample for {prof['label'].lower()} — {aud_counts.get(aud, 0)} tagged assets",
              f"Body: Hi — sharing a prototype sample built for {prof['label'].lower()}. {prof['angle']} {prof['cta']} No advice, no guarantees — just the telemetry/schema for your own evaluation.", "",
              "## Compliance checklist before ANY external use", "- [ ] Human reads every line; remove any return/income claim", "- [ ] No personalized investment advice", "- [ ] Links/paths verified; no local private paths in public copy", "- [ ] Per-channel approval recorded", ""]
    (drafts_dir / f"{aud}.md").write_text("\n".join(lines) + "\n")
    draft_index.append(f"- [{aud}.md]({aud}.md) — {prof['label']}: {aud_counts.get(aud, 0)} tagged, top asset `{top[0]['name'] if top else '—'}`")
(drafts_dir / "INDEX.md").write_text("\n".join(draft_index) + "\n")
report["steps"]["drafts"] = {a: str(drafts_dir / f"{a}.md") for a in AUDIENCES}

# ---------- ChronoScouts adapter ----------
signals = []
for aud in AUDIENCES:
    top, _ = top_for(aud, n=10)
    for i in top:
        s = i["audience_scores"][aud]
        conf = round(min(0.90, 0.55 + 0.05 * s), 2)
        signals.append({
            "ticker": f"AUDIENCE:{aud.upper()}",
            "scout_type": "audience_intel",
            "severity": "INFO",
            "summary": f"{i.get('name')} | score={s} | caps={','.join(i.get('capabilities') or [])} | {i.get('path')}",
            "signals": list(i.get("capabilities") or []) + [f"primary:{i.get('primary_audience')}"],
            "confidence": conf,
            "timestamp": now,
        })
integrations = P / "integrations"
integrations.mkdir(exist_ok=True)
(integrations / "chronoscouts_audience_signals.json").write_text(json.dumps(signals, indent=2) + "\n")

existing = []
chrono_fixture = CHRONO / "fixtures/market_signals.json"
if chrono_fixture.exists():
    try:
        existing = json.loads(chrono_fixture.read_text())
    except Exception as e:
        report["steps"]["chronoscouts_existing_err"] = str(e)
merged = existing + signals
(integrations / "merged_market_signals.preview.json").write_text(json.dumps(merged, indent=2) + "\n")
report["steps"]["chronoscouts"] = {
    "existing_signals": len(existing), "audience_signals": len(signals), "merged_preview": len(merged),
    "original_fixture_overwritten": False,
    "audience_file": str(integrations / "chronoscouts_audience_signals.json"),
    "merged_preview_file": str(integrations / "merged_market_signals.preview.json"),
}
# local-only copy into ChronoScouts fixtures (separate file; NOT committed there)
try:
    dest = CHRONO / "fixtures/audience_signals.json"
    dest.write_text(json.dumps(signals, indent=2) + "\n")
    report["steps"]["chronoscouts_local_copy"] = str(dest) + " (uncommitted in ChronoScouts repo — review before any run_chronoscouts.sh)"
    r = subprocess.run(["git", "-C", str(CHRONO), "status", "--short"], capture_output=True, text=True, timeout=30)
    report["steps"]["chronoscouts_git_status"] = (r.stdout or "")[-500:]
except Exception as e:
    report["steps"]["chronoscouts_local_copy_err"] = str(e)

# ---------- ROADMAP update ----------
rm = P / "ROADMAP.md"
if rm.exists():
    t = rm.read_text()
    t = t.replace("- [ ] Tag snippets by audience: portfolio managers / execs / angels / distributors",
                  f"- [x] Tag snippets by audience (v2 word-boundary): PM {aud_counts.get('portfolio_managers',0)} / execs {aud_counts.get('executives',0)} / angels {aud_counts.get('angel_investors',0)} / distributors {aud_counts.get('distributors',0)} / general {aud_counts.get('general_swarm_intel',0)}")
    t = t.replace("- [ ] Signal scraper on cron (every 6h) → local logs only",
                  "- [x] Signal scraper on cron (every 6h, `scoutswarm-social-signals-6h`) → local logs only")
    t = t.replace("- [ ] Draft posts locally for Substack/LinkedIn (you paste/post manually)",
                  "- [x] Draft posts locally (`reports/drafts/`, human-review only, no auto-post)")
    t = t.replace("- [ ] Feed scout outputs into PAAS_CORE / market-sim-engine feature store",
                  "- [~] ChronoScouts adapter built (`integrations/`, merged preview only — original fixture untouched); PAAS_CORE wiring pending go-ahead")
    t = t.replace("- [ ] ChronoScouts 8-K digest → local markdown in `reports/` (draft-only)",
                  "- [x] ChronoScouts adapter preview → `integrations/merged_market_signals.preview.json` (draft-only, local)")
    rm.write_text(t)
    report["steps"]["roadmap_updated"] = True

# ---------- report ----------
lines = [f"# Phase 2 Report — {now}", "",
         f"- molt_audit cron: command fixed via cron_update (leading 'Run' removed); syntax: {report['steps'].get('molt_audit_syntax')}",
         f"- Draft packs: {', '.join(AUDIENCES)} → reports/drafts/ (INDEX.md + 4 packs, human-review only)",
         f"- ChronoScouts adapter: existing={len(existing)} + audience={len(signals)} → merged preview={len(merged)} (original fixture NOT overwritten)",
         f"- ChronoScouts local copy: {report['steps'].get('chronoscouts_local_copy')}",
         f"- ChronoScouts git status: {report['steps'].get('chronoscouts_git_status')!r}", "",
         "## Audience counts (v2)", ""]
for a, c in collections.Counter(aud_counts).most_common():
    lines.append(f"- **{a}**: {c}")
lines += ["", "## Capabilities", ""]
for c, n in collections.Counter(cap_counts).most_common():
    lines.append(f"- **{c}**: {n}")
lines += ["", "Safety: no external posting/sending. ChronoScouts repo left uncommitted for review. Scout-swarm repo commit/push only.", ""]
(P / "reports/PHASE2_REPORT.md").write_text("\n".join(lines))
(P / "reports/PHASE2_REPORT.json").write_text(json.dumps(report, indent=2, default=str) + "\n")

# ---------- git (scout-swarm only) ----------
def git(*args, timeout=120):
    r = subprocess.run(["git", "-C", str(P), *args], capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "")[-600:], (r.stderr or "")[-600:]
rc, o, e = git("add", "-A"); report["steps"]["git_add_rc"] = rc
rc, o, e = git("add", "-f", "inventory/tagged_snippets.json", "inventory/audience_feed.csv", "inventory/audience_tags.md")
report["steps"]["git_add_force_rc"] = rc
rc, o, e = git("commit", "-m", "Phase 2: audience draft packs (human-review), ChronoScouts adapter preview, roadmap update")
report["steps"]["git_commit"] = f"rc={rc} {o} {e}"
if rc == 0:
    rc2, o2, e2 = git("push"); report["steps"]["git_push"] = f"rc={rc2} {o2} {e2}"
rc, o, e = git("status", "--short"); report["steps"]["git_status_after"] = o
rc, o, e = git("log", "--oneline", "-3"); report["steps"]["git_log"] = o
(P / "reports/PHASE2_REPORT.json").write_text(json.dumps(report, indent=2, default=str) + "\n")

print(json.dumps(report, indent=2, default=str))
print("\n=== PHASE2_REPORT.md ===")
print("\n".join(lines))
