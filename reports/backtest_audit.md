# Signal-Quality Audit — 2026-12-14T03:20:27.890221+00:00 (CORRECTED)

> ⚠️ CORRECTION: half-life is 72 **hours** = 3 days (decay_engine.py `HALF_LIFE_HOURS=72.0`), not 72 days. Earlier version overstated freshness. This is NOT a P&L backtest: no local price series, no return/edge claim.

- Signals audited: **21** | Half-life: **3.0d (72h)** | Severity: {'WARNING': 21} | Rightness: {'STALE': 21}
- Age range: 4.54d .. 5.24d

## Top flags

- Item 5.02: executive / director departure: 21

## Effective-score ranking (conf x decay, 3d half-life)
| Eff | Conf | Decay | Age(d) | Verdict | Ticker |
|---|---|---|---|---|---|
| 0.2625 | 0.75 | 0.35 | 4.54 | STALE | MODEXUS SOLUTIONS, INC. |
| 0.262 | 0.75 | 0.3493 | 4.55 | STALE | 8-K/A - FEDERAL HOME LOAN BANK OF BO |
| 0.2618 | 0.75 | 0.349 | 4.56 | STALE | RAVE RESTAURANT GROUP, INC. |
| 0.2617 | 0.75 | 0.3489 | 4.56 | STALE | FEDERAL HOME LOAN BANK OF BOSTON |
| 0.2605 | 0.75 | 0.3474 | 4.58 | STALE | FARADAY FUTURE INTELLIGENT ELECTRIC  |
| 0.2593 | 0.75 | 0.3457 | 4.6 | STALE | INTERDIGITAL, INC. |
| 0.2593 | 0.75 | 0.3457 | 4.6 | STALE | ARMSTRONG WORLD INDUSTRIES INC |
| 0.258 | 0.75 | 0.344 | 4.62 | STALE | CLOROX CO /DE/ |
| 0.258 | 0.75 | 0.344 | 4.62 | STALE | APOLLO GLOBAL MANAGEMENT, INC. |
| 0.2568 | 0.75 | 0.3424 | 4.64 | STALE | CONSTELLATION ENERGY CORP |
| 0.2548 | 0.75 | 0.3398 | 4.67 | STALE | SENTIENT BRANDS HOLDINGS INC. |
| 0.2337 | 0.75 | 0.3116 | 5.05 | STALE | BETA TECHNOLOGIES, INC. |
| 0.2269 | 0.75 | 0.3025 | 5.17 | STALE | 8-K12B - ELROY AIR, INC. |
| 0.2254 | 0.75 | 0.3006 | 5.2 | STALE | CELULARITY INC |
| 0.2254 | 0.75 | 0.3005 | 5.2 | STALE | GENVOR INC |
| 0.2253 | 0.75 | 0.3003 | 5.21 | STALE | X4 PHARMACEUTICALS, INC |
| 0.2251 | 0.75 | 0.3001 | 5.21 | STALE | TETRA TECHNOLOGIES INC |
| 0.2249 | 0.75 | 0.2999 | 5.21 | STALE | BOWEN ACQUISITION CORP |
| 0.2244 | 0.75 | 0.2992 | 5.22 | STALE | INTELLIGENT BIO SOLUTIONS INC. |
| 0.2241 | 0.75 | 0.2988 | 5.23 | STALE | 8-K/A - FIRST MERCHANTS CORP |
| 0.2236 | 0.75 | 0.2982 | 5.24 | STALE | META PLATFORMS, INC. |

## Guidance
- All 21 fixture signals are STALE under the real 72h half-life (ages ~4.5-5.2d > 1.5 half-lives). Refresh via edgar_poller before featuring any in samples/digests.
- True edge test still needs a price series join. Not done — no data, no claim.

