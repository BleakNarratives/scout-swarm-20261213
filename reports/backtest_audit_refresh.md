# Signal Audit — Post-Refresh — 2026-12-14T03:24:39.945604+00:00

Fixture refreshed via live EDGAR poll: changed=False (sha 94a01b1d2cbde909 → 94a01b1d2cbde909), n=38
Half-life 3.0d (72h, decay_engine.py) | Rightness: {'WATCH': 13, 'STALE': 25} | Severity: {'CRITICAL': 13, 'WARNING': 25}
Age range: 2.204d .. 2.257d

> Still NOT a P&L backtest (no price series). Freshness/confidence audit only.

## Top flags

- Item 5.02: executive / director departure: 25
- Item 3.01: exchange delisting notice: 13
- Item 1.02: termination of material agreement: 1
- Item 2.06: material asset impairment: 1
- asset impairment: 1

## Ranking (conf × decay)
| Eff | Conf | Decay | Age(d) | Verdict | Ticker | Flags |
|---|---|---|---|---|---|---|
| 0.5348 | 0.89 | 0.601 | 2.204 | WATCH | BRAND ENGAGEMENT NETWORK INC. | Item 3.01: exchange delisting notice |
| 0.5348 | 0.89 | 0.6008 | 2.205 | WATCH | 8-K/A - BRAND ENGAGEMENT NETWORK INC | Item 3.01: exchange delisting notice |
| 0.5344 | 0.89 | 0.6004 | 2.208 | WATCH | CELULARITY INC | Item 3.01: exchange delisting notice |
| 0.5339 | 0.89 | 0.5999 | 2.211 | WATCH | MY SIZE, INC. | Item 3.01: exchange delisting notice |
| 0.5335 | 0.89 | 0.5995 | 2.215 | WATCH | KAIROS PHARMA, LTD. | Item 3.01: exchange delisting notice |
| 0.5335 | 0.89 | 0.5994 | 2.215 | WATCH | VIVID SEATS INC. | Item 3.01: exchange delisting notice |
| 0.5331 | 0.89 | 0.599 | 2.218 | WATCH | NUBURU, INC. | Item 3.01: exchange delisting notice |
| 0.533 | 0.89 | 0.5989 | 2.219 | WATCH | ELAUWIT CONNECTION, INC. | Item 3.01: exchange delisting notice; Item 5.02: executive / director departure |
| 0.5322 | 0.89 | 0.598 | 2.225 | WATCH | OLENOX INDUSTRIES INC. | Item 3.01: exchange delisting notice |
| 0.5299 | 0.89 | 0.5954 | 2.244 | WATCH | TEADS HOLDING CO. | Item 3.01: exchange delisting notice |
| 0.5297 | 0.89 | 0.5951 | 2.246 | WATCH | BIOFRONTERA INC. | Item 3.01: exchange delisting notice |
| 0.5297 | 0.89 | 0.5951 | 2.246 | WATCH | CALIDI BIOTHERAPEUTICS, INC. | Item 3.01: exchange delisting notice |
| 0.5297 | 0.89 | 0.5951 | 2.246 | WATCH | IMUNON, INC. | Item 3.01: exchange delisting notice |
| 0.4883 | 0.82 | 0.5954 | 2.244 | STALE | INTERNATIONAL PAPER CO /NEW/ | Item 2.06: material asset impairment; Item 5.02: executive / director departure; asset impairment |
| 0.4669 | 0.78 | 0.5986 | 2.221 | STALE | DECOY THERAPEUTICS INC. | Item 1.02: termination of material agreement |
| 0.4503 | 0.75 | 0.6004 | 2.208 | STALE | AYTU BIOPHARMA, INC | Item 5.02: executive / director departure |
| 0.4503 | 0.75 | 0.6004 | 2.208 | STALE | INVESTAR HOLDING CORP | Item 5.02: executive / director departure |
| 0.45 | 0.75 | 0.6001 | 2.211 | STALE | FIRST WATCH RESTAURANT GROUP, INC. | Item 5.02: executive / director departure |
| 0.4499 | 0.75 | 0.5998 | 2.212 | STALE | BALDWIN INSURANCE GROUP, INC. | Item 5.02: executive / director departure |
| 0.4496 | 0.75 | 0.5995 | 2.215 | STALE | ACTINIUM PHARMACEUTICALS, INC. | Item 5.02: executive / director departure |
| 0.4487 | 0.75 | 0.5982 | 2.224 | STALE | PALLADYNE AI CORP. | Item 5.02: executive / director departure |
| 0.4486 | 0.75 | 0.5982 | 2.224 | STALE | NORTH EUROPEAN OIL ROYALTY TRUST | Item 5.02: executive / director departure |
| 0.4486 | 0.75 | 0.5981 | 2.224 | STALE | CIRCLE8 GROUP INC | Item 5.02: executive / director departure |
| 0.4486 | 0.75 | 0.5981 | 2.225 | STALE | RXSIGHT, INC. | Item 5.02: executive / director departure |
| 0.4475 | 0.75 | 0.5967 | 2.235 | STALE | SOLID POWER, INC. | Item 5.02: executive / director departure |
| 0.447 | 0.75 | 0.5961 | 2.239 | STALE | CARETRUST REIT, INC. | Item 5.02: executive / director departure |
| 0.447 | 0.75 | 0.5961 | 2.239 | STALE | JOHNSON CONTROLS INTERNATIONAL PLC | Item 5.02: executive / director departure |
| 0.4469 | 0.75 | 0.5959 | 2.241 | STALE | KENNAMETAL INC | Item 5.02: executive / director departure |
| 0.4468 | 0.75 | 0.5957 | 2.242 | STALE | CNA FINANCIAL CORP | Item 5.02: executive / director departure |
| 0.4467 | 0.75 | 0.5956 | 2.243 | STALE | INTEGRA LIFESCIENCES HOLDINGS CORP | Item 5.02: executive / director departure |
| 0.4466 | 0.75 | 0.5954 | 2.244 | STALE | PINNACLE WEST CAPITAL CORP | Item 5.02: executive / director departure |
| 0.4466 | 0.75 | 0.5954 | 2.244 | STALE | ARIZONA PUBLIC SERVICE CO | Item 5.02: executive / director departure |
| 0.4464 | 0.75 | 0.5952 | 2.246 | STALE | SADOT GROUP INC. | Item 5.02: executive / director departure |
| 0.4459 | 0.75 | 0.5945 | 2.251 | STALE | KKR INFRASTRUCTURE CONGLOMERATE LLC | Item 5.02: executive / director departure |
| 0.4453 | 0.75 | 0.5938 | 2.256 | STALE | DTE ENERGY CO | Item 5.02: executive / director departure |
| 0.4453 | 0.75 | 0.5938 | 2.256 | STALE | KODIAK SCIENCES INC. | Item 5.02: executive / director departure |
| 0.4453 | 0.75 | 0.5937 | 2.256 | STALE | 8-K/A - NASDAQ, INC. | Item 5.02: executive / director departure |
| 0.4453 | 0.75 | 0.5937 | 2.257 | STALE | TSCAN THERAPEUTICS, INC. | Item 5.02: executive / director departure |

Pre-refresh backup: reports/fixture_pre_refresh_20261214.json | Post: reports/fixture_post_refresh_20261214.json

