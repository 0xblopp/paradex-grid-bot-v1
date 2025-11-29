"""
Paradex SOL Grid Trading Bot
============================
Bot de grid trading automatisé pour farmer les XP sur Paradex.

GitHub: https://github.com/YOUR_USERNAME/paradex-grid-bot
License: MIT
"""

import os
import time
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, ROUND_DOWN
from dotenv import load_dotenv

load_dotenv()

from paradex_py import ParadexSubkey
from paradex_py.environment import PROD, TESTNET
from paradex_py.common.order import Order, OrderType, OrderSide


def safe_get(obj, key, default=None):
    """Safely get attribute from object or dict."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


@dataclass
class Config:
    """Bot configuration - Modify these values to customize behavior."""
    
    # === CREDENTIALS (from .env file) ===
    L2_ADDRESS: str = field(default_factory=lambda: os.getenv("L2_ADDRESS", ""))
    L2_PRIVATE_KEY: str = field(default_factory=lambda: os.getenv("L2_PRIVATE_KEY", ""))
    
    # === MARKET ===
    MARKET: str = "SOL-USD-PERP"  # Trading pair
    
    # === POSITION SIZING ===
    SIZE_USD: float = 30.0   # USD per grid level (margin)
    LEVERAGE: int = 40       # Leverage multiplier (notional = SIZE_USD * LEVERAGE)
    
    # === GRID PARAMETERS ===
    GRID_LEVELS: int = 8     # Number of levels above AND below (total = 2x)
    GRID_SPACING: float = 0.35  # Percentage between each level
    
    # === SAFETY ===
    REBALANCE_PCT: float = 1.5  # Rebalance grid if price moves this much %
    
    @property
    def ENV(self):
        """Get environment (PROD or TESTNET) from .env file."""
        env_str = os.getenv("ENVIRONMENT", "PROD").upper()
        return PROD if env_str in ["PROD", "MAINNET"] else TESTNET
    
    @property
    def notional(self):
        """Calculate notional value per trade."""
        return self.SIZE_USD * self.LEVERAGE


@dataclass
class Stats:
    """Trading statistics tracker."""
    start: datetime = field(default_factory=datetime.now)
    trades: int = 0
    volume: float = 0.0
    rebalances: int = 0
    
    def add_trade(self, vol: float):
        self.trades += 1
        self.volume += vol
    
    def hours(self) -> float:
        return (datetime.now() - self.start).total_seconds() / 3600
    
    def show(self):
        h = self.hours()
        vph = self.volume / h if h > 0 else 0
        print(f"""
