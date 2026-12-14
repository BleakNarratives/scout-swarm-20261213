# ScoutSwarm — scout-swarm-20261213

Passive-income intel pipelines + predictive-model signal feeds, assembled from the
existing scout snippets across six storage roots (see `inventory/scout_snippets.md`).

**Generated:** 2026-12-14T01:23:14.750626+00:00 · **Scout hits (depth≤3):** 1111 · **Mode:** Phase 0 read-only recon

## What this is
- A consolidation point for ChronoScouts / MarketScout / Kronos-Scouts / passive_income_swarm
  snippets found in `~`, `RECOVERY_ZONE`, `RootBase`, `ED7B-AD5A/r26`, `ED7B-AD5A/root_2026`
  (+ public BleakNarratives GitHub repos, to be cross-referenced in Phase 1).
- Note: `/storage/emulated/0/ChronoScouts` does **not** exist — ChronoScouts actually lives at
  `~/ChronoScouts`, `~/ChronoScouts-v3`, `RootBase/chronoscouts`, and `ED7B-AD5A/r26/ChronoScouts`.

## Phase 0 (now, no approval needed, read-only)
- `scripts/social_signal_scraper.py` — HN Algolia front page + Reddit r/news RSS + public RSS
  (BBC/Reuters/AP/NPR/HN-RSS). Stdlib only, no auth, **no posting**. Writes `logs/social_signals_*.{json,md}`.
- `inventory/scout_snippets.{md,json}` — tagged recon across all six roots.

## Run it
```bash
cd ~/scout-swarm-20261213
python3 scripts/social_signal_scraper.py
cat logs/social_signals_*.md | tail -100
```

## Cron design (ZeroClaw, gated)
See `crons/cron_jobs.json` + `crons/INSTALL.md`. Jobs are **draft-only / local-log only**
until you approve Phase 3. External posting (Substack/LinkedIn/HN/Reddit) is **not** automated.

## Shell integration
Boot block appended to `~/.bashrc`, aliases to `~/.bash_aliases` (idempotent, backups made):
`scoutswarm`, `scout-scan`, `scout-logs`. See `shell/`.

## Caveats (read ROADMAP.md)
- Tool-iteration cap (25) — this project uses one-shot scripts to stay under it.
- Securities-solicitation rules apply to investor-facing content: human review before any external send.
- No credentials are stored in this repo (`.gitignore` blocks `.env`, keys, DBs, raw inventory JSON).
