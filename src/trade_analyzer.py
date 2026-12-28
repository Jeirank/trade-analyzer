# TRADE ANALYZER

# This script reads a trading journal CSV and prints a performance report

# INPUT: CSV with columns: Date, Symbol, Side, Status, Actual R:R, Return $
# SETUP: Put the CSV in the input folder, and set its file name in the main section
# FILTERS: You can filter by side, ticker and period.
# TICKER_FILTER and SIDE_FILTER set to "ALL" means there is no filter.
# START_DATE and END_DATE should be in format m/d/yyyy

# RUN: From the main trade-analyzer folder, run: python src/trade_analyzer.py
# The report prints and is saved to output/report.txt


import csv
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"

TICKER_FILTER = "ALL"
SIDE_FILTER = "ALL"
START_DATE = datetime.strptime("9/1/2026", "%m/%d/%Y")
END_DATE = datetime.strptime("11/30/2026", "%m/%d/%Y")

#-------------------------------------------------------

# IN: The CSV's filename
# DOES: Opens the file, reads each row as a dictionary with column names as the key
# and value underneath it
# OUT: List of dictionaries, one per trade

def load_trades(filename):
  with open(filename) as t:
    rows = list(csv.DictReader(t))
  return rows

#-------------------------------------------------------

# IN: One dollar value as text
# DOES: Removes the $, commas, spaces and turns the accounting-style
# parentheses into a minus sign
# OUT: The value as a number (float)

def clean_number(text):
  text = text.replace("(", "-")
  text = text.replace("$", "")
  text = text.replace(")", "")
  text = text.strip()
  text = text.replace(",", "")
  text = float(text)
  return text

#-------------------------------------------------------

# IN: The list of trade dictionaries
# DOES: Keeps only the trades that match the global variables at the top
# of the script (Ticker, Side, Date) "ALL" considers all trades, so they are
# not filtered
# OUT: The list of trades (dictionaries) that passed

def filter_trades(trades):
  trades_that_passed = []
  for t in trades:
    if TICKER_FILTER != "ALL" and TICKER_FILTER != (t["Symbol"]):
      continue
    if SIDE_FILTER != "ALL" and SIDE_FILTER != (t["Side"]):
      continue
    if START_DATE > datetime.strptime(t["Date"], ("%m/%d/%Y")) or datetime.strptime(t["Date"], ("%m/%d/%Y")) > END_DATE:
      continue
    trades_that_passed.append(t)
  return trades_that_passed

#-------------------------------------------------------

# IN: A list of trade dictionaries
# DOES: Sorts them into lists and calculates statistics like win rate, expectancy, total R
# OUT: Returns "stats", dictionary of all statistics

def overview_stats(filtered):
  win_r = []
  win_pnl = []
  loss_r = []
  loss_pnl = []
  for trade in filtered:
    r = float(trade["Actual R:R"])
    pnl = clean_number(trade["Return $"])
    if trade["Status"] == "WIN":
      win_r.append(r)
      win_pnl.append(pnl)
    if trade["Status"] == "LOSS":
      loss_r.append(r)
      loss_pnl.append(pnl)

  trade_count = len(filtered)
  if trade_count == 0:
    return None

  win_count = len(win_r)
  if win_count > 0:
    avg_win_r = sum(win_r) / win_count
    avg_win_pnl = sum(win_pnl) / len(win_pnl)
  else:
    avg_win_r = None
    avg_win_pnl = None

  loss_count = len(loss_r)
  if loss_count > 0:
    avg_loss_r = sum(loss_r) / loss_count
    avg_loss_pnl = sum(loss_pnl) / len(loss_pnl)
  else:
    avg_loss_r  = None
    avg_loss_pnl = None

  win_rate = win_count / trade_count
  total_r = sum(win_r) + sum(loss_r)
  total_pnl = sum(win_pnl) + sum(loss_pnl)
  expectancy = total_pnl / trade_count

  if loss_count > 0:
    profit_factor_r = abs(sum(win_r)) / abs(sum(loss_r))
    profit_factor_pnl = abs(sum(win_pnl)) / abs(sum(loss_pnl))
  else:
    profit_factor_r = None
    profit_factor_pnl = None

  if loss_count > 0 and win_count > 0:
    breakeven_winrate = abs(avg_loss_r) / (avg_win_r + abs(avg_loss_r))
  else:
     breakeven_winrate = None

  stats = {
      "trades": trade_count,
      "wins": win_count,
      "losses": loss_count,
      "win_rate": win_rate,
      "breakeven_wr": breakeven_winrate,
      "average_win_r": avg_win_r,
      "average_loss_r": avg_loss_r,
      "average_win_pnl": avg_win_pnl,
      "average_loss_pnl": avg_loss_pnl,
      "expectancy": expectancy,
      "profit_factor_in_r_terms": profit_factor_r,
      "profit_factor_in_pnl_terms": profit_factor_pnl,
      "total_r": total_r,
      "total_pnl": total_pnl
  }

  return stats

