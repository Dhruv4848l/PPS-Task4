# Task 4 notes

## Plan

This is the Step 3 plan. Step 4 starts after approval.

1. Read and validate the afternoon OHLCV CSV. Process consecutive rows in timestamp order, including across sessions. Use the IST bar labels for fill timestamps. Log a bad row with its file and row number, and report a missing file with a nonzero exit code.
2. Compute the handout's SMA-seeded EMA(10) and EMA(30), and Wilder RSI(14) and ATR(14). Their first defined bars are 9, 29, 14 and 13, respectively, counting from zero. The earliest possible cross is on bar 30. Compare the indicator values against independent Excel formulas at the bars listed in Part C.
3. Process each bar in open, intrabar, then close order. Hold at most one long position. At the close, a bullish EMA cross with RSI strictly above 55 can queue an entry if flat. A bearish EMA cross can queue an exit if the position survived that bar. Use the fill and stop rules below. Close any position still open at the final close with `END`. Orders that require a bar beyond the file expire.
4. Trade 400 shares, apply ₹0.40 adverse slippage per share on every fill, and charge ₹20 brokerage per order. Calculate P&L as `(sell fill - buy fill) × 400 - ₹40`. Compute the summary from full-precision closed trades and round only when writing `trades.csv` and `summary.json`.
5. Test indicator seeds, strict RSI and cross conditions, next-open fills, stop gaps and priority, fresh signals on exit bars, final-bar handling, and drawdown. Cross-check trades and metrics with independent calculations, verify the malformed and missing CSV errors, and confirm both output files are byte-identical on a rerun. For the Excel P&L check, use full-precision fills reconstructed from the source bars and stop formula. The displayed two-decimal fills can introduce a difference greater than ₹0.01 when multiplied by 400.

## Questions and assumptions

- **Question 7, fill timing (assumption, organiser answer pending).** Evaluate EMA signals at the bar close. Fill both the EMA entry and the EMA-cross exit at the next CSV bar's open, with slippage. This uses the completed signal bar and allows an order to expire at the end of the file.
- **Question 8, entry after an exit (assumption, organiser answer pending).** An exit bar can generate a fresh entry signal if the position is flat at its close and that close has a new bullish EMA cross with RSI strictly above 55. The entry fills at the next open.
- When there are no trades, win rate is 0.00%. When there are no losing trades, profit factor is n/a.

## Stop execution and priority

- Set the fixed stop at the raw entry open minus `2 × ATR(14)` from the entry signal bar. Activate it on the entry-fill bar.
- If an open is at or below the stop while the position is active, sell at that open minus ₹0.40 and record `STOP`. Otherwise, if the position remains open and the bar's low reaches the stop, sell at the stop level minus ₹0.40 and record `STOP`.
- A stop hit takes priority over a bearish cross on that same bar. If a bearish cross on the previous bar already queued an exit, check the gap stop first at the next open. When that open is above the stop, fill the queued `EMA_CROSS` at the open minus ₹0.40. By the time the bar reaches its low, the position is already closed.

## Drawdown

Start equity and its running peak at ₹10,00,000. After each trade closes, add its unrounded net P&L to equity, update the peak, and calculate `peak − equity`. Report the largest rupee drawdown and its percentage using the peak associated with that same decline. If equal rupee drawdowns occur, use the first occurrence. If equity never falls below its peak, report both values as zero.

## Step 4 verification

`python -m pytest -v` passed all seven indicator cases. The hand-calculated cases cover EMA seeding and updates, Wilder RSI and ATR updates, ATR gaps in both directions, and RSI with zero average loss. The tests also check the strategy periods' first defined bars and short input series.

## Step 5 verification

Implemented the long-only trade loop in `backtest.py` using the Step 4 indicators. The loop returns closed trades at raw fill prices. It uses the next bar's open for EMA orders, the signal bar's ATR for the fixed stop, and the final close for any position still open. Stop and entry-after-exit rules follow the assumptions above. Slippage and brokerage are scheduled for Step 6.

`python -m pytest -v -p no:anyio` passed all 21 cases, including 14 trade-loop cases covering fill timing, RSI exactly 55, gaps and intrabar stops, stop priority, a fresh signal at the exit bar's close, and final-bar order expiry. A smoke run using the verified indicators and all 3,640 afternoon bars produced 43 non-overlapping trades, with 25 `EMA_CROSS` exits and 18 `STOP` exits. The unit tests separately cover `END`.

## Step 6 verification

Closed trades now expose adjusted buy and sell prices, quantity, brokerage and net P&L. The buy adds ₹0.40 per share, the sell subtracts ₹0.40 per share, and both orders incur ₹20 each for 400 shares. The trade loop still sets the stop from the raw entry and signal-bar ATR. Prices and P&L are calculated without explicit rounding.

