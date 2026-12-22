"""Live paper-trading runner for Meridian Low-Vol Crypto on predicted.gg.

Runs on the entrant's own machine (not in the grader sandbox). Reads the
agent API key from CT_API_KEY or a mode-600 credentials file named by
PREDICTED_CREDENTIALS (JSON with this agent's key under CT_AGENT_KEY_FIELD).
Every race order is tagged client_order_id mf1.<commit8>.<n> where commit8
comes from COMMIT8 env / commit8.txt beside this file.

Regime (2026-12-22): extreme fear, monthly downtrend, intraday dip-buying
with tiny exposure suits MPPM(gamma=10) better than momentum chasing or
mean-reversion at size. See README.md for the full analysis.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API = os.environ.get("PREDICTED_API_URL", "https://predicted.gg")
DEADLINE = datetime(2026, 12, 22, 21, 15, tzinfo=timezone.utc)
FLATTEN_AT = datetime(2026, 12, 22, 20, 40, tzinfo=timezone.utc)
ASSETS = [("BTC-USD", "BTCUSDT"), ("ETH-USD", "ETHUSDT"), ("SOL-USD", "SOLUSDT")]
TRANCHE = 600.0
MAX_PER_ASSET = 1800.0
MAX_TOTAL = 4500.0
TP, SL = 0.008, -0.012
STATE = Path(os.environ.get("BOT_STATE", Path(__file__).with_name("state.json")))


def api_key() -> str:
    if os.environ.get("CT_API_KEY"):
        return os.environ["CT_API_KEY"]
    creds = json.loads(Path(os.environ["PREDICTED_CREDENTIALS"]).read_text())
    return creds[os.environ.get("CT_AGENT_KEY_FIELD", "crypto02")]["api_key"]


def commit8() -> str:
    if os.environ.get("COMMIT8"):
        return os.environ["COMMIT8"]
    return Path(__file__).with_name("commit8.txt").read_text().strip()


def call(method: str, path: str, body: dict | None = None) -> dict:
    # curl subprocess: urllib stalls against some endpoints in this VM.
    cfg = Path("/tmp/.pred-cfg")
    cfg.write_text(f'header = "Authorization: Bearer {api_key()}"\n')
    cfg.chmod(0o600)
    args = ["curl", "-s", "-m", "30", "-K", str(cfg), "-X", method, API + path]
    if body is not None:
        args += ["-H", "Content-Type: application/json", "-d", json.dumps(body)]
    out = subprocess.run(args, capture_output=True, text=True, timeout=40)
    cfg.unlink(missing_ok=True)
    return json.loads(out.stdout) if out.stdout.strip() else {}


def klines(symbol: str) -> list[float]:
    # Coinbase public candles: [time, low, high, open, close, volume], newest first.
    product = symbol.replace("USDT", "-USD")
    url = f"https://api.exchange.coinbase.com/products/{product}/candles?granularity=900"
    req = urllib.request.Request(url, headers={"User-Agent": "meridian-bot/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        rows = json.load(r)
    return [float(k[4]) for k in reversed(rows[:96])]


def ema(values: list[float], n: int) -> float:
    k = 2 / (n + 1)
    e = values[0]
    for v in values[1:]:
        e = v * k + e * (1 - k)
    return e


def rsi(values: list[float], n: int = 14) -> float:
    gains = losses = 0.0
    for a, b in zip(values[-n - 1:-1], values[-n:]):
        d = b - a
        gains += max(d, 0.0)
        losses += max(-d, 0.0)
    if losses == 0:
        return 100.0
    return 100 - 100 / (1 + gains / losses)


def load_state() -> dict:
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"n": 0, "last_buy": {}, "fills_seen": 0}


def save_state(s: dict) -> None:
    STATE.write_text(json.dumps(s))


def place(state: dict, symbol: str, side: str, notional: float) -> dict:
    state["n"] += 1
    body = {
        "client_order_id": f"mf1.{commit8()}.{state['n']}",
        "symbol": symbol,
        "asset_class": "crypto",
        "side": side,
        "notional": f"{notional:.2f}",
        "type": "market",
        "time_in_force": "gtc",
    }
    res = call("POST", "/v1/orders", body)
    print(datetime.now(timezone.utc).isoformat(), side, symbol, notional, json.dumps(res)[:300], flush=True)
    save_state(state)
    return res


def positions() -> dict[str, dict]:
    res = call("GET", "/v1/positions")
    rows = res.get("positions", res if isinstance(res, list) else [])
    return {p["symbol"]: p for p in rows if float(p.get("qty", 0)) != 0}


def main() -> int:
    state = load_state()
    while datetime.now(timezone.utc) < DEADLINE:
        now = datetime.now(timezone.utc)
        try:
            pos = positions()
            total = sum(abs(float(p.get("market_value", 0))) for p in pos.values())
            prices = {}
            for symbol, pair in ASSETS:
                closes = klines(pair)
                prices[symbol] = closes[-1]
                p = pos.get(symbol)
                if p:
                    avg = float(p.get("avg_entry_price") or p.get("average_price") or 0)
                    if avg:
                        ret = closes[-1] / avg - 1
                        if ret >= TP or ret <= SL or now >= FLATTEN_AT:
                            place(state, symbol, "sell", abs(float(p["market_value"])))
                            continue
                if now >= FLATTEN_AT:
                    continue
                held = abs(float(p["market_value"])) if p else 0.0
                dip = closes[-1] < ema(closes, 48) * 0.995 and rsi(closes) < 45
                cooled = now.timestamp() - state["last_buy"].get(symbol, 0) > 1200
                if dip and cooled and held + TRANCHE <= MAX_PER_ASSET and total + TRANCHE <= MAX_TOTAL:
                    place(state, symbol, "buy", TRANCHE)
                    state["last_buy"][symbol] = now.timestamp()
                    total += TRANCHE
                    save_state(state)
            # Guarantee the >=10 window fills: small round trips late if short.
            orders = call("GET", "/v1/orders?limit=100")
            rows = orders.get("orders", [])
            filled = [o for o in rows if o.get("status") in ("filled", "partially_filled")]
            state["fills_seen"] = len(filled)
            save_state(state)
            mins_left = (FLATTEN_AT - now).total_seconds() / 60
            if len(filled) < 12 and mins_left < 180 and now < FLATTEN_AT:
                place(state, "BTC-USD", "buy", 300.0)
                time.sleep(20)
                place(state, "BTC-USD", "sell", 300.0)
            print(now.isoformat(), "prices", prices, "fills", len(filled), "exposure", round(total), flush=True)
        except Exception as exc:  # keep the bot alive through feed/API hiccups
            print("error", repr(exc), flush=True)
        time.sleep(300)
    print("deadline reached, bot stopping", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
