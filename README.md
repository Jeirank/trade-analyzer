# Trade Analyzer
 
A Python script that reads a trading journal CSV and generates a performance report: win rate, expectancy, profit factor, drawdown, a longs vs. shorts comparison, best and worst trades, and a per-ticker breakdown.
 
I built it as a little side project to implement this in the future as my trading infrastructure to improve my workflow.
 
There are also filters for the ticker, side, and date range. It's written in plain Python (no external libraries), as part of teaching myself Python from scratch.
 
## What the report includes
 
* **Overview:** expectancy, total P&L, max drawdown, win rate, profit factor, total R
* **Details:** wins and losses, breakeven win rate, average win and loss (in R and in dollars), profit factor in dollars
* **Longs vs. shorts:** trades, win rate, expectancy, total R, and P&L for each side
* **Records:** the best and worst trades by R and by dollars
* **By ticker:** trades, win rate, total R, and P&L per ticker, sorted by total R

Open report.txt in a monospaced font (e.g. Consolas or Courier New) so the columns line up.
Stats that can't be calculated for a group (for example, an average loss when a group has no losing trades) show as `n/a` instead of causing an error.
 
## Folder structure
 
```
trade-analyzer/
├── README.md
├── src/
│   └── trade_analyzer.py    the script
├── input/
│   └── sample_trades.csv    put your CSV here
└── output/                  report.txt appears here (created on first run, replaced on every run after)
```
 
## How to run it
 
1. Install Python 3 (no extra libraries needed)
2. Put your journal CSV in the `input` folder
3. In `src/trade_analyzer.py`, in the main section at the bottom, change `"sample_trades.csv"` to your file's name
4. Set the filters at the top of the script (see below)
5. From the main `trade-analyzer` folder, run:
 
```
python src/trade_analyzer.py
```
 
The report prints to the screen and is saved to `output/report.txt`.
 
## Input format
 
The CSV needs these columns:
 
|Column|Example|Notes|
|-|-|-|
|Date|`9/15/2026`|m/d/yyyy|
|Symbol|`MSFT`||
|Side|`LONG` or `SHORT`||
|Status|`WIN` or `LOSS`||
|Actual R:R|`-1.05`|the trade's result in R|
|Return $|` $ (1.16)`|dollar P&L; accounting-style parentheses for negatives are handled|
 
## Filters
 
At the top of the script:
 
```python
TICKER_FILTER = "ALL"      # or a ticker, e.g. "MSFT"
SIDE_FILTER = "ALL"        # or "LONG" / "SHORT"
START_DATE = datetime.strptime("9/1/2026", "%m/%d/%Y")
END_DATE = datetime.strptime("11/30/2026", "%m/%d/%Y")
```
 
`"ALL"` means no filter. If no trades match, the script says so instead of producing an empty report.
 
## Sample data
 
`input/sample_trades.csv` contains 24 made-up trades, so the script can be run right away. This is the report it produces:
 
```
+======================================================+
| TRADE ANALYSIS               09/01/2026 - 11/30/2026 |
| Ticker: ALL   Side: ALL   Trades: 24                 |
+======================================================+
 
+------------------+-----------------+-----------------+
| Expectancy ($)   | Total P&L ($)   | Drawdown ($)    |
| +0.40            | +9.50           | -7.65           |
+------------------+-----------------+-----------------+
| Win rate         | Prof Factor (R) | Total R         |
| 41.7%            | 1.76            | +10.63          |
+------------------+-----------------+-----------------+
 
 DETAILS
 ------------------------------------------------------
 Wins / Losses ........ 10 / 14
 Breakeven win rate ... 28.9%
 Avg win (R) .......... +2.46
 Avg loss (R) ......... -1.00
 Avg win ($) .......... +2.71
 Avg loss ($) ......... -1.26
 Profit factor ($) .... 1.54
 
 LONGS vs SHORTS
 ------------------------------------------------------
 Side    Trades   Win %  Exp ($)    Total R   P&L ($)
 LONG        14   50.0%    +0.76     +11.85    +10.70
 SHORT       10   30.0%    -0.12      -1.22     -1.20
 
 RECORDS
 ------------------------------------------------------
            Date    Ticker  Side          R   P&L ($)
 Best R     10/13   TSLA    LONG      +3.94     +3.74
 Worst R    09/15   AMD     LONG      -1.34     -1.68
 Best $     10/14   META    LONG      +2.96     +3.82
 Worst $    09/11   AMD     SHORT     -1.17     -1.85
 
 BY TICKER
 ------------------------------------------------------
 Ticker   Trades   Win %    Total R   P&L ($)
 META          7   42.9%      +4.84     +5.24
 MSFT          6   50.0%      +3.07     +3.17
 TSLA          3   33.3%      +1.56     +0.90
 AMD           8   37.5%      +1.16     +0.19
```
 
## Key terms
 
* **R:** a trade's result measured in units of its planned risk. +2R means the trade made twice what was risked
* **Expectancy:** the average P&L per trade
* **Profit factor:** total wins divided by total losses. Above 1.0 means wins outweigh losses
* **Breakeven win rate:** the win rate needed to break even, given the average win and loss sizes
* **Max drawdown:** the largest drop in cumulative P&L from a previous peak
 
