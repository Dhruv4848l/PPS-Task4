"""Command-line runner for the Task 4 afternoon backtest."""

import argparse
import csv
import json
import logging
from collections.abc import Sequence
from datetime import datetime
from decimal import Decimal
from math import isfinite
from pathlib import Path

from backtest import Bar, Trade, run_backtest

DEFAULT_INPUT = Path(__file__).resolve().parent / "data/batch-afternoon/KCL-SYNTH-B_30m.csv"
PRICE_COLUMNS = ("open", "high", "low", "close")
INPUT_COLUMNS = ("time", *PRICE_COLUMNS, "volume")
TRADE_COLUMNS = (
    "n", "entry_time", "entry_price", "exit_time", "exit_price",
    "exit_reason", "qty", "costs", "pnl",
)
STARTING_CAPITAL = 1_000_000


def read_bars(path: Path) -> list[Bar]:
    """Read and validate consecutive OHLCV bars while preserving their IST labels."""
    bars = []
    previous_time = None
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.DictReader(source, strict=True)
        try:
            if rows.fieldnames != list(INPUT_COLUMNS):
                raise ValueError("expected header " + ",".join(INPUT_COLUMNS))
            for row in rows:
                if None in row or any(row[column] is None for column in INPUT_COLUMNS):
                    raise ValueError("expected six fields")
                label = row["time"]
                bar_time = datetime.strptime(label, "%Y-%m-%d %H:%M")
                if previous_time is not None and bar_time <= previous_time:
                    raise ValueError("bar time must be later than the previous bar")
                open_, high, low, close = (float(row[column]) for column in PRICE_COLUMNS)
                volume = float(row["volume"])
                if not all(isfinite(value) for value in (open_, high, low, close, volume)):
                    raise ValueError("price and volume values must be finite")
                if low > min(open_, close) or high < max(open_, close) or volume < 0:
                    raise ValueError("invalid OHLC range or negative volume")
                bars.append(Bar(label, open_, high, low, close))
                previous_time = bar_time
        except (ValueError, csv.Error) as error:
            raise ValueError(f"{path}, row {max(1, rows.line_num)}: {error}") from error
    return bars


def summarize(pnls: Sequence[Decimal | float]) -> dict[str, int | str]:
    net_pnl = Decimal(0)
    gains = Decimal(0)
    losses = Decimal(0)
    wins = 0
    peak = STARTING_CAPITAL
    max_drawdown = Decimal(0)
    drawdown_peak = STARTING_CAPITAL

    for value in pnls:
        pnl = value if isinstance(value, Decimal) else Decimal(str(value))
        if pnl > 0:
            wins += 1
            gains += pnl
        elif pnl < 0:
            losses -= pnl

        net_pnl += pnl
        equity = STARTING_CAPITAL + net_pnl
        peak = max(peak, equity)
        drawdown = peak - equity
        if drawdown > max_drawdown:
            max_drawdown = drawdown
            drawdown_peak = peak

    win_rate = Decimal(100 * wins) / len(pnls) if pnls else Decimal(0)
    return {
        "trades": len(pnls),
        "wins": wins,
        "win_rate_pct": f"{win_rate:.2f}",
        "net_pnl": f"{net_pnl:.2f}",
        "max_drawdown_rupees": f"{max_drawdown:.2f}",
        "max_drawdown_pct": f"{100 * max_drawdown / drawdown_peak:.2f}",
        "profit_factor": f"{gains / losses:.3f}" if losses else "n/a",
    }


def write_reports(output_dir: Path, trades: Sequence[Trade]) -> None:
    pnls = [trade.pnl for trade in trades]
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "trades.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(TRADE_COLUMNS)
        for number, (trade, pnl) in enumerate(zip(trades, pnls, strict=True), start=1):
            writer.writerow((
                number, trade.entry_time, f"{trade.adjusted_entry_price:.2f}",
                trade.exit_time, f"{trade.adjusted_exit_price:.2f}", trade.exit_reason,
                trade.qty, f"{trade.costs:.2f}", f"{pnl:.2f}",
            ))
    with (output_dir / "summary.json").open("w", encoding="utf-8", newline="\n") as output:
        json.dump(summarize(pnls), output, indent=2)
        output.write("\n")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", nargs="?", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    try:
        trades = run_backtest(read_bars(args.input_csv))
        write_reports(args.output_dir, trades)
    except (OSError, ValueError) as error:
        logging.error("%s", error)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
