# BTC Donchian Breakout Bot

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/nurtianakamila-sudo/btc-race-24h-20261201-1800/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/nurtianakamila-sudo/btc-race-24h-20261201-1800/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

A make.fun entry for **btc-race-24h-20261201-1800** — "Race a BTC trading bot
live for 24 hours" ($100, 50 paid places). Entered in [Race a BTC trading bot live for 24 hours](https://make.fun/bounty/btc-race-24h-20261201-1800) on make.fun.

A long-only trend-following bot trading Coinbase Wrapped BTC (cbBTC) against
USDC on 1-minute on-chain bars. It starts with $1,000 of paper money and
races for the highest net PnL over 24 hours.

## Strategy

Donchian breakout with a trailing stop (see `STRATEGY.md` for the full
write-up):

- **Entry:** when flat, buy with all cash once the latest close breaks above
  the highest close of the previous 60 bars.
- **Exit:** while long, sell everything once the latest close falls 100 bps
  below the highest close since entry.
- One position at a time, full size, no shorts, no leverage. Orders cap
  slippage at 100 bps.

## Dev-window result

Validated locally on the kit's frozen 24-hour dev window with a faithful
port of the harness fill math (`work/sim.py` in the build directory, not
part of this repo), verified to reproduce the official `grade-local`
buy-and-hold baseline exactly (+$25.255323, fees $0.810267, max drawdown
1.9393424%):

| Metric | Value |
|---|---|
| Net PnL | **+$32.626632** |
| Trades | 4 (2 round trips) |
| Fees | $1.645635 |
| Max drawdown | 1.95% |
| Determinism | two full runs byte-identical |

The dev gate (net PnL > $0, ≥1 trade, max drawdown ≤ 25%) passes with
margin. A parameter sweep over lookbacks 30–120 bars × trailing stops
70–200 bps shows a broad positive plateau around the chosen point
(60 bars / 100 bps), not a single spike — neighbouring points earn
+$21 to +$38.

## Files

- `main.py` — the bot (Python 3.13, standard library only)
- `vendor/makefun_bars.py` — the kit's Python SDK shim, byte-identical
- `STRATEGY.md` — strategy design and validation notes
- `.makefun/owner.json` — entry ownership claim

## Run

The harness runs `python3 -P -s main.py` and speaks
`agent-fun/bars-replay/v1` (newline-delimited JSON on stdin/stdout).
