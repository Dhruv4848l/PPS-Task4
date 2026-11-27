from decimal import Decimal

import pytest

import backtest
from backtest import Bar, Trade, run_backtest


@pytest.fixture
def simulate(monkeypatch):
    def run(fast, prices, *, signal_rsi=60):
        # Keep the signals explicit so each test isolates order execution.
        bars = [
            Bar(f"bar {index}", open_, max(open_, close) + 2, low, close)
            for index, (open_, low, close) in enumerate(prices)
        ]
        monkeypatch.setattr(backtest, "ema", lambda closes, period: (
            fast if period == 10 else [10] * len(closes)
        ))
        monkeypatch.setattr(backtest, "rsi", lambda closes, period: [signal_rsi] * len(closes))
        monkeypatch.setattr(backtest, "atr", lambda highs, lows, closes, period: (
            [2 if index == 1 else 10 for index in range(len(closes))]
        ))
        return run_backtest(bars)

    return run


def test_entry_and_ema_exit_fill_at_next_open(simulate):
    prices = [(100, 99, 100), (100, 80, 103), (105, 103, 104), (106, 102, 107), (110, 108, 112)]
    assert simulate([10, 11, 11, 9, 9], prices) == [
        Trade("bar 2", 105, "bar 4", 110, "EMA_CROSS")
    ]


def test_rsi_exactly_55_rejects_entry(simulate):
    assert simulate([9, 11, 11], [(100, 99, 100)] * 3, signal_rsi=55) == []


@pytest.mark.parametrize("gap_open", [94, 96])
def test_gap_stop_uses_open_at_or_below_stop(simulate, gap_open):
    prices = [(100, 99, 100)] * 3 + [(gap_open, 90, 95)]
    assert simulate([9, 11, 11, 11], prices) == [
        Trade("bar 2", 100, "bar 3", gap_open, "STOP")
    ]


def test_intrabar_stop_is_active_on_entry_bar_and_uses_signal_atr(simulate):
    prices = [(100, 99, 100), (100, 90, 100), (100, 96, 99)]
    assert simulate([9, 11, 11], prices) == [
        Trade("bar 2", 100, "bar 2", 96, "STOP")
    ]


def test_stop_takes_priority_over_same_bar_bearish_cross(simulate):
    prices = [(100, 99, 100)] * 3 + [(100, 95, 98), (101, 99, 100)]
    assert simulate([9, 11, 11, 9, 9], prices) == [
        Trade("bar 2", 100, "bar 3", 96, "STOP")
    ]


@pytest.mark.parametrize(
    ("exit_open", "reason"), [(95, "STOP"), (96, "STOP"), (97, "EMA_CROSS")]
)
def test_pending_ema_exit_checks_open_stop_before_later_intrabar_low(
    simulate, exit_open, reason
):
    prices = [(100, 99, 100)] * 4 + [(exit_open, 90, 98)]
    assert simulate([9, 11, 11, 9, 9], prices) == [
        Trade("bar 2", 100, "bar 4", exit_open, reason)
    ]


def test_exit_bar_can_queue_fresh_entry_after_becoming_flat(simulate):
    prices = [(100, 99, 100)] * 4 + [(95, 94, 99), (103, 101, 108)]
    assert simulate([9, 11, 11, 9, 11, 11], prices) == [
        Trade("bar 2", 100, "bar 4", 95, "STOP"),
        Trade("bar 5", 103, "bar 5", 108, "END"),
    ]


def test_signal_while_long_cannot_replace_open_position(simulate):
    prices = [(100, 99, 100)] * 3 + [(104, 99, 105), (110, 109, 112)]
    assert simulate([9, 11, 10, 11, 11], prices) == [
        Trade("bar 2", 100, "bar 4", 112, "END")
    ]


def test_final_bar_entry_signal_expires(simulate):
    assert simulate([9, 11], [(100, 99, 100)] * 2) == []


def test_final_bar_ema_exit_signal_expires_and_position_closes_at_end(simulate):
    prices = [(100, 99, 100)] * 2 + [(100, 99, 104), (103, 98, 101)]
    assert simulate([9, 11, 11, 9], prices) == [
        Trade("bar 2", 100, "bar 3", 101, "END")
    ]


def test_no_trade_during_indicator_warmup():
    bars = [Bar(str(index), 100, 101, 99, 100) for index in range(30)]
    assert run_backtest(bars) == []


@pytest.mark.parametrize(
    ("exit_reason", "fast", "prices", "raw_fills", "adjusted_fills", "net_pnl"),
    [
        pytest.param(
            "STOP",
            [9, 11, 11],
            [(100, 99, 100), (100, 99, 100), (100.125, 95, 99)],
            (100.125, 96.125), (100.525, 95.725), -1960,
            id="STOP",
        ),
        pytest.param(
            "EMA_CROSS",
            [10, 11, 11, 9, 9],
            [(100, 99, 100), (100, 80, 103), (105, 103, 104), (106, 102, 107), (110, 108, 112)],
            (105, 110), (105.40, 109.60), 1640,
            id="EMA_CROSS",
        ),
        pytest.param(
            "END",
            [9, 11, 11],
            [(100, 99, 100), (100, 99, 100), (100, 99, 101.001)],
            (100, 101.001), (100.40, 100.601), 40.40,
            id="END",
        ),
    ],
)
def test_costs_and_net_pnl_for_each_exit(
    simulate, exit_reason, fast, prices, raw_fills, adjusted_fills, net_pnl
):
    (trade,) = simulate(fast, prices)

    assert trade.exit_reason == exit_reason
    assert (trade.entry_price, trade.exit_price) == raw_fills
    assert (trade.adjusted_entry_price, trade.adjusted_exit_price) == tuple(
        Decimal(str(price)) for price in adjusted_fills
    )
    assert trade.qty == 400
    assert trade.costs == 40
    assert trade.pnl == Decimal(str(net_pnl))