`python -m pytest -v -p no:anyio` passed all 24 cases, including hand-calculated `STOP`, `EMA_CROSS` and `END` examples. The `STOP` case uses a raw buy of ₹100.125 and a raw sell of ₹96.125. With adjusted fills of ₹100.525 and ₹95.725 and ₹40 brokerage, net P&L is `(95.725 − 100.525) × 400 − 40 = −1,960.00` rupees.

The commit is pending because Git could not create `.git/index.lock` in this session. Step 7 remains pending.

## Step 7 verification

Added `run_backtest.py` to load the afternoon OHLCV CSV, preserve its IST bar labels, and write the numbered trade list and summary. The CLI reports input errors with the file and row when available. In the summary, counts are JSON integers and fixed-decimal metrics are strings so trailing zeros are preserved. Calculations use unrounded trade P&L.

`python -m pytest -v -p no:anyio` passed all 30 tests, including six new report and CLI tests. Running `python run_backtest.py "data/batch-afternoon/KCL-SYNTH-B_30m.csv"` produced `trades.csv` and `summary.json` with 43 trades, 14 wins, a 32.56% win rate, net P&L of ₹69,890.56, maximum drawdown of ₹103,286.13 (9.62%), and profit factor of 1.250. The CSV header is `n,entry_time,entry_price,exit_time,exit_price,exit_reason,qty,costs,pnl`.

The working tree contains the generated reports, runner, and tests. The commit is pending because Git could not create `.git/index.lock`. The latest commit remains `980e0ec Setup`. Step 8 is pending.

## Step 8 verification

An independent Python calculation read the original OHLCV CSV with 50-digit Decimal precision and did not import the backtest code. It seeded each EMA with the mean of its first 10 or 30 closes and applied the handout's EMA weights. It seeded the Wilder averages from 14 price changes for RSI and from 14 true ranges for ATR, then applied the 1/14 Wilder update. It reconstructed all entries and exits using the documented next-open assumptions. Indicator and stop values below are displayed rounded. Bar labels are IST.

| Trade | Preceding bar | EMA10 / EMA30 before | Signal bar | EMA10 / EMA30 at signal | RSI(14) | ATR(14) |
|---|---|---:|---|---:|---:|---:|
| 1 | 2023-08-10 10:15 | 1429.77738264 / 1430.58335768 | 2023-08-10 10:45 | 1431.13604034 / 1431.01346363 | 57.30024809 | 7.25376799 |
| 2 | 2023-08-18 13:45 | 1471.73906848 / 1471.88889315 | 2023-08-18 14:15 | 1474.73196512 / 1472.94122262 | 63.10015855 | 9.76820261 |
| 3 | 2023-08-25 09:15 | 1486.60846714 / 1487.66508670 | 2023-08-25 09:45 | 1488.71601857 / 1488.34475852 | 58.52455624 | 9.55543421 |

| Trade | Next-open entry | Raw → adjusted buy (₹) | Fixed stop (₹) | Bearish cross at close | Next-open exit | Raw → adjusted sell (₹) | Net P&L (₹) |
|---|---|---:|---:|---|---|---:|---:|
| 1 | 2023-08-10 11:15 | 1437.40 → 1437.80 | 1422.8924640198 | 2023-08-17 12:15 | 2023-08-17 12:45 | 1466.95 → 1466.55 | 11,460.00 |
| 2 | 2023-08-18 14:45 | 1488.80 → 1489.20 | 1469.2635947800 | 2023-08-23 10:45 | 2023-08-23 11:15 | 1497.95 → 1497.55 | 3,300.00 |
| 3 | 2023-08-25 10:15 | 1498.65 → 1499.05 | 1479.5391315869 | 2023-09-11 10:45 | 2023-09-11 11:15 | 1632.60 → 1632.20 | 53,220.00 |

For trades 1–3, the minimum lows while held through the bearish cross were ₹1,426.25, ₹1,484.90 and ₹1,492.25, respectively. The next opens stayed above the stops, so the exits were all `EMA_CROSS`. Each buy added ₹0.40 and each sell subtracted ₹0.40 per share. Each trade used 400 shares and ₹40.00 total brokerage. Net P&L was respectively `(1466.55 − 1437.80) × 400 − 40 = 11460.00`, `(1497.55 − 1489.20) × 400 − 40 = 3300.00` and `(1632.20 − 1499.05) × 400 − 40 = 53220.00`. All nine fields matched the respective rows in `trades.csv`.

The dataset contains five gap-stop trades (5, 8, 10, 32 and 42). For trade 5, the 2023-09-21 12:15 signal had ATR 12.30977284 and the 12:45 entry opened at ₹1,678.30. The fixed stop was ₹1,653.6804543244. The 2023-09-22 09:15 bar opened at ₹1,631.70, below the stop, so the sell used that open and adjusted to ₹1,631.30. The adjusted buy was ₹1,678.70 and net P&L after ₹40.00 brokerage was −₹19,000.00. The `STOP` row matched.

