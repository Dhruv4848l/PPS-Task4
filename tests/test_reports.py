import json

from backtest import Trade
from run_backtest import main, summarize, write_reports


def test_csv_contains_adjusted_fills_and_brokerage_in_fill_order(tmp_path):
    trades = [
        Trade("2023-08-01 09:15", 100, "2023-08-01 09:45", 105, "EMA_CROSS"),
        Trade("2023-08-01 10:15", 100.125, "2023-08-01 10:45", 96.125, "STOP"),
    ]

    write_reports(tmp_path, trades)

    assert (tmp_path / "trades.csv").read_text().splitlines() == [
        "n,entry_time,entry_price,exit_time,exit_price,exit_reason,qty,costs,pnl",
        "1,2023-08-01 09:15,100.40,2023-08-01 09:45,104.60,EMA_CROSS,400,40.00,1640.00",
        "2,2023-08-01 10:15,100.52,2023-08-01 10:45,95.72,STOP,400,40.00,-1960.00",
    ]
    assert json.loads((tmp_path / "summary.json").read_text()) == {
        "trades": 2,
        "wins": 1,
        "win_rate_pct": "50.00",
        "net_pnl": "-320.00",
        "max_drawdown_rupees": "1960.00",
        "max_drawdown_pct": "0.20",
        "profit_factor": "0.837",
    }


def test_summary_uses_unrounded_pnl_and_counts_only_strict_wins():
    assert summarize([-0.004, 0, 0.004, 0.004]) == {
        "trades": 4,
        "wins": 2,
        "win_rate_pct": "50.00",
        "net_pnl": "0.00",
        "max_drawdown_rupees": "0.00",
        "max_drawdown_pct": "0.00",
        "profit_factor": "2.000",
    }


def test_break_even_is_neither_a_win_nor_a_loss(tmp_path):
    trade = Trade("2023-08-01 09:15", 100.00, "2023-08-01 09:45", 100.90, "END")

    assert trade.pnl == 0
    write_reports(tmp_path, [trade])

    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["net_pnl"] == "0.00"
    assert summary["wins"] == 0
    assert summary["profit_factor"] == "n/a"


def test_drawdown_percent_uses_peak_of_largest_rupee_drop():
    summary = summarize([-120_000, 1_120_000, -150_000])

    assert summary["max_drawdown_rupees"] == "150000.00"
    assert summary["max_drawdown_pct"] == "7.50"


def test_equal_drawdowns_keep_the_first_peak_including_starting_capital():
    summary = summarize([-100_000, 300_000, -100_000])

    assert summary["max_drawdown_rupees"] == "100000.00"
    assert summary["max_drawdown_pct"] == "10.00"


def test_cli_accepts_an_input_path_and_writes_empty_reports_for_warmup(tmp_path):
    source = tmp_path / "bars.csv"
    source.write_text("time,open,high,low,close,volume\n2023-08-01 09:15,100,101,99,100,10\n")
    output = tmp_path / "output"

    assert main([str(source), "--output-dir", str(output)]) == 0
    assert len((output / "trades.csv").read_text().splitlines()) == 1
    assert json.loads((output / "summary.json").read_text()) == {
        "trades": 0,
        "wins": 0,
        "win_rate_pct": "0.00",
        "net_pnl": "0.00",
        "max_drawdown_rupees": "0.00",
        "max_drawdown_pct": "0.00",
        "profit_factor": "n/a",
    }


def test_cli_logs_malformed_row_and_missing_file(tmp_path, caplog):
    source = tmp_path / "bad.csv"
    source.write_text("time,open,high,low,close,volume\n2023-08-01 09:15,abc,101,99,100,10\n")
    output = tmp_path / "output"

    assert main([str(source), "--output-dir", str(output)]) == 1
    assert "bad.csv, row 2" in caplog.text
    assert "abc" in caplog.text
    assert main([str(tmp_path / "missing.csv"), "--output-dir", str(output)]) == 1
    assert "missing.csv" in caplog.text
    assert not output.exists()
