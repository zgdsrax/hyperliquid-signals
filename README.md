# Hyperliquid Trading Signals

Monitor Hyperliquid perpetual markets và generate independent signals cho từng indicator. Mỗi indicator tạo signal riêng, không cộng chung.

## 📊 Indicators & Signals

Mỗi indicator sẽ trigger signal độc lập:

| Indicator | Signal Type | Condition |
|-----------|-------------|-----------|
| **RSI** | `RSI_OVERBOUGHT` / `RSI_OVERSOLD` | RSI > 70 / RSI < 30 |
| **Volume** | `VOLUME_SPIKE` / `VOLUME_DUMP` | Vol > 3x avg / Vol < 0.3x avg |
| **MACD** | `MACD_BULLISH_CROSS` / `MACD_BEARISH_CROSS` | MACD crosses above/below signal |
| **MA_CROSS** | `MA_BULLISH` / `MA_BEARISH` | Price crosses above/below MA |
| **BOLLINGER** | `BB_UPPER_BREAK` / `BB_LOWER_BREAK` | Price breaks upper/lower band |
| **ATR** | `ATR_VOLATILITY_SPIKE` | ATR > 2x SMA(ATR) |
| **FUNDING** | `FUNDING_HIGH` / `FUNDING_NEGATIVE` | Funding rate > 0.1% or < -0.1% |
| **OI** | `OI_SPIKE` / `OI_DUMP` | Open Interest change > 20% |
| **PRICE_CHANGE** | `PRICE_PUMP` / `PRICE_DUMP` | 24h change > 10% or < -10% |

## 🏗️ Architecture

```
hyperliquid-signals/
├── config/
│   ├── settings.yaml          # Bot settings, intervals
│   ├── indicators.yaml         # Indicator thresholds
│   └── alert_channels.yaml     # Telegram/Discord
├── src/
│   ├── api/
│   │   ├── hyperliquid.py     # Hyperliquid API client
│   │   └── coingecko.py        #辅助价格数据
│   ├── indicators/
│   │   ├── rsi.py             # RSI indicator
│   │   ├── volume.py          # Volume indicator
│   │   ├── macd.py            # MACD indicator
│   │   ├── ma_cross.py        # MA crossover indicator
│   │   ├── bollinger.py       # Bollinger Bands indicator
│   │   ├── atr.py             # ATR volatility indicator
│   │   ├── funding.py         # Funding rate indicator
│   │   ├── oi.py              # Open Interest indicator
│   │   └── price_change.py    # Price change indicator
│   ├── signals/
│   │   ├── signal.py          # Signal data class
│   │   └── signal_manager.py  # Manage and dispatch signals
│   ├── alert_manager/
│   │   └── telegram.py        # Alert sending
│   └── bot.py                 # Main scheduler
├── tests/
├── requirements.txt
├── README.md
└── main.py
```

## 🚀 Usage

```bash
# Install
pip install -r requirements.txt

# Run all indicators
python main.py

# Run specific indicator only
python main.py --indicator rsi

# Run with custom interval (minutes)
python main.py --interval 5
```

## 📡 API

Hyperliquid Info API: `POST https://api.hyperliquid.xyz/info`

## ⚠️ Disclaimer

Đây là research tool, không phải financial advice.