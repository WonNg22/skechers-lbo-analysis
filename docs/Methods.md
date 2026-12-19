# Source register and methodology

## Source map

| Evidence | Model location | Where to verify |
|---|---|---|
| 2020–21 income and cash flow data | data/history.csv | [FY2022 10-K](https://www.sec.gov/Archives/edgar/data/1065837/000156459023002740/skx-10k_20221231.htm), consolidated earnings and cash flows |
| 2022–24 data and entry balances | data/history.csv and inputs.json | [FY2024 report](https://www.sec.gov/Archives/edgar/data/1065837/000095017025052089/skx_ars_2024_10k_wrap.pdf), consolidated balance sheets, earnings, cash flows and liquidity discussion |
| $63 cash alternative | inputs.json, offer | [May 5 announcement](https://about.skechers.com/press-release/skechers-agrees-to-be-acquired-by-3g-capital) |
| 2025–29 projections, partial-year cash flow, financing, peer multiples and precedents | data/management.csv, peers.csv, deals.csv and Liquidity | [SEC 424B3](https://www.sec.gov/Archives/edgar/data/2066659/000110465925074177/tm2516935-9_424b3.htm), management projections and footnote 4, Greenhill analysis and debt financing |
| Transaction completion | Context only | [September 12 announcement](https://about.skechers.com/press-release/3g-capital-completes-acquisition-of-skechers) |

The filing amounts in thousands are divided by 1,000. Money and shares are in millions, prices in USD per share. Capex is a positive use of cash. FY2024 history overlaps with inputs.json and is reconciled on build. Management rounded individual figures, so projected cash flows can differ slightly from recomputed line items. Liquidity row 14 displays the residual. The 2025E and 2026E trading multiples use May 2 share prices. Peer and precedent estimates use December balances and basic shares for consistency with entry. Greenhill's own output used March balances and diluted shares.

## Cash-flow model

Entry common equity equals $63 times 149.233m basic shares. Enterprise value adds all three borrowing lines and both minority claims and subtracts cash and short-term investments. The model acquires minorities at book value to capture consolidated cash flows, assumes rent remains in EBIT, and expenses fees equal to 2% of common equity. It retains $300m throughout, excludes that reserve from exit proceeds and assumes no dividend or exit fee. This treatment is conservative relative to crediting all exit cash.

Opening debt equals 4.5× EBITDA. Junior debt is 1×, priced 225 bp above senior. The two rates solve for an initial blended rate of 8%. Interest uses opening principal. Annual cash surplus first retires senior principal, then junior. The remaining surplus accumulates. Any negative excess invalidates returns, even if a later year recovers. The engine retains intermediate arithmetic for debugging. Always check the gap flag before using an IRR. The downside proxy reduces every year's EBITDA margin by 1.5 percentage points to represent unrecovered sourcing costs. It is not a measured tariff effect.

The balance sheet holds other assets and liabilities constant, excludes new purchase accounting tax effects, retains existing goodwill and adds the excess purchase price over consolidated book net assets. Opening equity deducts expensed fees. Net PP&E evolves by capex less D&A. Trade receivables plus inventory less payables stay proportional to revenue. D&A follows the FY2024 sales ratio. Tax equals 25% of positive pretax income without loss carryforwards, limitation on interest deductions or international differences.

Standalone DCF uses year-end cash flow and the Gordon growth formula. WACC combines 80% equity at 4.3% + 1.15 × 5.5% and 20% debt at 7% before tax. These are illustrative long-run inputs. Excel solves the implied margin from the linear margin ramp under positive EBIT. Python solves by bisection. The sponsor ceiling discounts equity proceeds by the hurdle, adds fixed borrowing and usable liquidity, subtracts refinancing and minority claims, then divides by shares and the fee factor.

## Risk experiments

- **Factorial grid.** Three levels each of growth, final margin, leverage, opening rate, capex intensity and exit EV/EBITDA. The 729 rows have no probability weights.
- **Parametric draws.** Python random seed 42. A single draw sets a five-year path. Sales growth and terminal margin have Gaussian shocks with standard deviations of 3 and 1.5 percentage points, correlation 0.4, means 6% and 13%, clipped to [−4%,16%] and [7%,19%]. Independent symmetric triangular draws span 6–10% loan costs, 3–5% capex and 6–11× exits. Opening leverage stays fixed at 4.5×. Output credit.csv flags any closing leverage above 5× or coverage below 2×. These are analyst tests. The 29.11% hurdle frequency counts all 10,000 paths in the denominator. Funded IRR quantiles exclude 94 shortfalls.
- **Historical robustness check.** Resample five joint observations with replacement from 2021–24 for each path. Center the average annual growth, margin and capex at their four-year means and apply the deviations to the base. Keep the same rate and exit distributions. This preserves some co-movement while averaging shocks over five years. It yields 26.41% at the hurdle and 162 unfunded paths. Four observations include the pandemic recovery and cannot validate tail probabilities.
- **Interpretation.** Both runs describe model assumptions. Neither estimates the probability of bankruptcy. Annual testing misses intra-year shortfalls and emergency borrowing. A more complete lender analysis needs monthly working capital, restricted cash, borrowing bases, hedges and contract-specific remedies.

## Output dictionary

- base.csv holds annual USD millions, coverage and closing leverage. Positive costs are deductions.
- scenarios.csv contains percentage-point inputs and returns, multiples, funding gaps and a maximum bid. Empty return fields identify unfunded cases.
- credit.csv contains one row per parametric draw. A credit flag of 1 means at least one failed ratio test. A positive gap is independent of this flag.
- research.sqlite contains history, management, peers, deals and a ratios view. See ratios.sql.
- research.json contains decimal rates for WACC and historical hit rate, percentage points for parametric hit rate, IRR and reverse margin, and currency amounts for the bridge. Refer to model.fields for the order inside annual arrays.
