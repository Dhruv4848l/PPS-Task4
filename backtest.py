"""Run the Task 4 afternoon strategy on bars in chronological order."""

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal
from typing import Literal

from indicators import atr, ema, rsi

SLIPPAGE_PER_SHARE = Decimal("0.40")
TRADE_QUANTITY = 400
BROKERAGE_PER_ORDER = 20


@dataclass(frozen=True)
class Bar:
    time: str
    open: float
    high: float
    low: float
    close: float


@dataclass(frozen=True)
class Trade:
    """A closed trade with raw execution prices and derived net results."""

    entry_time: str
    entry_price: float
    exit_time: str
    exit_price: float
    exit_reason: Literal["STOP", "EMA_CROSS", "END"]

    @property
    def adjusted_entry_price(self) -> Decimal:
        return Decimal(str(self.entry_price)) + SLIPPAGE_PER_SHARE

    @property
    def adjusted_exit_price(self) -> Decimal:
        return Decimal(str(self.exit_price)) - SLIPPAGE_PER_SHARE

    @property
    def qty(self) -> int:
        return TRADE_QUANTITY

    @property
    def costs(self) -> int:
        return 2 * BROKERAGE_PER_ORDER

    @property
    def pnl(self) -> Decimal:
        return (self.adjusted_exit_price - self.adjusted_entry_price) * self.qty - self.costs


def run_backtest(bars: Sequence[Bar]) -> list[Trade]:
    """Return closed long trades in fill order, with costs available on each trade."""
    closes = [bar.close for bar in bars]
    fast = ema(closes, 10)
    slow = ema(closes, 30)
    rsi_values = rsi(closes, 14)
    atr_values = atr([bar.high for bar in bars], [bar.low for bar in bars], closes, 14)

    trades: list[Trade] = []
    entry: Bar | None = None
    stop = 0.0
    pending_entry_atr: float | None = None
    pending_exit = False

    for index, bar in enumerate(bars):
        if pending_entry_atr is not None:
            entry = bar
            stop = bar.open - 2 * pending_entry_atr
            pending_entry_atr = None

        last_bar = index == len(bars) - 1
        if entry is not None:
            trade = _check_exit(entry, bar, stop, pending_exit, last_bar)
            if trade is not None:
                trades.append(trade)
                entry = None
                pending_exit = False

        if index == 0 or last_bar:
            continue

        previous_fast, current_fast = fast[index - 1], fast[index]
        previous_slow, current_slow = slow[index - 1], slow[index]
        if (
            previous_fast is None or current_fast is None
            or previous_slow is None or current_slow is None
        ):
            continue

        if entry is not None:
            pending_exit = previous_fast >= previous_slow and current_fast < current_slow
        elif previous_fast <= previous_slow and current_fast > current_slow:
            signal_rsi = rsi_values[index]
            signal_atr = atr_values[index]
            if (
                signal_rsi is not None and signal_rsi > 55
                and signal_atr is not None
                and rsi_values[index - 1] is not None
                and atr_values[index - 1] is not None
            ):
                pending_entry_atr = signal_atr

    return trades


def _check_exit(
    entry: Bar, bar: Bar, stop: float, pending_exit: bool, last_bar: bool
) -> Trade | None:
    # A gap can trigger the stop at the open before a queued exit fills.
    if bar.open <= stop:
        return Trade(entry.time, entry.open, bar.time, bar.open, "STOP")
    if pending_exit:
        return Trade(entry.time, entry.open, bar.time, bar.open, "EMA_CROSS")
    if bar.low <= stop:
        return Trade(entry.time, entry.open, bar.time, stop, "STOP")
    if last_bar:
        return Trade(entry.time, entry.open, bar.time, bar.close, "END")
    return None
