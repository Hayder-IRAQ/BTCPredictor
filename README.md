<div align="center">

# 🪙 Bitcoin Price Prediction System v2.0
### نظام التنبؤ بسعر البيتكوين

**Advanced Bitcoin price prediction combining 9 data sources, 4 analysis layers, and deep learning.**

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)](https://python.org)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.13%2B-orange?logo=tensorflow)](https://tensorflow.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-green)]()

> ⚠️ **Educational & Research purposes only. Not financial advice.**

</div>

---

## ✨ Features

| Layer | Components |
|---|---|
| 📥 **Data Collection** | Price (OHLCV), News, Twitter, Reddit, Google Trends, On-Chain, Macro, Derivatives, Fear & Greed |
| 🔬 **Analysis** | Technical (20+ indicators), Sentiment (FinBERT + VADER), On-Chain metrics |
| 🧠 **Deep Learning** | Bi-LSTM + Bi-GRU + 1D-CNN + Multi-Head Transformer Attention |
| 🖥️ **Interface** | CLI + Flask Web UI |

---

## 📊 Data Sources

| Source | Description | API |
|---|---|---|
| Price | OHLCV historical data | yfinance |
| News | Financial news sentiment | NewsAPI |
| Twitter | Tweets & influencers | Twitter API v2 |
| Reddit | r/Bitcoin, r/CryptoCurrency | Reddit API |
| Google Trends | Search interest | pytrends |
| On-Chain | Transactions, addresses, miners | CryptoCompare |
| Macro | Fed rates, CPI, M2, DXY | FRED API |
| Derivatives | Funding rate, Open Interest, L/S Ratio | Binance API |
| Fear & Greed | Market sentiment index | Alternative.me |

---

## 🔬 Analysis Details

### Technical Analysis (20+ indicators)
- **Averages:** SMA, EMA (7, 25, 50, 99, 200)
- **Momentum:** RSI, MACD, Stochastic, Williams %R
- **Volatility:** Bollinger Bands, ATR
- **Volume:** OBV, MFI, VWAP
- **Trend:** ADX, +DI, -DI

### Sentiment Analysis
- **FinBERT** — BERT fine-tuned for financial texts
- **VADER** — Short text sentiment
- **Crypto-specific** — Domain keyword weighting

### On-Chain Analysis
- Network activity (transactions, active addresses)
- Holder behavior (HODL waves, exchange flow)
- Miner health (hash rate, difficulty)
- Valuation metrics (NVT, MVRV, S2F)

### Deep Learning Model
```
Input → Bi-LSTM → Bi-GRU → 1D-CNN → Multi-Head Attention → Dense → Price
```

---

## ⚖️ Signal Weights

```python
weights = {
    'technical':          0.15,
    'sentiment_news':     0.12,
    'sentiment_twitter':  0.12,
    'sentiment_reddit':   0.08,
    'onchain':            0.13,
    'macro':              0.10,
    'derivatives':        0.10,
    'google_trends':      0.05,
    'deep_learning':      0.15,
}
```

---

## 🚀 Quick Start

### 1. Clone
```bash
git clone https://github.com/Hayder-IRAQ/btc-predictor.git
cd btc-predictor
```

### 2. Virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure API keys
```bash
cp .env.example .env
# Edit .env and add your API keys
```

### 5. Run

**CLI:**
```bash
python main.py              # Normal run
python main.py -v           # Verbose output
python main.py --json       # JSON output
```

**Web UI:**
```bash
python main.py --web --port 5000
# Open http://localhost:5000
```

---

## 🔑 Required API Keys

| Service | URL | Free? |
|---|---|---|
| NewsAPI | [newsapi.org](https://newsapi.org) | ✅ 100 req/day |
| CryptoCompare | [cryptocompare.com](https://cryptocompare.com) | ✅ |
| Twitter/X | [developer.twitter.com](https://developer.twitter.com) | ⚠️ Limited |
| Reddit | [reddit.com/prefs/apps](https://reddit.com/prefs/apps) | ✅ |
| FRED | [fred.stlouisfed.org](https://fred.stlouisfed.org/docs/api/api_key.html) | ✅ |

> The system works without optional APIs — it gracefully degrades when keys are missing.

---

## 🗂️ Project Structure

```
btc-predictor/
├── main.py                          # Entry point (CLI + Web)
├── config.py                        # Centralized configuration
├── requirements.txt
├── .env.example                     # API keys template
│
├── collectors/                      # 📥 Data collection layer
│   ├── base_collectors.py           # Price, News, On-Chain, Fear & Greed
│   ├── twitter_collector.py         # Twitter/X data
│   ├── reddit_collector.py          # Reddit data
│   ├── trends_collector.py          # Google Trends
│   ├── macro_collector.py           # Macro economic data
│   └── derivatives_collector.py    # Derivatives market data
│
├── analyzers/                       # 🔬 Analysis layer
│   ├── sentiment_analyzer.py        # FinBERT + VADER
│   ├── technical_analyzer.py        # 20+ technical indicators
│   └── onchain_analyzer.py          # On-chain metrics
│
├── models/                          # 🧠 ML layer
│   └── deep_learning.py             # Bi-LSTM + GRU + CNN + Transformer
│
├── core/                            # ⚙️ Logic layer
│   └── engine.py                    # Main prediction engine
│
└── ui/                              # 🖥️ Interface layer
    ├── cli.py                       # Command-line interface
    └── web.py                       # Flask web interface
```

---

## ⚠️ Disclaimer

> This system is for **educational and research purposes only.**
> - No system guarantees profits in financial markets
> - Past performance does not guarantee future results
> - Never invest more than you can afford to lose
> - Consult a financial advisor before making investment decisions

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit: `git commit -m "feat: describe your change"`
4. Push: `git push origin feature/my-feature`
5. Open a Pull Request

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👤 Author

**Hayder Odhafa / حيدر عذافة**
GitHub: [@Hayder-IRAQ](https://github.com/Hayder-IRAQ)

---

<div align="center">
Made with ❤️ — Bitcoin Predictor v2.0 © 2025 Hayder Odhafa
</div>
