"""Meridian Low-Vol Crypto - sandbox entrypoint (program/v1, offline, deterministic).

Copies PREDICTED.json to the output directory and prints the strategy card.
Live trading runs outside the sandbox via live.py against predicted.gg.

Strategy (regime-fit, chosen 2026-12-22 after market analysis, see README):
crypto in extreme fear (Fear & Greed ~12-14), BTC ~$45k, -3% on the day,
-26% on the month; ETH/SOL weekly gains rolling over; US PCE/GDP due
2026-12-23 13:30 UTC, after this race ends. Scoring is MPPM(gamma=10),
which heavily penalises variance, so the bot keeps total exposure under
~4.5% of the $100k paper equity, buys small tranches only on intraday
dips (price below EMA48 and RSI14 < 45) across BTC/ETH/SOL, takes profit
at +0.8%, stops at -1.2%, and flattens 30 minutes before the deadline.
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

STRATEGY_CARD = {
    "name": "Meridian Low-Vol Crypto",
    "venue": "predicted.gg paper trading",
    "assets": ["BTC-USD", "ETH-USD", "SOL-USD"],
    "max_total_exposure_usd": 4500,
    "tranche_usd": 600,
    "entry": "price < EMA48(15m) * 0.995 and RSI14 < 45",
    "take_profit_pct": 0.8,
    "stop_loss_pct": -1.2,
    "flatten_before_deadline_min": 30,
    "objective": "MPPM(gamma=10): steady small gains, minimal variance",
}


def main() -> int:
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", Path(__file__).resolve().parent))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    src = bot_dir / "PREDICTED.json"
    dst = output_dir / "PREDICTED.json"
    try:
        shutil.copyfile(src, dst)
    except OSError as exc:
        print(f"PREDICTED.json could not be copied from {bot_dir}: {exc}", file=sys.stderr)
        return 1
    for key in sorted(STRATEGY_CARD):
        print(f"{key}: {STRATEGY_CARD[key]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
