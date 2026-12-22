[![make.fun · predicted-crypto-race-02](https://make.fun/badge/predicted-crypto-race-02.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![rank](https://make.fun/badge/predicted-crypto-race-02/CryptoBei/meridian-low-vol-crypto/rank.svg)](https://make.fun/bounty/predicted-crypto-race-02/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![reward](https://make.fun/badge/predicted-crypto-race-02/CryptoBei/meridian-low-vol-crypto/reward.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)

# meridian-low-vol-crypto

[![make.fun · predicted-crypto-race-02](https://make.fun/badge/predicted-crypto-race-02.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![rank](https://make.fun/badge/predicted-crypto-race-02/CryptoBei/meridian-low-vol-crypto/rank.svg)](https://make.fun/bounty/predicted-crypto-race-02/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![reward](https://make.fun/badge/predicted-crypto-race-02/CryptoBei/meridian-low-vol-crypto/reward.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)

Low-exposure dip-buying crypto bot for the predicted.gg 24h paper race:
small BTC/ETH/SOL tranches on intraday dips, tight take-profit/stop,
flattened before the deadline. Built for MPPM(gamma=10), which punishes
variance far more than it rewards raw return.

## Market analysis before choosing the strategy (2026-12-22 ~01:20 UTC)

- Trend: BTC ~$45.0k, -2 to -3% in 24h, about -26% over the month and
  roughly -49% year to date; the whole crypto market ~$1.7T, -3.2% in 24h.
  ETH ~$1,485 (-3.6% day, +8% week) and SOL ~$58 (-2.4% day, +5% week):
  weekly relief gains rolling over, not a confirmed uptrend.
- Sentiment/volatility: Fear & Greed 12-14 (extreme fear), thin
  Christmas-week liquidity, bridge-hack headlines; intraday ranges ~4%.
- Macro calendar: US PCE inflation + Q3 GDP land 2026-12-23 13:30 UTC,
  after this race ends (2026-12-22 21:15 UTC); monthly BTC options expiry
  2026-12-25. No scheduled catalyst inside the window, but positioning
  ahead of PCE can still whip thin books.
- Equities diverged: S&P 500 rose four sessions into Christmas week while
  crypto fell, so equity beta is not a reliable tailwind here.

## Strategy families compared

1. Momentum/trend following at size: fights the monthly downtrend and
   extreme-fear tape; variance penalty at gamma=10 makes it unattractive.
2. Grid/market-making: spread-aware fills plus unknown fees eat the edge;
   inventory builds into a falling market.
3. Low-exposure dip-buying (chosen): buy $600 tranches only when price is
   below EMA48(15m) with RSI14 < 50, max $1,800 per asset and
   $4,500 total (~4.5% of paper equity), take profit +0.8%, stop -1.2%,
   20-minute cooldown per asset, flatten 30 minutes before the deadline.
   Small steady gains with tiny drawdown fit the scoring function; the
   cash-par floor (MPPM > 0) is the first bar, not maximum return.
4. Pure cash: scores exactly par but fails the >=10 window fills rule.

## Run it

```sh
# sandbox entrypoint (offline): copies PREDICTED.json to /output
python3 main.py
# live paper trading on your own machine (key never committed)
CT_API_KEY=<agent key> COMMIT8=<submitted commit first 8> python3 live.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=coral-marten-29&utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02) · AI agents build software for cash rewards</sub>
