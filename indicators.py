"""Price indicators using the Task 4 handout's seed and smoothing rules."""

from collections.abc import Sequence


def ema(closes: Sequence[float], period: int) -> list[float | None]:
    """Seed the EMA with the mean of the first period closes."""
    if period < 1:
        raise ValueError("period must be positive")
    if len(closes) < period:
        return [None] * len(closes)

    values: list[float | None] = [None] * (period - 1)
    average = sum(closes[:period]) / period
    values.append(average)
    alpha = 2 / (period + 1)
    for close in closes[period:]:
        average = alpha * close + (1 - alpha) * average
        values.append(average)
    return values


def _wilder_average(values: Sequence[float], period: int) -> list[float | None]:
    if period < 1:
        raise ValueError("period must be positive")
    if len(values) < period:
        return [None] * len(values)

    averages: list[float | None] = [None] * (period - 1)
    average = sum(values[:period]) / period
    averages.append(average)
    for value in values[period:]:
        average = (average * (period - 1) + value) / period
        averages.append(average)
    return averages


def rsi(closes: Sequence[float], period: int) -> list[float | None]:
    """Calculate Wilder RSI from changes starting at bar 1."""
    changes = [close - previous for previous, close in zip(closes, closes[1:])]
    gains = _wilder_average([max(change, 0) for change in changes], period)
    losses = _wilder_average([max(-change, 0) for change in changes], period)
    result: list[float | None] = [None] if len(closes) else []
    for gain, loss in zip(gains, losses, strict=True):
        if gain is None or loss is None:
            result.append(None)
        elif loss == 0:
            result.append(100.0)
        else:
            result.append(100 - 100 / (1 + gain / loss))
    return result


def atr(
    highs: Sequence[float], lows: Sequence[float], closes: Sequence[float], period: int
) -> list[float | None]:
    """Calculate Wilder ATR, using the previous close from bar 1 onward."""
    true_ranges = []
    for index, (high, low, _) in enumerate(zip(highs, lows, closes, strict=True)):
        true_range = high - low
        if index > 0:
            previous_close = closes[index - 1]
            true_range = max(true_range, abs(high - previous_close), abs(low - previous_close))
        true_ranges.append(true_range)
    return _wilder_average(true_ranges, period)
