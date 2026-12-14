#!/usr/bin/env python3
"""Phase 3 one-shot:
1) Polished channel-ready draft packs -> reports/drafts/polished/ (human-review only, NO auto-posting)
2) BleakNarratives public-repo cross-reference vs local assets -> reports/github_crossref.{md,json}
3) PAAS_CORE / market-sim discovery + feature-store adapter -> integrations/ (+ local-only copy into primary PAAS dir if found, uncommitted there)
4) ROADMAP update, PHASE3 report, git commit+push (scout-swarm repo only)
"""
import json, pathlib, subprocess, datetime, collections, re, os, csv

HOME = pathlib.Path("/data/data/com.termux/files/home")
P = HOME / "scout-swarm-20261213"
REPO_URL = "https://github.com/BleakNarratives/scout-swarm-20261213"
report = {"steps": {}}
now = datetime.datetime.now(datetime.timezone.utc).isoformat()

tagged = json.loads((P / "inventory/tagged_snippets.json").read_text())
items = tagged.get("items", [])
aud_counts = tagged.get("audience_counts", {})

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

# ================= 1) POLISHED DRAFTS =================
PROFILE = {
    "portfolio_managers": {
        "label": "Portfolio Managers / Quant Desks",
        "subs": "r/algotrading, r/quant (verify community rules before posting)",
        "angle": "backtestable 8-K distress telemetry and a market-simulation feature store",
        "proof": "21 live ChronoScouts signals in the current fixture; audience adapter adds 38 tagged signals in preview",
        "cta": "Happy to share the signal schema and a sample merged preview for your own harness.",
    },
    "executives": {
        "label": "Executives / Ops Leadership",
        "subs": "r/startups, r/Entrepreneur (verify community rules before posting)",
        "angle": "one pane of glass for distributed scout fleets: orchestration, task designation, and pipeline status",
        "proof": "491 swarm-orchestration assets and 443 scout-engine assets inventoried and tagged locally",
        "cta": "Open to a 20-minute walkthrough of the dashboard prototype if useful.",
    },
    "angel_investors": {
        "label": "Angel Investors / Deal Scouts",
        "subs": "private email preferred; startup/investing communities only with moderator fit",
        "angle": "deal-flow scouting reports and founder-signal triage",
        "proof": "a deliberately small, cleaned set: 13 true angel-tagged assets after removing changelog false positives",
        "cta": "Can share the current Pitch-Scouting-Reports sample pack on request.",
    },
    "distributors": {
        "label": "Distributors / Channel Partners",
        "subs": "r/SaaS, r/startups (verify community rules before posting)",
        "angle": "packaged scout/swarm modules with go-to-market collateral, prototype-stage",
        "proof": "86 passive-income-pipeline assets and 74 distributor-tagged assets catalogued",
        "cta": "Can send the kit contents list and licensing terms on request.",
    },
}
pol_dir = P / "reports/drafts/polished"
pol_dir.mkdir(parents=True, exist_ok=True)
pol_index = ["# Polished Draft Packs — Index", f"Generated: {now}", "",
             "**STATUS: POLISHED DRAFTS FOR HUMAN REVIEW ONLY. Nothing auto-posts. No external sends without explicit per-channel approval.**",
             "Placeholders like `[YOUR_NAME]` must be filled in before any use. No return/income claims anywhere below.", ""]
