# Task 4 notes

## Plan

1. Read and validate the afternoon OHLCV file.
2. Implement the handout's SMA-seeded EMA and Wilder RSI and ATR. Verify their first defined values.
3. Walk the bars in order, fill pending orders, apply the fixed stop and detect close-based signals.
4. Apply slippage and brokerage. Calculate summary metrics from unrounded closed trades.
5. Check the trades against a separate calculation, test edge cases and input errors, and compare two runs byte for byte.

## Questions and assumptions

- Do entry and EMA-cross exit orders fill at the signal close or the next open? No organiser answer was available. Used the next bar's open for both. The handout describes orders that can remain unfilled at the end, and the signal uses the final values of its bar.
- Can a bar that closes a position also generate a new entry signal? Used the handout's flat-at-the-close rule. A fresh qualifying cross on that close may queue an order for the next open.
- On an entry-fill bar, the fixed stop is already active because that bar follows the signal bar. A protective stop through the open takes precedence over a queued EMA exit. Otherwise a queued EMA exit fills at the open before any intrabar low.
- Times in the output are the input bar labels, in IST. The prices are synthetic and timing is based on consecutive CSV rows, including across sessions.
- When there are no trades, win rate is 0.00%. When there are no losing trades, profit factor is n/a.
