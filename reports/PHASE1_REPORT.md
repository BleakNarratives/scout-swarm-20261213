# Phase 1 Report — 2026-12-14T01:38:56.559540+00:00

- Scraper patch: ok: multi-endpoint reddit() (www RSS -> old RSS -> www JSON -> old JSON), reddit-style UA
- Scraper rc: 0 | items: 40 | reddit items: 0
- Scraper errors: [{'source': 'reddit', 'error': 'not well-formed (invalid token): line 25, column 150'}, {'source': 'Reuters World', 'error': '<urlopen error [Errno 7] No address associated with hostname>'}, {'source': 'AP Top News', 'error': '<urlopen error [Errno 7] No address associated with hostname>'}, {'source': 'HN frontpage (rss)', 'error': '<urlopen error timed out>'}]
- Reddit sample: []
- Tagged total: 1111

## Audience counts (multi-label)

- **executives**: 658
- **general_swarm_intel**: 295
- **angel_investors**: 79
- **portfolio_managers**: 77
- **distributors**: 74

## Capability counts

- **swarm_orchestration**: 491
- **scout_engine**: 443
- **predictive_modeling**: 102
- **passive_income_pipeline**: 86
- **market_simulation**: 53

Outputs: `inventory/tagged_snippets.json`, `inventory/audience_tags.md`, `inventory/audience_feed.csv` (PaaS-ready).
Cron: `scoutswarm-social-signals-6h` enabled in `crons/cron_jobs.json` (shell, local logs only, no posting).
