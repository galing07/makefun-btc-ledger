# Strategy

The bot trades ETH, SOL and RAY against BTC on 15-minute candles, scoring on final BTC times one minus the worst drawdown, so it protects capital first and only risks a quarter of holdings on confirmed strength.

- Entry: when an asset's close breaks above the highest close of its previous 96 candles (24 hours) and sits above its 48-candle average, buy 25% of total holdings.
- Exit: sell the whole position when the close falls 4% below the highest close since entry, or below its 24-candle average.
- Late window: no new buys after an asset's 272nd candle, so late entries cannot be forced out at the end.
- Bookkeeping: the bot mirrors the ledger's fills (next candle's open, 0.3% fee) to know its positions; every decision is a fixed function of the candles seen, with no clock and no randomness.

On the practice window this scored about 0.996 (final BTC about 1.017, worst drawdown about 2%), ahead of the house momentum baseline's 0.62 in the same local replay.
