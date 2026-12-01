"""BTC Donchian breakout bot for make.fun btc-race-24h-20261201-1800.

Long-only trend following on 1-minute cbBTC/USDC bars (bars-replay/v1).

Strategy
--------
* Entry: when flat, buy with all cash once the latest close breaks above the
  highest close of the previous LOOKBACK bars (a Donchian-style breakout:
  the market just printed a new local high, so momentum is with us).
* Exit: while long, track the highest close seen since entry; sell everything
  once the latest close falls TRAIL_BPS below that peak (a trailing stop that
  lets a trend run and cuts the position when it turns).
* One position at a time, full size, no shorts, no leverage. Orders cap
  slippage at 100 bps. Standard library only; no clock, network or files;
  fully deterministic (the only state is the bar history and the entry peak).

Why this shape: a full-size round trip costs roughly 26 bps in fees,
slippage and pool impact, so the bot only trades when the market shows a
real breakout, and the trailing stop exits a trend that has reversed
instead of riding it back down. Flat stretches cost nothing — the bot
simply waits in cash.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

SYMBOL = "CBBTC"
LOOKBACK = 60        # bars of prior closes the breakout must beat
TRAIL_BPS = 100      # trailing stop: bps below the highest close since entry
MAX_SLIPPAGE_BPS = 100


class DonchianBot:
    """Keeps the close history and the trailing-stop peak for one run."""

    def __init__(self):
        self.closes = []        # closes of bars seen so far, oldest first
        self.peak = None        # highest close since entry (None while flat)

    def on_batch(self, state, batch):
        if state.warming_up:
            return []
        close = state.close(SYMBOL)
        if close is None:
            return []
        holding = state.positions.get(SYMBOL)
        orders = []
        if holding is None:
            # Flat: no peak is meaningful — a buy rejected on an earlier bar
            # must not leave a stale one behind for the next entry.
            self.peak = None
            # Look for a breakout above the prior LOOKBACK closes.
            if len(self.closes) >= LOOKBACK:
                highest = max(self.closes[-LOOKBACK:])
                if close > highest and state.cash > 0:
                    orders.append({
                        "side": "buy",
                        "symbol": SYMBOL,
                        "notional_quote_units": state.cash,
                        "max_slippage_bps": MAX_SLIPPAGE_BPS,
                    })
                    self.peak = close
        else:
            # Long: update the peak, exit on a trailing-stop break.
            if self.peak is None or close > self.peak:
                self.peak = close
            stop = self.peak * (10_000 - TRAIL_BPS) // 10_000
            if close <= stop:
                orders.append({
                    "side": "sell",
                    "symbol": SYMBOL,
                    "qty": holding.qty,
                    "max_slippage_bps": MAX_SLIPPAGE_BPS,
                })
                self.peak = None
        self.closes.append(close)
        return orders


makefun_bars.run(DonchianBot().on_batch)
