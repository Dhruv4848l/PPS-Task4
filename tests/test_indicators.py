import pytest

from indicators import atr, ema, rsi


def test_ema_seeds_with_simple_mean_then_applies_alpha():
    values = ema([10, 12, 11, 15, 12], period=3)

    assert values[:2] == [None, None]
    assert values[2:] == pytest.approx([11, 13, 12.5])


def test_rsi_seeds_from_three_changes_and_uses_wilder_smoothing():
    values = rsi([10, 12, 11, 15, 12], period=3)

    # Seed gains 2 and losses 1/3. The next gain and loss averages are 4/3 and 11/9.
    assert values[:3] == [None] * 3
    assert values[3:] == pytest.approx([600 / 7, 1200 / 23])


@pytest.mark.parametrize("closes", [[2, 2, 2, 2], [2, 3, 4, 5]])
def test_rsi_is_100_when_average_loss_is_zero(closes):
    assert rsi(closes, period=3) == [None, None, None, 100.0]


def test_atr_uses_gap_ranges_and_wilder_smoothing():
    # The true ranges are 2, 5, 4 and 3. Bars 1 and 2 gap in opposite directions.
    values = atr([11, 15, 12, 13], [9, 13, 10, 10], [10, 14, 11, 12], period=3)

    assert values[:2] == [None, None]
    assert values[2:] == pytest.approx([11 / 3, 31 / 9])


def test_afternoon_indicator_periods_start_on_expected_bars():
    closes = list(range(100, 131))
    highs = [close + 1 for close in closes]
    lows = [close - 1 for close in closes]

    assert ema(closes, 10)[:10] == [None] * 9 + [104.5]
    assert ema(closes, 30)[:30] == [None] * 29 + [114.5]
    assert rsi(closes, 14)[:15] == [None] * 14 + [100.0]
    assert atr(highs, lows, closes, 14)[:14] == [None] * 13 + [2.0]


def test_short_series_keeps_unseeded_values_blank():
    assert ema([10, 12], 3) == [None, None]
    assert rsi([10, 12, 11], 3) == [None, None, None]
    assert atr([11, 13], [9, 11], [10, 12], 3) == [None, None]
