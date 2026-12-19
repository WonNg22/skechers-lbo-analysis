# Skechers at $63 | A five-year take-private analysis

**Would a $63 bid earn a 20% return?** The base case yields a 15.71% annualized return and 2.07× invested capital. The estimated maximum bid is $57.94 at 4.5× entry leverage, 6% annual sales growth, a 13% terminal EBITDA margin and an 8.5× exit. The difference between sponsor affordability and a seller's valuation is the central question.

![Sponsor IRR for three operating cases versus the 20% hurdle](docs/returns.svg)

**Liquidity risk** emerges in the cash flow forecast. In a 10,000-path experiment, 94 paths run short of cash. Of those, 64 pass both leverage and interest coverage screens in every year. Coverage alone misses cash tied up in inventory and investment. These are conditional model results from a historical teaching case.

## Start here

| File | Purpose |
|---|---|
| [Committee PDF](output/Committee.pdf) or [PowerPoint](output/Committee.pptx) | Eight-slide investment committee presentation |
| [Excel](output/Skechers.xlsx) | Open Decision, then change Drivers C5 to Downside or Upside |
| [Dashboard](output/Skechers.html) | Download and open locally in a browser. Six controls update sponsor returns across 729 scenarios |
| [Investment memo](docs/Memo.md) | Thesis, risk and terms for reconsideration |
| [Methods](docs/Methods.md) | Source map, calculations, simulation design and exclusions |
| [Checks](output/validation.txt) | Reconciliation and regression results |

## Reproduce

Use Python 3.10+ from the repository root. All Python calculations use the standard library. No network or API key is needed.

~~~bash
python research.py
python -m unittest -v
python verify.py
~~~

The first command rebuilds SQLite, both simulations, valuation outputs and the dashboard. The last checks the saved spreadsheet against Python for the original inputs. Restore the snapshot before running regression tests. For a new scenario in Python, use the following example.

~~~python
from model import underwrite
case = underwrite(g=6, margin=13, leverage=4.5, rate=10, capex=4, multiple=8.5, tariff=1.5)
print(case["gap"])  # USD millions
~~~

Use Node.js 22+ for the optional dashboard test with simulated controls.

~~~bash
node test_dashboard.cjs
~~~

Excel and the committee PDF are reference outputs. Changing the Excel inputs updates the workbook only. The Python model uses the original inputs. Run research.py to generate the SQLite database, scenario files and credit.csv locally.

### SQL example

~~~python
import sqlite3
with sqlite3.connect('output/research.sqlite') as db:
    print(db.execute('SELECT year, ROUND(100*margin,2), ROUND(cash_after_capex,1) FROM ratios ORDER BY year').fetchall())
~~~

### Optional SEC audit

Run `python pipeline.py --contact "Your Name your-real-email"` with a valid identifying email and internet access, or pass `--cache path/to/companyfacts.json` for an existing SEC Company Facts download. A single request retrieves annual facts for CIK 0001065837. The script retains exact calendar-year 10-K durations filed before May 5, 2025 and outputs accession numbers and exceptions. Missing tags or differing figures require review. It never overwrites curated inputs. The live API route was not verified in the build environment. The parser was exercised with a test fixture. Core results use manually verified filing tables.

### Scope

Historical scenario research for discussion. The five-year forecast is an analyst exercise on December 2024 balances. Later public merger disclosures supply context. The model does not estimate realized 3G Capital results. Built with AI assistance. No proprietary employer information was used.
