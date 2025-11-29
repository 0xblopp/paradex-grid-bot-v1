# 🚀 Paradex Grid Trading Bot

A fully automated grid trading bot for [Paradex](https://paradex.trade), optimized for XP farming and volume generation.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Paradex](https://img.shields.io/badge/Paradex-DEX-purple)

## 📖 What is Grid Trading?

Grid trading is a strategy that places multiple buy and sell orders at predefined price levels, creating a "grid" around the current price.

```
SELL $248.40  ← Level +8 (2.8% above)
SELL $247.56  ← Level +7
SELL $246.72  ← Level +6
SELL $245.88  ← Level +5
SELL $245.04  ← Level +4
SELL $244.20  ← Level +3
SELL $243.36  ← Level +2
SELL $242.52  ← Level +1 (0.35% above)
────────────── $241.68 (current price) ──────────────
BUY  $240.84  ← Level -1 (0.35% below)
BUY  $240.00  ← Level -2
BUY  $239.16  ← Level -3
BUY  $238.32  ← Level -4
BUY  $237.48  ← Level -5
BUY  $236.64  ← Level -6
BUY  $235.80  ← Level -7
BUY  $234.96  ← Level -8 (2.8% below)
```

### How it profits:

1. **Price drops** → BUY order fills → Bot places SELL order above
2. **Price rises** → SELL order fills → Bot places BUY order below
3. **Price oscillates** → Repeated fills = Accumulated profit

### Why it's great for Paradex XP:

- **Zero fees** for retail traders on Paradex
- **High volume** generation from frequent trades
- **24/7 operation** maximizes XP accumulation

## ⚡ Features

- ✅ Automatic grid setup and management
- ✅ Real-time fill detection and order replacement
- ✅ Auto-rebalancing when price moves too far
- ✅ Statistics tracking (trades, volume, etc.)
- ✅ Graceful shutdown with order cleanup
- ✅ Configurable parameters (size, leverage, spacing)

## 📋 Requirements

- Python 3.9 - 3.12
- Paradex account with funds deposited
- Ubuntu/WSL (recommended) or Windows

## 🛠️ Installation

### Step 1: Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/paradex-grid-bot.git
cd paradex-grid-bot
```

### Step 2: Create virtual environment

**Linux/macOS/WSL:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure credentials

```bash
cp .env.example .env
```

Edit `.env` with your Paradex credentials:

```env
L2_ADDRESS=0x_YOUR_PARADEX_ADDRESS
L2_PRIVATE_KEY=0x_YOUR_PARADEX_PRIVATE_KEY
ENVIRONMENT=PROD
```

## 🔑 Getting Your Paradex Keys

1. Go to [app.paradex.trade](https://app.paradex.trade)
2. Connect your wallet
3. Click on your address (top right) → **Wallet**
4. Copy:
   - **L2_ADDRESS**: "Paradex Address" → Click 📋
   - **L2_PRIVATE_KEY**: Click "Copy Paradex Private Key" 🔒

> ⚠️ **Security Note**: Never share your private key. The L2 key has limited permissions (no withdrawals) but can still place trades.

## 🧪 Test Your Setup

Before running the bot, verify your configuration:

```bash
python test_connection.py
```

Expected output:
```
==================================================
🧪 PARADEX CONNECTION TEST
==================================================

📍 Environment: PROD
📍 L2 Address: 0x64c28033...47b902
📍 L2 Key: 0x571c50ec...***

🔌 Connecting to Paradex...
   ✅ Client created

📊 Testing public API...
   ✅ 45 markets found
   ✅ SOL-USD-PERP available

💰 Testing account access...
   ✅ Account accessible
   💰 Equity: $300.00

📈 Testing SOL price...
   ✅ SOL: Bid $241.50 | Ask $241.55

==================================================
✅ ALL TESTS PASSED!
==================================================
```

## 🚀 Running the Bot

```bash
python grid_bot.py
```

Output:
```
╔══════════════════════════════════════════╗
║     🚀 PARADEX GRID BOT                  ║
╠══════════════════════════════════════════╣
║  Market:     SOL-USD-PERP                ║
║  Size:       $30 × 40x = $1200/trade     ║
║  Grid:       8 × 2 = 16 orders           ║
║  Spacing:    0.35%                       ║
║  Rebalance:  1.5%                        ║
╚══════════════════════════════════════════╝

🔌 Connecting to Paradex...
✅ Connected! Equity: $300.00
🔧 Setting up grid...
📍 Center price: $241.52
🗑️ All orders cancelled
📝 [+1] SELL 4.970 @ $242.37
📝 [-1] BUY 4.970 @ $240.68
📝 [+2] SELL 4.966 @ $243.21
...
✅ 16 orders placed

✅ Bot running! Press Ctrl+C to stop
```

## ⚙️ Configuration

Edit the `Config` class in `grid_bot.py`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `MARKET` | `SOL-USD-PERP` | Trading pair |
| `SIZE_USD` | `30.0` | USD margin per order |
| `LEVERAGE` | `40` | Leverage multiplier |
| `GRID_LEVELS` | `8` | Levels per side (total = 2×) |
| `GRID_SPACING` | `0.35` | % between levels |
| `REBALANCE_PCT` | `1.5` | Rebalance threshold % |

### Example configurations:

**Conservative ($100 capital):**
```python
SIZE_USD: float = 10.0
LEVERAGE: int = 20
GRID_LEVELS: int = 5
```

**Aggressive ($500 capital):**
```python
SIZE_USD: float = 50.0
LEVERAGE: int = 40
GRID_LEVELS: int = 10
```

## 📊 Expected Performance

| Metric | Conservative | Default | Aggressive |
|--------|--------------|---------|------------|
| Capital | $100 | $300 | $500 |
| Notional/trade | $200 | $1,200 | $2,000 |
| Daily Volume | $5-10k | $15-30k | $40-80k |
| Weekly Volume | $35-70k | $100-200k | $280-560k |

*Volume depends on market volatility. Higher volatility = more fills = more volume.*

## ⚠️ Risks

| Risk | Description | Mitigation |
|------|-------------|------------|
| **Liquidation** | With 40x leverage, liquidation at ~2.5% against position | Auto-rebalance at 1.5% |
| **Strong trends** | One-sided fills if price trends hard | Rebalancing recenters grid |
| **Gap risk** | Sudden price jumps > 2.5% | Can cause partial liquidation |
| **API issues** | Connection drops | Bot handles reconnection |

## 🛑 Stopping the Bot

Press `Ctrl + C` to stop gracefully. The bot will:
1. Show final statistics
2. Cancel all open orders
3. Exit cleanly

## 📁 Project Structure

```
paradex-grid-bot/
├── grid_bot.py          # Main bot
├── test_connection.py   # Connection tester
├── requirements.txt     # Dependencies
├── .env.example         # Environment template
├── .gitignore          # Git ignore rules
├── LICENSE             # MIT License
└── README.md           # This file
```

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Open issues for bugs or feature requests
- Submit pull requests
- Improve documentation

## 📜 License

MIT License - see [LICENSE](LICENSE) file.

## ⚠️ Disclaimer

This bot is for educational purposes. Trading cryptocurrencies involves significant risk. You could lose some or all of your investment. Use at your own risk.

## 🔗 Links

- [Paradex](https://paradex.trade)
- [Paradex Documentation](https://docs.paradex.trade)
- [Paradex Python SDK](https://github.com/tradeparadex/paradex-py)

---

Made with ❤️ for the Paradex community
