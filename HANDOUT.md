# Task 4: Rules to code

Kestrel Code Labs builds TradingView indicators, strategies and backtests for traders.
A client sends trading rules in plain English. We turn them into code that does exactly what the rules say.

## What to build

A program in Python that:

1. Reads the price file for your batch.
2. Runs the strategy in `data/batch-<your batch>/STRATEGY.md`, with the costs and size given there.
3. Lists every trade.
4. Reports the results.

Do not use Pine Script for this task. Pine cannot read a CSV file.

Use a coding agent. We watch how you use it.

## What we give you

| File | What it is |
|---|---|
| `HANDOUT.md` | This file. Common definitions and the score table. |
| `AGENT-SETUP-PROMPT.md` | Paste this into your coding agent first. It sets up git and the prompt log. |
| `data/batch-<your batch>/STRATEGY.md` | The strategy rules, position size, capital and costs for your batch. |
| `data/batch-<your batch>/<SYMBOL>_30m.csv` | 30-minute OHLCV bars for one fake symbol. |

Price file notes:

- Columns: `time,open,high,low,close,volume`.
- `time` is the start of the bar, Indian time (IST).
- Trading days only. Each day has 13 bars, from 09:15 to 15:30. The last bar of each day is 15:15 to 15:30.
- Rows are in time order. The file is clean.

## What you hand in

1. Your code and a short `README.md`: how to run it, and what it writes.
2. `trades.csv`, one row per trade, with these columns:
   `n, entry_time, entry_price, exit_time, exit_price, exit_reason, qty, costs, pnl`
   - `entry_time`, `exit_time`: the time stamp of the bar where the fill happens.
   - `entry_price`, `exit_price`: the fill price after slippage, 2 decimals.
   - `exit_reason`: `STOP`, `EMA_CROSS` or `END`.
   - `costs`: brokerage for both orders of the trade.
   - `pnl`: profit or loss in rupees after all costs.
3. `summary.txt` or `summary.json`: number of trades, wins, win rate, net P&L, max drawdown (₹ and %), profit factor. Write rupees and % with 2 decimals and profit factor with 3. Write max drawdown as a positive number.
4. `NOTES.md`: the plan you gave the agent, the assumptions you made, the questions you asked, what you tested, and one place where the agent was wrong and how you found it.
5. `agent-log/` and the `.git` folder (see "Your coding agent's record").

## Common definitions (both batches)

**Plain words.** Long = you buy first and sell later; you gain when the price rises. Position = the units you hold now. Fill = your order is done; the fill price is the price you got. Stop = a sell order that fills when the price falls to a set level, to limit the loss. Slippage = the gap between the price you wanted and the price you got. Brokerage = the broker's fee for each order.

Bar 0 is the first row of the file. Use full precision for all numbers. Do not round indicator values, fills or P&L inside the calculation. Round only when you write the output.

**EMA(n).** `alpha = 2 / (n + 1)`. The first EMA value is at bar `n - 1`: the simple average of the closes of bars `0` to `n - 1`. After that: `EMA[t] = alpha * close[t] + (1 - alpha) * EMA[t-1]`.

**RSI(n), Wilder.** For each bar `t >= 1`: `change = close[t] - close[t-1]`, `gain = max(change, 0)`, `loss = max(-change, 0)`. The first average gain and average loss are at bar `n`: the simple average of the gains (losses) of bars `1` to `n`. After that: `avg[t] = (avg[t-1] * (n - 1) + value[t]) / n`. `RSI = 100 - 100 / (1 + avg_gain / avg_loss)`. If `avg_loss` is 0, RSI is 100.

**ATR(n), Wilder.** True range of bar 0 is `high - low`. For `t >= 1`: `TR = max(high - low, abs(high - close[t-1]), abs(low - close[t-1]))`. The first ATR is at bar `n - 1`: the simple average of TR of bars `0` to `n - 1`. After that: `ATR[t] = (ATR[t-1] * (n - 1) + TR[t]) / n`.

These three match TradingView's `ta.ema`, `ta.rsi` and `ta.atr`.

**Cross.** The fast EMA crosses above the slow EMA at bar `t` when `fast[t-1] <= slow[t-1]` and `fast[t] > slow[t]`. It crosses below when `fast[t-1] >= slow[t-1]` and `fast[t] < slow[t]`. A bar cannot give a signal if any indicator it needs is not yet defined on that bar or on the bar before it.

**Signal bar.** The bar on which all the entry conditions are true, using that bar's final values.

**Positions.** Long only. One position at a time. An entry signal counts only if no position is open at the close of the signal bar.

**Stop.** Stop level = the price of your entry fill before slippage is added, minus the ATR multiple times ATR(14) of the signal bar. The stop does not move. Check it on every bar after the signal bar while the position is open:
- If the bar opens at or below the stop, the stop is filled at that bar's open.
- Otherwise, if the bar's low is at or below the stop, the stop is filled at the stop level.
- If the stop is hit on a bar where the fast EMA also crosses below the slow EMA, the exit is the stop (`STOP`).

**End of data.** A position still open after the last bar is closed at the close of the last bar. Exit reason `END`. An order that cannot fill before the file ends does not fill.

**Slippage.** Every fill moves against you: buys fill higher, sells fill lower. This includes stop fills and the `END` close.

**Brokerage.** Charged on each order (entry and exit). Fill value = fill price after slippage × quantity.

**P&L per trade.** `(exit fill - entry fill) * qty - entry brokerage - exit brokerage`.

**Metrics.**
- Win: a trade with P&L after costs above 0. Win rate = wins / trades, in %.
- Profit factor = sum of P&L of winning trades / absolute sum of P&L of losing trades. If there are no losing trades, write `n/a`.
- Equity = starting capital + P&L of all closed trades so far, measured after each trade closes. Max drawdown = the largest fall from a running peak of equity (the starting capital counts as the first peak), in ₹. Max drawdown % = that fall / the peak it fell from × 100.

## Your coding agent's record

We read how you prompted your coding agent. Set this up before you start.

1. Open `AGENT-SETUP-PROMPT.md`. Paste its text into your coding agent as your first message. The agent then sets up git and logs each of your messages in `agent-log/PROMPTS.md`. Each time a piece of work is done, it makes a commit that lists the prompts behind that work.
2. Do not edit `agent-log/` yourself.
3. At the end, save your agent's full chat into `agent-log/`. In Claude Code, use `/export`. In other agents, use their export option, or copy the whole chat into `agent-log/chat.md`.
4. Make a last commit. Hand in the whole folder, with the `.git` folder in it.

## Rules

- Plan before you code. Keep the plan you gave the agent.
- Read what the agent writes. You own the result, not the agent.
- If a rule is unclear to you, ask us. If you do not ask, write down the choice you made and why.
- A re-run on the same file must give the same output. Overwrite output files; do not append to them.
- Log errors (for example, a missing file or a bad row) with a clear message.
- Write at least one test.
- No API keys or passwords in code. Read them from an environment variable if you need one.

## Score (10 points)

| Area | What we check | Points |
|---|---|---|
| Core result | EMA, RSI and ATR computed as defined | 1 |
| Core result | Trade list matches our trade list | 3 |
| Core result | Costs and slippage applied as defined | 1 |
| Core result | Win rate, max drawdown and profit factor correct for your trade list | 1 |
| Core result | Trade list and summary complete, in the format asked | 1 |
| Engineering basics | Re-run gives the same result; errors are logged | 1 |
| Engineering basics | At least one test; assumptions written down | 1 |
| Coding-agent use | Planned first; read the agent's output and corrected it at least once | 1 |
| **Total** | | **10** |
