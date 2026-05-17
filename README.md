# crypto-bot

Crypto paper trading bot met technische analyse en backtest tool.
Draait op echte marktdata van CoinGecko — zonder API key, zonder echt geld.

## Wat doet het?

- Analyseert BTC, ETH en andere crypto's op basis van technische indicatoren
- Geeft BUY / SELL / HOLD signalen via drie strategieën
- Simuleert trades met virtueel startkapitaal (standaard €100)
- Slaat je portfolio op tussen sessies
- Backtest: test een strategie op historische data

## Installatie

```bash
pip install requests numpy rich


Backtest — test de strategie op historische data
python backtest.py
python backtest.py --strategy sma
python backtest.py --strategy combined --symbols BTCUSDT ETHUSDT SOLUSDT
Live bot — paper trading met echte marktdata
python run_bot.py
Strategieën
Naam	Omschrijving
rsi	Koop bij RSI < 30 (oversold), verkoop bij RSI > 70 (overbought)
sma	Koop bij golden cross (SMA20 kruist SMA50 omhoog), verkoop bij death cross
combined	RSI + SMA moeten het eens zijn voor een signaal
Instellingen
Pas bot_config.json aan naar wens:

{
  "initial_balance": 100.0,
  "trading_pairs": ["BTCUSDT", "ETHUSDT"],
  "strategy": "rsi",
  "interval": "1h",
  "trade_amount_pct": 0.25,
  "check_interval_minutes": 60
}
Disclaimer
Deze bot is uitsluitend bedoeld om te leren en te experimenteren.
Verleden prestaties zijn geen garantie voor toekomstig resultaat.
Gebruik nooit geld dat je niet kunt missen.