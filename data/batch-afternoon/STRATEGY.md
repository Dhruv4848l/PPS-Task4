# Strategy: afternoon batch

Client: a positional trader. Instrument: **KCL-SYNTH-B**, a fake stock.

Price file: `KCL-SYNTH-B_30m.csv` (30-minute bars, 2023-08-01 09:15 to 2024-09-23 15:15, 3,640 bars).

## The client's rules

- Only go long.
- Enter when the 10-period EMA crosses above the 30-period EMA (a cross as defined in `HANDOUT.md`, not just "is above"), with RSI(14) over 55 (strictly greater) on that bar.
- Protective stop: 2 × ATR(14) under the entry price.
- Close the trade when the 10 EMA crosses back below the 30 EMA, or at the stop.

Indicators are on the close. Use the definitions in `HANDOUT.md`.

## Size and capital

- 400 shares per trade.
- Starting capital for the drawdown: ₹10,00,000.

## Costs

- Brokerage: flat ₹20 per order (₹20 to enter, ₹20 to exit).
- Slippage: ₹0.40 per share on each fill. A buy fills ₹0.40 above the price. A sell fills ₹0.40 below the price.