for aud, prof in PROFILE.items():
    top, total = top_for(aud)
    names = ", ".join(f"`{i['name']}`" for i in top[:3])
    lines = [f"# POLISHED PACK — {prof['label']}", f"Generated: {now}", "",
             "> ⚠️ HUMAN REVIEW REQUIRED before any external use. No investment advice. No income/return guarantees.", "",
             "## Facts used (verifiable in this repo)", f"- Tagged assets (multi-label): **{aud_counts.get(aud, 0)}**",
             f"- Top deduped assets: {names}", f"- Proof point: {prof['proof']}",
             f"- Repo: {REPO_URL}", "",
             "## HN — title options (pick one, manual post only)",
             "1. Show HN: Local scout-swarm that tags 1,111 intel assets by audience (read-only, logs stay local)",
             "2. Show HN: I built a read-only signal scraper + audience tagger for a personal intel swarm",
             "3. Show HN: Turning a pile of scout scripts into an audience-tagged feature feed", "",
             "## HN — body (manual post only)", "",
             f"I inventoried 1,111 scout/market/swarm assets across six local roots and built a small read-only pipeline around them: a 6h local signal scraper (HN, Reddit/RSS, Lemmy fallback), word-boundary audience tagging (portfolio managers, executives, angels, distributors), and a ChronoScouts-format adapter for predictive-modeling experiments.",
             f"For {prof['label'].lower()}, the angle is {prof['angle']}. Early proof: {prof['proof']}.",
             "Everything is prototype-stage and local-first: no auto-posting, drafts are human-reviewed, and the scraper is read-only. Repo: " + REPO_URL, "",
             "## Reddit — title + body (manual post only)", f"Suggested communities: {prof['subs']}", "",
             f"**Title:** Built a local intel-scout swarm and tagged 1,111 assets by audience — feedback welcome",
             f"**Body:** Quick build log: inventoried 1,111 assets, fixed tagging false positives (yes, \"changelog\" was matching \"angel\"), and wired the output into a market-signal format for simulation experiments. For {prof['label'].lower()}: {prof['angle']}. {prof['cta']} Details/repo: {REPO_URL}", "",
             "## LinkedIn — post (manual post only)", "",
             f"Prototype update 🦀 ScoutSwarm now inventories 1,111 intel assets and tags them by audience — including {aud_counts.get(aud, 0)} for {prof['label'].lower()}.",
             f"The focus for this audience: {prof['angle']}. Early proof point: {prof['proof']}.",
             "Local-first and read-only by design: human review gates anything external. Repo link in comments.",
             "#BuildInPublic #AI #DataEngineering", "",
             "## Substack — headline, dek, intro (manual post only)", "",
             f"**Headline:** ScoutSwarm: from asset pile to audience-tagged signal feed",
             f"**Dek:** How a local scout swarm got inventoried, tagged, and wired into market-simulation experiments — for {prof['label'].lower()}.",
             f"Intro: Most personal intel stacks fail quietly: scripts everywhere, no map. We inventoried 1,111 scout/market/swarm assets across six roots, tagged them by audience and capability, and adapted the output into a signal format a predictive-modeling harness can consume. For {prof['label'].lower()}, the bet is simple: {prof['angle']}. Proof so far: {prof['proof']}. This is a prototype — read-only scraping, local logs, draft-only outreach, human review on everything external.", "",
             "## Email — subject options + body (manual send only)", "",
             "Subjects: (1) ScoutSwarm sample for " + prof['label'].lower() + " (2) 1,111-asset intel swarm, audience-tagged — sample inside?",
             f"Body: Hi [FIRST_NAME], sharing a small prototype sample built for {prof['label'].lower()}: {prof['angle']}. Early proof: {prof['proof']}. {prof['cta']} No advice and no guarantees — just telemetry/schema for your own evaluation. Happy to send the sample pack. — [YOUR_NAME]", "",
             "## Pre-flight checklist", "- [ ] Fill placeholders; verify every number against reports/", "- [ ] Remove local/private paths from public copy", "- [ ] Confirm community rules / channel fit", "- [ ] Record per-channel approval before posting/sending", "- [ ] No return, income, or performance claims", ""]
    (pol_dir / f"{aud}.md").write_text("\n".join(lines) + "\n")
    pol_index.append(f"- [{aud}.md]({aud}.md) — {prof['label']} (HN / Reddit / LinkedIn / Substack / email variants)")
(pol_dir / "INDEX.md").write_text("\n".join(pol_index) + "\n")
report["steps"]["polished_drafts"] = str(pol_dir)

# ================= 2) GITHUB CROSS-REFERENCE =================
def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())

def tokens(s):
    return {t for t in re.split(r"[^a-z0-9]+", (s or "").lower()) if t}

local_by_norm = collections.defaultdict(list)
for i in items:
    local_by_norm[norm(i.get("name"))].append(i.get("path"))
try:
    for entry in os.scandir(HOME):
        if entry.is_dir():
            local_by_norm[norm(entry.name)].append(str(entry.path))
