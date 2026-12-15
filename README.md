# CurrentIQ | ERCOT CRR Trading

**Systematic electricity-market trading research for capital and execution partners.**

[Investor brief (PDF)](data/docs/currentiq-ercot-crr-investor-brief.pdf) · [Investor overview](data/docs/ercot-crr-investor-overview.md)

## Performance

January 2023 – November 2026 · 47 delivery months · Simulated USD · 3× illustration

| Net P&L | Annualized Sharpe | Maximum daily drawdown |
|---:|---:|---:|
| **$4,359,891** | **3.474** | **−$108,951** |

The record multiplies each simulated daily gain and loss by three. It does not establish that three times the volume could clear or be financed. All dates shown are historical reconstructions. No actual trading or prospective results are included.

## Cumulative P&L and drawdown

![Scaled simulation](data/docs/assets/performance.svg)

## Annual results

| Period | Net P&L | Sharpe | Maximum daily drawdown |
|---|---:|---:|---:|
| 2023 | $782,205 | 3.803 | −$90,893 |
| 2024 | $1,257,297 | 3.603 | −$87,071 |
| 2025 | $1,252,491 | 3.312 | −$93,539 |
| 2026 Jan–Nov | $1,067,897 | 3.371 | −$108,951 |
| Total | $4,359,891 | 3.474 | −$108,951 |

## Accounting and risk

Monthly congestion revenue rights are modeled at published auction prices with competing bids and limited awards. Historical endpoint eligibility is partly reconstructed. Net results include estimated fees and a settlement adjustment. Market impact, financing and overhead are excluded.

Sharpe uses monthly net dollars and sample volatility, annualized with a zero benchmark. Drawdown measures daily decline from the running peak, reset for each annual row. The total retains peaks across years. Model selection used historical data. Actual losses could exceed those shown.

[Daily](data/core/daily.csv) · [Weekly](data/core/weekly.csv) · [Monthly](data/core/monthly.csv) · [Summary](data/core/summary.csv) · [Stress](data/risk/stress.csv)

Row hashes and file checksums verify consistency. They do not prove actual awards or pre-auction timing.