#-------------------------------------------------------

# IN: The list of filtered trade dictionaries
# DOES: Splits them into longs and shorts, and runs those lists of dictionaries on
# the calculation function above
# OUT: Two stats dictionaries, for each side of stats

def side_breakdown(filtered):
  longs = []
  shorts = []
  for t in filtered:
    if t["Side"] == "LONG":
      longs.append(t)
    if t["Side"] == "SHORT":
      shorts.append(t)

  long_stats = overview_stats(longs)
  short_stats = overview_stats(shorts)

  return long_stats, short_stats

#-------------------------------------------------------

# IN: The list of filtered trade dictionaries
# DOES: Finds the trades with the best and worst R, and the best and worst P&L
# OUT: 4 entire trade dictionaries, or None if the filters let no trades through

def largest_win_loss(filtered):

  if len(filtered) == 0:
    return None

  best_win_r = filtered[0]
  best_win_pnl = filtered[0]
  worst_loss_r = filtered[0]
  worst_loss_pnl = filtered[0]
  for f in filtered:
    if float(f["Actual R:R"]) > float(best_win_r["Actual R:R"]):
      best_win_r = f
    if float(f["Actual R:R"]) < float(worst_loss_r["Actual R:R"]):
      worst_loss_r = f
    if clean_number(f["Return $"]) > clean_number(best_win_pnl["Return $"]):
      best_win_pnl = f
    if clean_number(f["Return $"]) < clean_number(worst_loss_pnl["Return $"]):
      worst_loss_pnl = f

  return best_win_r, best_win_pnl, worst_loss_r, worst_loss_pnl

#-------------------------------------------------------

# IN: The list of filtered trade dictionaries
# DOES: Groups trades by ticker, then runs the stats calculation function on each one
# OUT: A dictionary of each ticker, the tickers stats

def ticker_breakdown(filtered):

  ticker_groups = {}

  for f in filtered:
    ticker = f["Symbol"]

    if ticker not in ticker_groups:
      ticker_groups[ticker] = []
    ticker_groups[ticker].append(f)

  ticker_stats = {}

  for ticker, trades_list in ticker_groups.items():
    ticker_stats[ticker] = overview_stats(trades_list)

  return ticker_stats

#-------------------------------------------------------

# IN: The list of filtered trade dictionaries
# DOES: Tracks the running total of P&L, and finds the largest drop from any peak
# OUT: Returns the largest drop from any peak (drawdown)

def max_drawdown(filtered):
  cumulative_pnl_over_period = 0
  peak_pnl = 0
  max_draw_down = 0

  for f in filtered:
    cumulative_pnl_over_period = cumulative_pnl_over_period + clean_number(f["Return $"])
    if cumulative_pnl_over_period > peak_pnl:
      peak_pnl = cumulative_pnl_over_period

    drop = cumulative_pnl_over_period - peak_pnl

    if drop < max_draw_down:
      max_draw_down = drop

  return max_draw_down


#-------------------------------------------------------