All 43 reconstructed rows matched `trades.csv` at its output precision, and all seven metrics matched `summary.json`. The unrounded calculation yielded ₹349,420.00 in gains and ₹279,529.436798140916 in absolute losses. The displayed summary was 43 trades, 14 wins, 32.56% win rate, ₹69,890.56 net P&L and 1.250 profit factor. The drawdown ran from ₹1,073,600.00 after trade 4 (2023-09-18 11:15) to ₹970,313.871511101414 after trade 14 (2023-11-20 11:15), a fall of ₹103,286.128488898586 or 9.620541029145% of that peak. The summary shows ₹103,286.13 and 9.62%.

No discrepancies required implementation changes. The notes and prompt log were updated. The commit is pending because Git could not create `.git/index.lock`. The latest commit remains `980e0ec Setup`. Step 9 is pending.

## Step 9 verification

Ran `python run_backtest.py "data/batch-afternoon/KCL-SYNTH-B_30m.csv" --output-dir $task9Output` twice with the same temporary output directory. After the first run, copied both reports to a separate snapshot directory with PowerShell `Copy-Item`. After the second run, used Python `Path.read_bytes()` and byte equality to compare each regenerated report against its snapshot and saved workspace copy. Computed SHA-256 with `hashlib.sha256`.

| Report | Size in bytes | Versus first-run snapshot | Versus workspace report | SHA-256 of all three copies |
|---|---:|---|---|---|
| `trades.csv` | 3,504 | Identical | Identical | `ced7743a616c7a36360f0c15230e8e5ce989d089266e06ca291f7cf65ac9161a` |
| `summary.json` | 181 | Identical | Identical | `abc31f2831638e9892199a5aa3f391b4c698d76aee7144bf1fc60a6db7453630` |

All four byte comparisons matched. The full suite passed all 30 tests with `python -m pytest -v -p no:anyio`.

`git diff --check` passed. The verification updated `NOTES.md` and `agent-log/PROMPTS.md`. Earlier code, tests, and reports remain untracked. The commit is pending because `git add` could not create `.git/index.lock`. The latest commit remains `980e0ec Setup`. Step 10 is pending.

## Step 10 verification

The Step 6 monetary calculation used binary floats. A raw buy of ₹100.00 and raw sell of ₹100.90 produced `-2.2737367544323206e-12` net P&L. This treated the break-even trade as a loss, displayed `-0.00` net P&L, and produced profit factor `0.000`. The new regression test failed on the exact-zero check before the correction.

Adjusted fill values, trade P&L and summary aggregation now use Decimal arithmetic. Converting raw fills through their decimal strings retains their available precision without cent rounding before summary calculations. The adjusted buy of ₹100.40 and sell of ₹100.50 now yield `(100.50 − 100.40) × 400 − 40 = 0.00` rupees, with zero wins and profit factor `n/a`. The existing sub-cent test also passed. Decimal formatting rounds exact halfway values to even at output, so the synthetic adjusted buy of ₹100.525 now displays as ₹100.52.

`python -m pytest -v -p no:anyio` passed all 31 tests. The afternoon reports were regenerated with `python run_backtest.py "data/batch-afternoon/KCL-SYNTH-B_30m.csv" --output-dir $task10Out` in a temporary directory. Both files matched their workspace copies byte for byte, and their SHA-256 hashes matched the Step 9 table.

The README records the exact commands, input, output schema and strategy assumptions. Organiser questions 7 and 8 remain documented as assumptions. EMA orders fill at the next open, and an exit bar can queue a new entry only when flat at its close with a fresh qualifying signal. The raw-entry ATR stop and next-open stop priority are as documented above.

`git diff --check` passed. The working tree holds the fix, regression test, README and notes. The latest commit remains `980e0ec Setup`. Staging was blocked in Step 9 by the read-only Git directory. The final commit and hand-in are pending Step 11.

## Step 11 hand-in status

Saved a manual copy of the visible dedicated Task 4 chat in `agent-log/chat.md` because the native transcript could not be retrieved. Reviewed the export and the 17 tracked or proposed hand-in files for task scope and common credential patterns. The file list contained only Task 4 materials and the scan found no matches. The full test suite passed all 31 tests.

Git could not create `.git/index.lock`. There are no staged changes, the working tree has uncommitted hand-in files, and the current commit is `980e0ec6f08b79c4c8f0128b782327475d65131b` (`Setup`). The final commit, private push and organiser invitation are pending.

Added root-level `.gitattributes` rules for `trades.csv` and `summary.json` to enforce LF on checkout. Both workspace reports contain LF line endings and match their Step 9 SHA-256 hashes. `git check-attr` confirmed `text` and `eol=lf` for both files, and Git's clean filter preserved the report bytes with `core.autocrlf=true`. A fresh staging attempt failed because this session still cannot create `.git/index.lock`.
