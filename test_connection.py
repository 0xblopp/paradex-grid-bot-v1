"""
Test Paradex Connection
=======================
Run this script before the main bot to verify your configuration.
"""

import os
from dotenv import load_dotenv

load_dotenv()


def safe_get(obj, key, default=None):
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def main():
    print("=" * 50)
    print("🧪 PARADEX CONNECTION TEST")
    print("=" * 50)
    
    # 1. Check environment variables
    l2_address = os.getenv("L2_ADDRESS", "")
    l2_private_key = os.getenv("L2_PRIVATE_KEY", "")
    env_str = os.getenv("ENVIRONMENT", "PROD").upper()
    
    print(f"\n📍 Environment: {env_str}")
    
    if not l2_address:
        print("❌ L2_ADDRESS not set in .env")
        return
    print(f"📍 L2 Address: {l2_address[:12]}...{l2_address[-6:]}")
    
    if not l2_private_key:
        print("❌ L2_PRIVATE_KEY not set in .env")
        return
    print(f"📍 L2 Key: {l2_private_key[:12]}...***")
    
    # 2. Import SDK
    print("\n🔌 Importing SDK...")
    try:
        from paradex_py import ParadexSubkey
        from paradex_py.environment import PROD, TESTNET
        print("   ✅ SDK imported")
    except ImportError as e:
        print(f"   ❌ Import error: {e}")
        print("   💡 Run: pip install paradex_py")
        return
    
    # 3. Connect
    print("\n🔌 Connecting to Paradex...")
    try:
        env = PROD if env_str in ["PROD", "MAINNET"] else TESTNET
        print(f"   📍 Using: {env}")
        
        paradex = ParadexSubkey(
            env=env,
            l2_private_key=l2_private_key,
            l2_address=l2_address
        )
        print("   ✅ Client created")
    except Exception as e:
        print(f"   ❌ Connection error: {e}")
        import traceback
        traceback.print_exc()
        return
    
    # 4. Test public API
    print("\n📊 Testing public API...")
    try:
        markets = paradex.api_client.fetch_markets()
        results = safe_get(markets, 'results', [])
        print(f"   ✅ {len(results)} markets found")
        
        sol_found = False
        for m in results:
            if safe_get(m, 'symbol') == "SOL-USD-PERP":
                sol_found = True
                break
        
        if sol_found:
            print("   ✅ SOL-USD-PERP available")
        else:
            print("   ⚠️ SOL-USD-PERP not found")
    except Exception as e:
        print(f"   ❌ API error: {e}")
        return
    
    # 5. Test account
    print("\n💰 Testing account access...")
    try:
        account = paradex.api_client.fetch_account_summary()
        equity = safe_get(account, 'equity', 'N/A')
        free_collateral = safe_get(account, 'free_collateral', 'N/A')
        print(f"   ✅ Account accessible")
        print(f"   💰 Equity: ${equity}")
        print(f"   💵 Free Collateral: ${free_collateral}")
    except Exception as e:
        print(f"   ❌ Account error: {e}")
        print("   💡 Make sure you've onboarded on Paradex")
        return
    
    # 6. Test BBO
    print("\n📈 Testing SOL price...")
    try:
        bbo = paradex.api_client.fetch_bbo("SOL-USD-PERP")
        bid = safe_get(bbo, 'bid', 'N/A')
        ask = safe_get(bbo, 'ask', 'N/A')
        print(f"   ✅ SOL: Bid ${bid} | Ask ${ask}")
    except Exception as e:
        print(f"   ❌ BBO error: {e}")
        return
    
    # Success
    print("\n" + "=" * 50)
    print("✅ ALL TESTS PASSED!")
    print("=" * 50)
    print("\n🚀 You can now run the bot:")
    print("   python grid_bot.py")


if __name__ == "__main__":
    main()