# IN: A value, or None if the stat does not exist and the format code (.2f)
# DOES: Returns "n/a" if the value is None; otherwise formats the value
# with the code
# OUT: The corrected text "n/a" or the formatted number

def formaat(value, code):
  if value is None:
    return "n/a"
  return format(value, code)

#-------------------------------------------------------

# IN: All the calculated stats from before, as arguments
# DOES: Formats the report with fstrings, has guards so that there is no error
# of formatting a None value as a number
# OUT: The full report as one string of text

def build_report(overview, long_stats, short_stats, best_r, best_pnl, worst_r, worst_pnl, ticker_stats, drawdown):
  report = ""

  date_range = START_DATE.strftime("%m/%d/%Y") + " - " + END_DATE.strftime("%m/%d/%Y")
  filters_text = f"Ticker: {TICKER_FILTER}   Side: {SIDE_FILTER}   Trades: {overview['trades']}"

  report += "+" + "=" * 54 + "+\n"
  report += "| " + f"{'TRADE ANALYSIS':<20}{date_range:>32}" + " |\n"
  report += "| " + f"{filters_text:<52}" + " |\n"
  report += "+" + "=" * 54 + "+\n\n"

  report += "+" + "-" * 18 + "+" + "-" * 17 + "+" + "-" * 17 + "+\n"
  report += "| " + f"{'Expectancy ($)':<17}" + "| " + f"{'Total P&L ($)':<16}" + "| " + f"{'Drawdown ($)':<16}" + "|\n"
  report += "| " + f"{overview['expectancy']:<+17.2f}" + "| " + f"{overview['total_pnl']:<+16.2f}" + "| " + f"{drawdown:<+16.2f}" + "|\n"
  report += "+" + "-" * 18 + "+" + "-" * 17 + "+" + "-" * 17 + "+\n"
  report += "| " + f"{'Win rate':<17}" + "| " + f"{'Prof Factor (R)':<16}" + "| " + f"{'Total R':<16}" + "|\n"
  report += "| " + f"{overview['win_rate']:<17.1%}" + "| " + f"{formaat(overview['profit_factor_in_r_terms'], '.2f'):<16}" + "| " + f"{overview['total_r']:<+16.2f}" + "|\n"
  report += "+" + "-" * 18 + "+" + "-" * 17 + "+" + "-" * 17 + "+\n\n"

  report += " DETAILS\n"
  report += " " + "-" * 54 + "\n"
  report += " " + f"{'Wins / Losses ':.<22}" + " " + f"{overview['wins']} / {overview['losses']}" + "\n"
  report += " " + f"{'Breakeven win rate ':.<22}" + " " + formaat(overview['breakeven_wr'], '.1%') + "\n"
  report += " " + f"{'Avg win (R) ':.<22}" + " " + formaat(overview['average_win_r'], '+.2f') + "\n"
  report += " " + f"{'Avg loss (R) ':.<22}" + " " + formaat(overview['average_loss_r'], '+.2f') + "\n"
  report += " " + f"{'Avg win ($) ':.<22}" + " " + formaat(overview['average_win_pnl'], '+.2f') + "\n"
  report += " " + f"{'Avg loss ($) ':.<22}" + " " + formaat(overview['average_loss_pnl'], '+.2f') + "\n"
  report += " " + f"{'Profit factor ($) ':.<22}" + " " + formaat(overview['profit_factor_in_pnl_terms'], '.2f') + "\n\n"

  report += " LONGS vs SHORTS\n"
  report += " " + "-" * 54 + "\n"
  report += " " + f"{'Side':<7}{'Trades':>7}{'Win %':>8}{'Exp ($)':>9}{'Total R':>11}{'P&L ($)':>10}" + "\n"

  if long_stats is None:
    report += " " + f"{'LONG':<7}{'No Trades':>7}" + "\n"
  else:
    report += " " + f"{'LONG':<7}{long_stats['trades']:>7}{long_stats['win_rate']:>8.1%}{long_stats['expectancy']:>+9.2f}{long_stats['total_r']:>+11.2f}{long_stats['total_pnl']:>+10.2f}" + "\n"

  if short_stats is None:
    report += " " + f"{'SHORT':<7}{'No Trades':>7}" + "\n\n"
  else:
    report += " " + f"{'SHORT':<7}{short_stats['trades']:>7}{short_stats['win_rate']:>8.1%}{short_stats['expectancy']:>+9.2f}{short_stats['total_r']:>+11.2f}{short_stats['total_pnl']:>+10.2f}" + "\n\n"

  report += " RECORDS\n"
  report += " " + "-" * 54 + "\n"
  report += " " + f"{'':<11}{'Date':<8}{'Ticker':<8}{'Side':<7}{'R':>8}{'P&L ($)':>10}" + "\n"
  report += " " + f"{'Best R':<11}{datetime.strptime(best_r['Date'], '%m/%d/%Y').strftime('%m/%d'):<8}{best_r['Symbol']:<8}{best_r['Side']:<7}{float(best_r['Actual R:R']):>+8.2f}{clean_number(best_r['Return $']):>+10.2f}" + "\n"
  report += " " + f"{'Worst R':<11}{datetime.strptime(worst_r['Date'], '%m/%d/%Y').strftime('%m/%d'):<8}{worst_r['Symbol']:<8}{worst_r['Side']:<7}{float(worst_r['Actual R:R']):>+8.2f}{clean_number(worst_r['Return $']):>+10.2f}" + "\n"
  report += " " + f"{'Best $':<11}{datetime.strptime(best_pnl['Date'], '%m/%d/%Y').strftime('%m/%d'):<8}{best_pnl['Symbol']:<8}{best_pnl['Side']:<7}{float(best_pnl['Actual R:R']):>+8.2f}{clean_number(best_pnl['Return $']):>+10.2f}" + "\n"
  report += " " + f"{'Worst $':<11}{datetime.strptime(worst_pnl['Date'], '%m/%d/%Y').strftime('%m/%d'):<8}{worst_pnl['Symbol']:<8}{worst_pnl['Side']:<7}{float(worst_pnl['Actual R:R']):>+8.2f}{clean_number(worst_pnl['Return $']):>+10.2f}" + "\n\n"

  report += " BY TICKER\n"
  report += " " + "-" * 54 + "\n"
  report += " " + f"{'Ticker':<8}{'Trades':>7}{'Win %':>8}{'Total R':>11}{'P&L ($)':>10}" + "\n"
  sorted_tickers = sorted(ticker_stats.items(), key=lambda item: item[1]['total_r'], reverse=True)
  for ticker, stats in sorted_tickers:
    report += " " + f"{ticker:<8}{stats['trades']:>7}{stats['win_rate']:>8.1%}{stats['total_r']:>+11.2f}{stats['total_pnl']:>+10.2f}" + "\n"

  return report

#-------------------------------------------------------

# IN: Takes the report text from build_report
# DOES: Writes the text to report.txt, replacing the file each time we run
# OUT: report.txt in the output folder

def save_report(report):
  OUTPUT_DIR.mkdir(exist_ok=True)
  with open(OUTPUT_DIR / "report.txt", "w", encoding="utf-8") as f:
    f.write(report)

#-------------------------------------------------------

# Runs everything in order

trades = load_trades(INPUT_DIR / "sample_trades.csv")
filtered = filter_trades(trades)

if len(filtered) == 0:
  print("No trades matched these filters.")
else:
  overview = overview_stats(filtered)
  long_stats, short_stats = side_breakdown(filtered)
  best_r, best_pnl, worst_r, worst_pnl = largest_win_loss(filtered)
  ticker_stats = ticker_breakdown(filtered)
  drawdown = max_drawdown(filtered)

  report = build_report(overview, long_stats, short_stats, best_r, best_pnl, worst_r, worst_pnl, ticker_stats, drawdown)

  save_report(report)
  print(report)

#-------------------------------------------------------
