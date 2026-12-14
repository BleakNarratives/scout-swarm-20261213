#!/usr/bin/env python3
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