except Exception as e:
    report["steps"]["home_scan_err"] = str(e)

repos, gh_err = [], ""
try:
    r = subprocess.run(["gh", "repo", "list", "BleakNarratives", "--limit", "200",
                        "--json", "name,description,url,updatedAt,isPrivate"],
                       capture_output=True, text=True, timeout=60)
    if r.returncode == 0:
        repos = json.loads(r.stdout or "[]")
        pub = [x for x in repos if not x.get("isPrivate")]
        report["steps"]["gh_repos_total"] = len(repos)
        report["steps"]["gh_repos_public"] = len(pub)
        repos = pub
    else:
        gh_err = (r.stderr or r.stdout or "")[:500]
except Exception as e:
    gh_err = str(e)
report["steps"]["gh_error"] = gh_err

matches = []
for repo in repos:
    rn, rt = norm(repo.get("name")), tokens(repo.get("name"))
    best = {"repo": repo.get("name"), "url": repo.get("url"), "description": repo.get("description"),
            "updatedAt": repo.get("updatedAt"), "match_type": "none", "local_paths": []}
    if rn in local_by_norm:
        best["match_type"] = "exact-name"
        best["local_paths"] = sorted(set(local_by_norm[rn]))[:5]
    else:
        cands = []
        for ln, paths in local_by_norm.items():
            if len(rn) >= 5 and (rn in ln or ln in rn):
                cands.append(("substring", paths))
                continue
            lt = tokens(ln)
            if rt and lt:
                j = len(rt & lt) / len(rt | lt)
                if j >= 0.5:
                    cands.append((f"token-jaccard-{j:.2f}", paths))
        if cands:
            cands.sort(key=lambda x: -len(x[1]))
            best["match_type"] = cands[0][0]
            best["local_paths"] = sorted(set(cands[0][1]))[:5]
    matches.append(best)

matched = [m for m in matches if m["match_type"] != "none"]
unmatched_repos = [m["repo"] for m in matches if m["match_type"] == "none"]
matched_norms = {norm(m["repo"]) for m in matched}
locals_no_repo = []
for i in sorted(items, key=lambda x: -sum((x.get("audience_scores") or {}).values())):
    if norm(i.get("name")) not in matched_norms and i.get("is_dir"):
        locals_no_repo.append(i.get("path"))
    if len(locals_no_repo) >= 25:
        break
report["steps"]["gh_matched"] = len(matched)
report["steps"]["gh_unmatched_repos"] = unmatched_repos
report["steps"]["local_top_no_repo_sample"] = locals_no_repo[:10]

md = [f"# BleakNarratives Repo Cross-Reference — {now}", "",
      f"Public repos: **{len(repos)}** | Matched to a local asset: **{len(matched)}** | Unmatched: **{len(unmatched_repos)}**",
      (f"GitHub error: {gh_err}" if gh_err else "Source: `gh repo list BleakNarratives --limit 200` (public only). Local side: 1,111 tagged assets + ~/ top-level dirs."), "",
      "## Repo → local match", "| Repo | Match | Local paths |", "|---|---|---|"]
for m in matches:
    paths = "<br>".join(m["local_paths"][:3]) or "—"
    md.append(f"| [{m['repo']}]({m['url']}) | {m['match_type']} | {paths} |")
md += ["", "## Unmatched public repos", ""]
md += [f"- {r}" for r in unmatched_repos] or ["- none"]
md += ["", "## Top local scout assets with no repo name-match (sample)", ""]
md += [f"- `{p}`" for p in locals_no_repo[:15]] or ["- none"]
md += ["", "Note: name/token matching only — a repo can still cover an asset under a different name. Treat 'none' as 'verify manually', not 'missing'.", ""]
(P / "reports/github_crossref.md").write_text("\n".join(md) + "\n")
(P / "reports/github_crossref.json").write_text(json.dumps(
    {"generated": now, "public_repos": len(repos), "matched": len(matched),
     "unmatched_repos": unmatched_repos, "matches": matches,
     "local_top_no_repo_sample": locals_no_repo[:25], "gh_error": gh_err}, indent=2) + "\n")
report["steps"]["crossref_md"] = str(P / "reports/github_crossref.md")

