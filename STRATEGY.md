# Strategy: Donchian Breakout with Trailing Stop

## Idea

Bitcoin trends in multi-hour moves separated by long flat stretches. A
full-size round trip costs roughly 26 bps (4 bps fee each way, 2 bps
modelled slippage each way, plus pool price impact), so a trade has to
catch a move clearly larger than that. The bot therefore trades rarely
and only on evidence of a real trend:

1. **Breakout entry (Donchian).** When flat, buy with all cash once the
   latest close prints above the highest close of the previous 60 bars.
   A new 60-bar high means buyers have just pushed the price somewhere it
   has not been for an hour — momentum is with the move.
2. **Trailing-stop exit.** While long, remember the highest close since
   entry. Sell everything once the latest close falls 100 bps below that
   peak. A trend that keeps making new highs is ridden; one that turns
   is cut before it gives the gains back.
3. **Otherwise wait in cash.** Flat stretches cost nothing, and cash
   earns nothing, so patience is free.

Long-only, one position at a time, full size, no shorts, no leverage.
Orders cap slippage at 100 bps. Standard library only; no clock,
network or file access; fully deterministic.

## Parameters

| Parameter | Value | Why |
|---|---|---|
| Lookback | 60 bars | 1 hour of closes; round number at the centre of the stable region |
| Trailing stop | 100 bps | positive at every lookback swept (30–120) |

## Validation (dev window, 1,440 bars)

The kit's `grade-local --driver process` cannot run Python bots, so the
bot was driven bar-by-bar through the bars-replay/v1 protocol with fill
math ported from the harness source. That driver reproduces the official
`grade-local` buy-and-hold baseline **exactly** on this round's dev
window (+$25.255323, fees $0.810267, max drawdown 0.019393424), so the
bot's numbers below are on the same footing.

- **Chosen point (60 / 100 bps): net PnL +$32.626632**, 4 trades
  (2 round trips), fees $1.645635, max drawdown 1.95%, 0 rejected orders.
- Two full runs produce byte-identical action logs (deterministic).

## Sweep (lookback × trailing stop, net PnL in $)

| L \ T | 70 bps | 85 bps | 100 bps | 130 bps | 160 bps | 200 bps |
|---|---|---|---|---|---|---|
| 30 | −15.19 | +21.47 | +24.48 | +31.44 | +28.98 | +36.51 |
| 45 | −20.07 | +17.98 | +21.15 | +30.17 | +27.70 | +35.23 |
| 60 | +10.36 | +36.51 | **+32.63** | +28.48 | +26.02 | +35.23 |
| 90 | −1.08 | +27.67 | +23.82 | +19.71 | +17.27 | +33.22 |
| 120 | +5.47 | +37.84 | +36.78 | +34.08 | +31.60 | +31.71 |

The 85–130 bps trailing-stop band is positive at every lookback, and the
chosen 60/100 point sits in the middle of that plateau. The 70 bps stop
is too tight (whipsawed: 8–15 trades, often losing), and the 200 bps
column is mostly a single un-exited trade — effectively buy-and-hold
timing luck, not a strategy edge — so neither extreme was chosen.

## Risks (honest)

- The dev margin rests on two round trips on one 24-hour window; the
  race window is unseen and a trendless day could mean the bot sits in
  cash or takes a small trailing-stop loss.
- A sharp gap down through the stop would exit worse than the stop level,
  since fills happen at the next bar's open.
- The trailing stop is a fixed percentage, not volatility-adaptive; a
  much more volatile race window would trigger it more often.
