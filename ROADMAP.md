# ROADMAP — ScoutSwarm

## Phase 0 — Recon (2026-12-13) ✅
- [x] Inventory all six roots (depth≤3): 1111 scout/market/swarm hits → `inventory/scout_snippets.md`
- [x] Correct ChronoScouts location myth (no `/storage/emulated/0/ChronoScouts`)
- [x] Phase 0 read-only social scraper: HN + Reddit RSS + public RSS → `logs/`
- [x] Project scaffold + README/ROADMAP + initial GitHub push
- [x] Tag snippets by audience (v2 word-boundary): PM 116 / execs 252 / angels 13 / distributors 74 / general 708
- [x] Cross-reference BleakNarratives public repos (157/160 matched by name/token → `reports/github_crossref.md`)

## Phase 1 — Local pipelines (no external send)
- [x] ChronoScouts adapter preview → `integrations/merged_market_signals.preview.json` (draft-only, local)
- [x] Signal scraper on cron (every 6h, `scoutswarm-social-signals-6h`) → local logs only
- [ ] Email digest via send-email skill — **human approval gate before send**

## Phase 2 — Predictive models / PaaS feed
- [x] ChronoScouts adapter built (`integrations/`, merged preview only — original fixture untouched)
- [x] PAAS feature-store adapter + feed built (`integrations/paas_adapter.py`, `paas_feature_store.csv/jsonl`)
- [x] Signal-quality audit vs 8-K fixture (`reports/backtest_audit.md`) — decay/confidence audit; true P&L edge test still needs a price series

## Phase 3 — Social amplification (GATED, your explicit approval per channel)
- [x] Draft posts locally (`reports/drafts/`, human-review only, no auto-post)
- [ ] HN/Reddit auto-post only after approval workflow + credentials in vault (`~/.vault`), never plaintext

## Phase 4 — 2026-12-14 ✅
- [x] Signal-quality audit (`reports/backtest_audit.md`)
- [x] Publish-candidate secrets/PII scan (`reports/publish_candidates.md`) — nothing published
- [x] First-send pack (`reports/first_send/`, HN-first recommendation, manual only)

## Risks / caveats
- Iteration cap 25: prefer one-shot scripts (`scripts/`, `shell/`).
- LinkedIn/Substack have no native skill here — scraping ≠ posting; tokens required for posting.
- Investor-facing claims = liability. Human eyes on everything external.
- Raw inventory JSON is gitignored (local paths); the .md summary is the shareable artifact.