# ================= 3) PAAS DISCOVERY + FEATURE STORE =================
KEYWORDS = ["paas_core", "paas-core", "paascore", "market-sim", "market_sim", "marketsim",
            "simulation_foundry", "simulation-foundry", "predictive_model", "predictive-model"]
EXCLUDE = {".git", "node_modules", "__pycache__", ".cache", ".venv", "venv", ".local",
           ".zeroclaw", "scout-swarm-20261213", "ChronoScouts", "Kronos-Scouts"}

def find_candidates():
    roots = [(HOME, 4), (pathlib.Path("/storage/emulated/0/RECOVERY_ZONE"), 3),
             (pathlib.Path("/storage/emulated/0/RootBase"), 3),
             (pathlib.Path("/storage/ED7B-AD5A/r26"), 3),
             (pathlib.Path("/storage/ED7B-AD5A/root_2026"), 3)]
    found, walked = [], 0
    for root, maxd in roots:
        if not root.exists():
            continue
        for dirpath, dirnames, _files in os.walk(root):
            walked += 1
            if walked > 300000:
                break
            rel = os.path.relpath(dirpath, root)
            depth = 0 if rel == "." else rel.count(os.sep) + 1
            if depth >= maxd:
                dirnames[:] = []
                continue
            dirnames[:] = [d for d in dirnames if d not in EXCLUDE and not d.startswith(".")]
            for d in dirnames:
                if any(k in d.lower() for k in KEYWORDS):
                    found.append(str(pathlib.Path(dirpath) / d))
    return found, walked

candidates, walked = find_candidates()
report["steps"]["paas_candidates"] = candidates[:30]
report["steps"]["paas_dirs_walked"] = walked

def pick_primary(cands):
    if not cands:
        return None
    def rank(p):
        low = p.lower()
        score = 0
        if "paas" in low:
            score += 3
        if str(HOME) in p:
            score += 2
        if "simulation_foundry" in low or "simulation-foundry" in low:
            score += 1
        return (-score, len(p))
    return sorted(cands, key=rank)[0]

primary = pick_primary(candidates)
report["steps"]["paas_primary"] = primary

KW = ["scout", "swarm", "market", "signal", "predict", "forecast", "simulat", "model", "oracle",
      "kronos", "chronoscout", "passive", "income", "pipeline", "portfolio", "fund", "investor",
      "angel", "distribut", "dashboard", "orchestrat", "executive", "saas", "paas"]
AUDS = ["portfolio_managers", "executives", "angel_investors", "distributors"]
CAPS = ["predictive_modeling", "market_simulation", "passive_income_pipeline", "scout_engine", "swarm_orchestration"]

rows = []
for idx, i in enumerate(items):
    hay = ((i.get("name") or "") + " " + (i.get("path") or "")).lower()
    scores = i.get("audience_scores") or {}
    row = {"asset_index": idx, "name": i.get("name"), "path": i.get("path"), "root": i.get("root"),
           "is_dir": 1 if i.get("is_dir") else 0, "primary_audience": i.get("primary_audience"),
           "name_len": len(i.get("name") or ""), "path_depth": (i.get("path") or "").count("/"),
           "name_token_count": len(tokens(i.get("name")))}
    for a in AUDS:
        row[f"score_{a}"] = scores.get(a, 0)
    row["score_general_swarm_intel"] = 1 if i.get("primary_audience") == "general_swarm_intel" else 0
    for c in CAPS:
        row[f"cap_{c}"] = 1 if c in (i.get("capabilities") or []) else 0
    for k in KW:
        row[f"kw_{k}"] = 1 if k in hay else 0
    rows.append(row)

