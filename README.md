# Task 4 afternoon backtest

This Python backtest runs the long-only EMA strategy for KCL-SYNTH-B. Run the following commands from the task folder with Python 3.10 or later. The backtest uses only the standard library. The tests require pytest.

```powershell
python run_backtest.py "data/batch-afternoon/KCL-SYNTH-B_30m.csv"
python -m pip install pytest
python -m pytest -v -p no:anyio
```

The supplied input is `data/batch-afternoon/KCL-SYNTH-B_30m.csv`, with columns `time,open,high,low,close,volume`. The CLI uses this file by default if the input argument is omitted. It writes both reports to the current directory and overwrites previous copies. Use `--output-dir PATH` to write elsewhere. A missing or invalid input produces an error and a nonzero exit code.

## Output files

`trades.csv` contains one row per closed trade, numbered from 1 in fill order.

```csv
n,entry_time,entry_price,exit_time,exit_price,exit_reason,qty,costs,pnl
```

Times are the original IST labels of the fill bars. Prices include ₹0.40 per share of adverse slippage on each fill. Quantity is 400 shares, and `costs` contains ₹40.00 of round-trip brokerage. Prices, brokerage and net P&L use two decimal places. Exit reasons are `STOP`, `EMA_CROSS` and `END`.

`summary.json` uses these fields.

| Field | JSON format | Meaning |
|---|---|---|
| `trades` | Integer | Closed trades |
| `wins` | Integer | Trades with strictly positive net P&L |
| `win_rate_pct` | String, two decimals | Win rate as a percent, with no percent sign |
| `net_pnl` | String, two decimals | Total net P&L in rupees |
| `max_drawdown_rupees` | String, two decimals | Largest drop from a running equity peak, in rupees |
| `max_drawdown_pct` | String, two decimals | That drawdown as a percent of its starting peak, with no percent sign |
| `profit_factor` | String, three decimals or `n/a` | Total gains divided by absolute losses, or `n/a` when there are no losing trades |

Summary metrics use P&L before output formatting. Equity starts at ₹10,00,000 and changes when a trade closes.

## Strategy assumptions

EMA entry and exit signals are evaluated at bar close and fill at the next CSV bar's open, including across sessions. A fresh qualifying entry signal can occur at the close of an exit bar if the position is flat. These are the documented assumptions for organiser questions 7 and 8.

The fixed stop uses the raw entry open minus twice the signal bar's ATR(14) and is active from the entry-fill bar. A gap at or below the stop fills at the open. An intrabar touch fills at the stop if the position is still open. Any position that survives the final bar closes at its close with `END`. See [NOTES.md](NOTES.md) for stop priority and the verification steps.
