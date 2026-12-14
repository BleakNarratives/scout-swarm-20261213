# Signal-Quality Audit — 2026-12-14T03:19:59.712166+00:00

> ⚠️ This is NOT a P&L backtest: no local price series exists, so no return/edge claim is made. It audits signal freshness/decay/confidence using ChronoScouts' own decay approach and PAAS_CORE's 0.8 rightness threshold.

- Signals audited: **21** | Half-life used: **72.0d** (parsed from decay_engine.py)
- Severity: {'WARNING': 21}
- Rightness (eff>0.8 RIGHT, ≥0.5 WATCH, else STALE): {'WATCH': 21}
- Age range: 4.54d .. 5.24d

## Top flags

- Item 5.02: executive / director departure: 21

## Effective-score ranking (conf × decay)
| Eff | Conf | Decay | Age(d) | Verdict | Ticker |
|---|---|---|---|---|---|
| 0.7179 | 0.75 | 0.9572 | 4.54 | WATCH | MODEXUS SOLUTIONS, INC. |
| 0.7178 | 0.75 | 0.9571 | 4.55 | WATCH | 8-K/A - FEDERAL HOME LOAN BANK OF BO |
| 0.7178 | 0.75 | 0.9571 | 4.56 | WATCH | RAVE RESTAURANT GROUP, INC. |
| 0.7178 | 0.75 | 0.9571 | 4.56 | WATCH | FEDERAL HOME LOAN BANK OF BOSTON |
| 0.7177 | 0.75 | 0.9569 | 4.58 | WATCH | FARADAY FUTURE INTELLIGENT ELECTRIC  |
| 0.7175 | 0.75 | 0.9567 | 4.6 | WATCH | INTERDIGITAL, INC. |
| 0.7175 | 0.75 | 0.9567 | 4.6 | WATCH | ARMSTRONG WORLD INDUSTRIES INC |
| 0.7174 | 0.75 | 0.9565 | 4.62 | WATCH | CLOROX CO /DE/ |
| 0.7174 | 0.75 | 0.9565 | 4.62 | WATCH | APOLLO GLOBAL MANAGEMENT, INC. |
| 0.7172 | 0.75 | 0.9563 | 4.64 | WATCH | CONSTELLATION ENERGY CORP |
| 0.717 | 0.75 | 0.956 | 4.67 | WATCH | SENTIENT BRANDS HOLDINGS INC. |
| 0.7144 | 0.75 | 0.9526 | 5.05 | WATCH | BETA TECHNOLOGIES, INC. |
| 0.7136 | 0.75 | 0.9514 | 5.17 | WATCH | 8-K12B - ELROY AIR, INC. |
| 0.7134 | 0.75 | 0.9512 | 5.2 | WATCH | CELULARITY INC |
| 0.7134 | 0.75 | 0.9511 | 5.2 | WATCH | GENVOR INC |
| 0.7133 | 0.75 | 0.9511 | 5.21 | WATCH | X4 PHARMACEUTICALS, INC |
| 0.7133 | 0.75 | 0.9511 | 5.21 | WATCH | TETRA TECHNOLOGIES INC |
| 0.7133 | 0.75 | 0.9511 | 5.21 | WATCH | BOWEN ACQUISITION CORP |
| 0.7132 | 0.75 | 0.951 | 5.22 | WATCH | INTELLIGENT BIO SOLUTIONS INC. |
| 0.7132 | 0.75 | 0.9509 | 5.23 | WATCH | 8-K/A - FIRST MERCHANTS CORP |
| 0.7131 | 0.75 | 0.9508 | 5.24 | WATCH | META PLATFORMS, INC. |

## Kill/keep guidance
- STALE signals: refresh or drop from digests (decay already near 0).
- WATCH: keep only if a fresh poller run re-confirms.
- RIGHT: safe to feature in samples (still no advice/return claims).
- True edge test still needs price data: join tickers to a price series and measure post-signal drift. Not done here — no data, no claim.