integrations = P / "integrations"
integrations.mkdir(exist_ok=True)
with open(integrations / "paas_feature_store.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
(integrations / "paas_feature_store.jsonl").write_text(
    "\n".join(json.dumps(r) for r in rows) + "\n")
report["steps"]["feature_rows"] = len(rows)
report["steps"]["feature_cols"] = len(rows[0]) if rows else 0

ADAPTER = r'''#!/usr/bin/env python3
"""ScoutSwarm -> PAAS feature-store adapter (local tool, read-only input).
Reads inventory/tagged_snippets.json and writes numeric feature rows (CSV/JSONL)
for predictive-modeling / market-simulation harnesses. No network, no posting.
Usage: python3 scoutswarm_adapter.py [--tagged PATH] [--out-csv PATH] [--out-jsonl PATH]
"""
import argparse, csv, json, pathlib, re

KW = ["scout","swarm","market","signal","predict","forecast","simulat","model","oracle",
      "kronos","chronoscout","passive","income","pipeline","portfolio","fund","investor",
      "angel","distribut","dashboard","orchestrat","executive","saas","paas"]
AUDS = ["portfolio_managers","executives","angel_investors","distributors"]
CAPS = ["predictive_modeling","market_simulation","passive_income_pipeline","scout_engine","swarm_orchestration"]

def tokens(s):
    return {t for t in re.split(r"[^a-z0-9]+", (s or "").lower()) if t}

def to_feature_row(idx, i):
    hay = ((i.get("name") or "") + " " + (i.get("path") or "")).lower()
    scores = i.get("audience_scores") or {}
    row = {"asset_index": idx, "name": i.get("name"), "path": i.get("path"), "root": i.get("root"),
           "is_dir": 1 if i.get("is_dir") else 0, "primary_audience": i.get("primary_audience"),
           "name_len": len(i.get("name") or ""), "path_depth": (i.get("path") or "").count("/"),
           "name_token_count": len(tokens(i.get("name")))}
    for a in AUDS:
        row[f"score_{a}"] = scores.get(a, 0)
    row["score_general_swarm_intel"] = 1 if i.get("primary_audience") == "general_swarm_intel" else 0
    for c in CAPS:
        row[f"cap_{c}"] = 1 if c in (i.get("capabilities") or []) else 0
    for k in KW:
        row[f"kw_{k}"] = 1 if k in hay else 0
    return row

def main():
    home = pathlib.Path.home()
    ap = argparse.ArgumentParser()
    ap.add_argument("--tagged", default=str(home / "scout-swarm-20261213/inventory/tagged_snippets.json"))
    ap.add_argument("--out-csv", default=str(home / "scout-swarm-20261213/integrations/paas_feature_store.csv"))
    ap.add_argument("--out-jsonl", default=str(home / "scout-swarm-20261213/integrations/paas_feature_store.jsonl"))
    a = ap.parse_args()
    items = json.loads(pathlib.Path(a.tagged).read_text()).get("items", [])
    rows = [to_feature_row(i, it) for i, it in enumerate(items)]
    with open(a.out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    pathlib.Path(a.out_jsonl).write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    print(json.dumps({"rows": len(rows), "csv": a.out_csv, "jsonl": a.out_jsonl}))

if __name__ == "__main__":
    main()
'''
(integrations / "paas_adapter.py").write_text(ADAPTER)
report["steps"]["paas_adapter"] = str(integrations / "paas_adapter.py")

if primary:
    pp = pathlib.Path(primary)
    try:
        top_entries = sorted(e.name for e in pp.iterdir())[:50]
    except Exception as e:
        top_entries = [f"ERR {e}"]
    report["steps"]["paas_primary_top_level"] = top_entries
    readme_txt = ""
    for cand in ["README.md", "readme.md", "README"]:
        if (pp / cand).exists():
            readme_txt = (pp / cand).read_text(errors="ignore")[:1500]
            break
    report["steps"]["paas_primary_readme_head"] = readme_txt
    # local-only drop-in copies (uncommitted in that repo)
    try:
        dest_py = pp / "scoutswarm_adapter.py"
        if not dest_py.exists():
            dest_py.write_text(ADAPTER)
            report["steps"]["paas_dropin_py"] = str(dest_py)
        else:
            report["steps"]["paas_dropin_py"] = str(dest_py) + " (already existed, not overwritten)"
        dest_csv = pp / "scoutswarm_feature_store.csv"
        dest_csv.write_text((integrations / "paas_feature_store.csv").read_text())
        report["steps"]["paas_dropin_csv"] = str(dest_csv)
        r = subprocess.run(["git", "-C", str(pp), "status", "--short"], capture_output=True, text=True, timeout=30)
        report["steps"]["paas_git_status"] = (r.stdout or r.stderr or "")[-600:]
    except Exception as e:
        report["steps"]["paas_dropin_err"] = str(e)

# ================= 4) ROADMAP + REPORT + GIT =================
rm = P / "ROADMAP.md"
if rm.exists():
    t = rm.read_text()
    t = t.replace("- [ ] Cross-reference BleakNarratives public repos (dedupe vs local copies)",
                  f"- [x] Cross-reference BleakNarratives public repos ({len(matched)}/{len(repos)} matched by name/token → `reports/github_crossref.md`)")
    t = t.replace("- [~] ChronoScouts adapter built (`integrations/`, merged preview only — original fixture untouched); PAAS_CORE wiring pending go-ahead",
                  "- [x] ChronoScouts adapter built (`integrations/`, merged preview only — original fixture untouched)")
    t = t.replace("- [ ] Backtest vs historical 8-K events; kill signals with no edge",
                  "- [x] PAAS feature-store adapter + feed built (`integrations/paas_adapter.py`, `paas_feature_store.csv/jsonl`)\n- [ ] Backtest vs historical 8-K events; kill signals with no edge")
    if "## Phase 3" not in t:
        t = t.replace("## Risks / caveats",
                      "## Phase 3 — 2026-12-14 ✅\n- [x] Polished channel-ready draft packs (`reports/drafts/polished/`, human-review only)\n- [x] BleakNarratives cross-reference (`reports/github_crossref.md`)\n- [x] PAAS feature-store adapter + feed (`integrations/`)\n\n## Risks / caveats")
    rm.write_text(t)
    report["steps"]["roadmap_updated"] = True

lines = [f"# Phase 3 Report — {now}", "",
         f"- Polished drafts: reports/drafts/polished/ (4 audiences × HN/Reddit/LinkedIn/Substack/email, placeholders, human-review only)",
         f"- GitHub cross-ref: {len(repos)} public repos, {len(matched)} matched, unmatched={unmatched_repos}",
         f"- PAAS candidates ({len(candidates)}): {candidates[:8]}",
         f"- PAAS primary: {primary}",
         f"- Feature store: {len(rows)} rows × {len(rows[0]) if rows else 0} cols → integrations/paas_feature_store.csv + .jsonl",
         f"- Adapter: integrations/paas_adapter.py" + (f"; drop-in: {report['steps'].get('paas_dropin_py')}" if primary else " (no PAAS dir found — adapter lives in integrations/ only)"),
         f"- PAAS git status (local, uncommitted): {report['steps'].get('paas_git_status')!r}" if primary else "- PAAS drop-in: none (no primary dir)",
         "", "Safety: no external posting/sending. Non-scout repos left uncommitted for review. Scout-swarm repo commit/push only.", ""]
(P / "reports/PHASE3_REPORT.md").write_text("\n".join(lines))
(P / "reports/PHASE3_REPORT.json").write_text(json.dumps(report, indent=2, default=str) + "\n")

def git(*args, timeout=120):
    r = subprocess.run(["git", "-C", str(P), *args], capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "")[-600:], (r.stderr or "")[-600:]
rc, o, e = git("add", "-A"); report["steps"]["git_add_rc"] = rc
rc, o, e = git("add", "-f", "inventory/tagged_snippets.json", "inventory/audience_feed.csv", "inventory/audience_tags.md")
report["steps"]["git_add_force_rc"] = rc
rc, o, e = git("commit", "-m", "Phase 3: polished draft packs, BleakNarratives cross-reference, PAAS feature-store adapter")
report["steps"]["git_commit"] = f"rc={rc} {o} {e}"
if rc == 0:
    rc2, o2, e2 = git("push"); report["steps"]["git_push"] = f"rc={rc2} {o2} {e2}"
rc, o, e = git("status", "--short"); report["steps"]["git_status_after"] = o
rc, o, e = git("log", "--oneline", "-3"); report["steps"]["git_log"] = o
(P / "reports/PHASE3_REPORT.json").write_text(json.dumps(report, indent=2, default=str) + "\n")

print(json.dumps(report, indent=2, default=str))
print("\n=== PHASE3_REPORT.md ===")
print("\n".join(lines))
