# ROADMAP — ScoutSwarm

## Phase 0 — Recon (2026-12-13) ✅
- [x] Inventory all six roots (depth≤3): 1111 scout/market/swarm hits → `inventory/scout_snippets.md`
- [x] Correct ChronoScouts location myth (no `/storage/emulated/0/ChronoScouts`)
- [x] Phase 0 read-only social scraper: HN + Reddit RSS + public RSS → `logs/`
- [x] Project scaffold + README/ROADMAP + initial GitHub push
- [ ] Tag snippets by audience: portfolio managers / execs / angels / distributors
- [ ] Cross-reference BleakNarratives public repos (dedupe vs local copies)

## Phase 1 — Local pipelines (no external send)
- [ ] ChronoScouts 8-K digest → local markdown in `reports/` (draft-only)
- [ ] Signal scraper on cron (every 6h) → local logs only
- [ ] Email digest via send-email skill — **human approval gate before send**

## Phase 2 — Predictive models / PaaS feed
- [ ] Feed scout outputs into PAAS_CORE / market-sim-engine feature store
- [ ] Backtest vs historical 8-K events; kill signals with no edge

## Phase 3 — Social amplification (GATED, your explicit approval per channel)
- [ ] Draft posts locally for Substack/LinkedIn (you paste/post manually)
- [ ] HN/Reddit auto-post only after approval workflow + credentials in vault (`~/.vault`), never plaintext

## Risks / caveats
- Iteration cap 25: prefer one-shot scripts (`scripts/`, `shell/`).
- LinkedIn/Substack have no native skill here — scraping ≠ posting; tokens required for posting.
- Investor-facing claims = liability. Human eyes on everything external.
- Raw inventory JSON is gitignored (local paths); the .md summary is the shareable artifact.