╔══════════════════════════════════════════╗
║            📊 STATISTICS                 ║
╠══════════════════════════════════════════╣
║  Runtime:     {h:>10.1f} hours           ║
║  Trades:      {self.trades:>10}               ║
║  Volume:      ${self.volume:>13,.0f}          ║
║  Volume/Hour: ${vph:>13,.0f}          ║
║  Rebalances:  {self.rebalances:>10}               ║
╚══════════════════════════════════════════╝
""")


class GridBot:
    """
    Grid Trading Bot for Paradex.
    
    Strategy:
    - Places BUY orders below current price
    - Places SELL orders above current price
    - When an order fills, places opposite order
    - Profits from price oscillations
    - Generates high volume for XP farming
    """
    
    def __init__(self, config: Config):
        self.config = config
        self.paradex = None
        self.grid_orders = {}
        self.center_price = 0.0
        self.stats = Stats()
        self.running = False
        self.price_dec = 2
        self.size_dec = 3
    
    def connect(self) -> bool:
        """Connect to Paradex API."""
        print("🔌 Connecting to Paradex...")
        try:
            self.paradex = ParadexSubkey(
                env=self.config.ENV,
                l2_private_key=self.config.L2_PRIVATE_KEY,
                l2_address=self.config.L2_ADDRESS
            )
            
            # Get account info
            account = self.paradex.api_client.fetch_account_summary()
            equity = safe_get(account, 'equity', 0)
            print(f"✅ Connected! Equity: ${equity}")
            
            # Get market info
            markets = self.paradex.api_client.fetch_markets()
            results = safe_get(markets, 'results', [])
            for m in results:
                if safe_get(m, 'symbol') == self.config.MARKET:
                    self.price_dec = int(safe_get(m, 'price_decimals', 2))
                    self.size_dec = int(safe_get(m, 'quantity_decimals', 3))
                    print(f"📊 {self.config.MARKET}: {self.price_dec} price decimals, {self.size_dec} size decimals")
            
            return True
            
        except Exception as e:
            print(f"❌ Connection error: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_price(self) -> float:
        """Get current mid price for the market."""
        try:
            bbo = self.paradex.api_client.fetch_bbo(self.config.MARKET)
            bid = float(safe_get(bbo, 'bid', 0))
            ask = float(safe_get(bbo, 'ask', 0))
            return (bid + ask) / 2
        except:
            return 0
    
    def calc_size(self, price: float) -> float:
        """Calculate order size in base asset."""
        size = self.config.notional / price
        size = float(Decimal(str(size)).quantize(
            Decimal(f"0.{'0' * self.size_dec}"),
            rounding=ROUND_DOWN
        ))
        return max(size, 0.01)
    
    def place_order(self, level: int, price: float, side: str) -> str:
        """Place a grid order."""
        try:
            size = self.calc_size(price)
            
            order = Order(
                market=self.config.MARKET,
                order_type=OrderType.Limit,
                order_side=OrderSide.Buy if side == "BUY" else OrderSide.Sell,
                size=Decimal(str(size)),
                limit_price=Decimal(str(price)),
                client_id=f"grid_{level}_{int(time.time())}",
                instruction="POST_ONLY"
            )
            
            result = self.paradex.api_client.submit_order(order)
            order_id = safe_get(result, 'id', '')
            
            print(f"📝 [{level:+d}] {side} {size:.3f} @ ${price:.2f}")
            self.grid_orders[level] = {
                "id": order_id,
                "price": price,
                "side": side,
                "size": size
            }
            return order_id
            
        except Exception as e:
            print(f"❌ Order error [{level}]: {e}")
            return None
    
    def cancel_all(self):
        """Cancel all open orders."""
        try:
            self.paradex.api_client.cancel_all_orders({"market": self.config.MARKET})
            self.grid_orders.clear()
            print("🗑️ All orders cancelled")
        except Exception as e:
            print(f"⚠️ Cancel error: {e}")
    
    def setup_grid(self) -> bool:
        """Setup the initial grid of orders."""
        print("🔧 Setting up grid...")
        
        self.center_price = self.get_price()
        if self.center_price <= 0:
            print("❌ Could not get price")
            return False
        
        print(f"📍 Center price: ${self.center_price:.2f}")
        
        # Cancel existing orders
        self.cancel_all()
        
        # Place grid orders
        spacing = self.config.GRID_SPACING / 100
        for i in range(1, self.config.GRID_LEVELS + 1):
            # SELL orders above
            sell_price = round(self.center_price * (1 + spacing * i), self.price_dec)
            self.place_order(i, sell_price, "SELL")
            
            # BUY orders below
            buy_price = round(self.center_price * (1 - spacing * i), self.price_dec)
            self.place_order(-i, buy_price, "BUY")
            
            time.sleep(0.15)
        
        print(f"✅ {len(self.grid_orders)} orders placed")
        return True
    
    def check_fills(self):
        """Check for filled orders and replace them."""
        try:
            open_orders = self.paradex.api_client.fetch_orders({"market": self.config.MARKET})
            results = safe_get(open_orders, 'results', [])
            
            open_ids = set()
            for o in results:
                if safe_get(o, 'status') == "OPEN":
                    open_ids.add(safe_get(o, 'id'))
            
            for level, data in list(self.grid_orders.items()):
                if data["id"] and data["id"] not in open_ids:
                    # Order filled!
                    vol = data["price"] * data["size"]
                    self.stats.add_trade(vol)
                    print(f"💰 FILL [{level:+d}] {data['side']} @ ${data['price']:.2f} (${vol:.0f})")
                    
                    # Place opposite order
                    opposite = "SELL" if data["side"] == "BUY" else "BUY"
                    spacing = self.config.GRID_SPACING / 100
                    new_price = data["price"] * (1 + spacing if opposite == "SELL" else 1 - spacing)
                    new_price = round(new_price, self.price_dec)
                    self.place_order(level, new_price, opposite)
                    
        except Exception as e:
            print(f"⚠️ Check fills error: {e}")
    
    def check_rebalance(self):
        """Check if grid needs rebalancing."""
        if self.center_price <= 0:
            return
        
        current = self.get_price()
        if current <= 0:
            return
        
        deviation = abs(current - self.center_price) / self.center_price * 100
        if deviation > self.config.REBALANCE_PCT:
            print(f"🔄 Rebalancing grid ({deviation:.1f}% deviation)")
            self.stats.rebalances += 1
            self.setup_grid()
    
    def run(self):
        """Main bot loop."""
        c = self.config
        print(f"""
╔══════════════════════════════════════════╗
║     🚀 PARADEX GRID BOT                  ║
╠══════════════════════════════════════════╣
║  Market:     {c.MARKET:<24}  ║
║  Size:       ${c.SIZE_USD:.0f} × {c.LEVERAGE}x = ${c.notional:.0f}/trade       ║
║  Grid:       {c.GRID_LEVELS} × 2 = {c.GRID_LEVELS * 2} orders              ║
║  Spacing:    {c.GRID_SPACING}%                          ║
║  Rebalance:  {c.REBALANCE_PCT}%                          ║
╚══════════════════════════════════════════╝
""")
        
        if not self.connect():
            return
        
        if not self.setup_grid():
            return
        
        self.running = True
        print("\n✅ Bot running! Press Ctrl+C to stop\n")
        
        last_check = last_rebal = last_stats = time.time()
        
        try:
            while self.running:
                time.sleep(1)
                
                # Check for fills every 5 seconds
                if time.time() - last_check > 5:
                    self.check_fills()
                    last_check = time.time()
                
                # Check rebalance every 30 seconds
                if time.time() - last_rebal > 30:
                    self.check_rebalance()
                    last_rebal = time.time()
                
                # Show stats every 5 minutes
                if time.time() - last_stats > 300:
                    self.stats.show()
                    last_stats = time.time()
                    
        except KeyboardInterrupt:
            print("\n⏹️ Stopping...")
        finally:
            self.stats.show()
            self.cancel_all()
            print("👋 Goodbye!")


def main():
    """Entry point."""
    config = Config()
    
    if not config.L2_ADDRESS or not config.L2_PRIVATE_KEY:
        print("❌ Missing credentials!")
        print("   Configure your .env file with:")
        print("   - L2_ADDRESS")
        print("   - L2_PRIVATE_KEY")
        print("   - ENVIRONMENT=PROD")
        print("\n   Get these from: app.paradex.trade → Wallet")
        return
    
    bot = GridBot(config)
    bot.run()


if __name__ == "__main__":
    main()
