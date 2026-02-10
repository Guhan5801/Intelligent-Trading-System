"""
Real-World AI Trading Launcher
Starts the AI trading system for live market execution
Indian Market: 9:30 AM - 3:30 PM IST
US Market: 7:00 PM - 1:30 AM IST
"""
import asyncio
import pytz
from datetime import datetime
from loguru import logger
import sys
import os

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def display_trading_banner():
    """Display trading system banner"""
    print("=" * 80)
    print("🤖 AI REAL-WORLD TRADING SYSTEM")
    print("Virtual Capital with Real Market Execution")
    print("=" * 80)
    print("📊 TRADING SCHEDULE (IST Timezone):")
    print("🇮🇳 Indian Market: 09:30 AM - 03:30 PM (NSE/BSE)")
    print("🇺🇸 US Market:     07:00 PM - 01:30 AM (NASDAQ/NYSE)")
    print()
    print("💰 VIRTUAL CAPITAL ALLOCATION:")
    print("   Total Virtual Capital: ₹5,00,000")
    print("   Indian Markets: ₹3,00,000 (60%)")
    print("   US Markets: ₹2,00,000 (40%)")
    print()
    print("⚙️ AI TRADING PARAMETERS:")
    print("   Max Position Size: ₹50,000")
    print("   Risk per Trade: 2%")
    print("   Profit Target: 6%")
    print("   Stop Loss: 3%")
    print("=" * 80)

def check_market_status():
    """Check current market status"""
    ist = pytz.timezone('Asia/Kolkata')
    now = datetime.now(ist)
    current_time = now.time()
    current_day = now.strftime("%A")
    
    # Indian Market Status
    indian_open = False
    if current_day in ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]:
        if datetime.strptime("09:30", "%H:%M").time() <= current_time <= datetime.strptime("15:30", "%H:%M").time():
            indian_open = True
    
    # US Market Status (in IST)
    us_open = False
    if current_day in ["Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]:
        if current_time >= datetime.strptime("19:00", "%H:%M").time() or current_time <= datetime.strptime("01:30", "%H:%M").time():
            us_open = True
    
    print(f"⏰ Current Time (IST): {now.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🇮🇳 Indian Market: {'🟢 OPEN' if indian_open else '🔴 CLOSED'}")
    print(f"🇺🇸 US Market: {'🟢 OPEN' if us_open else '🔴 CLOSED'}")
    print()
    
    return indian_open, us_open

async def test_connections():
    """Test API connections"""
    print("🔧 Testing API Connections...")
    
    try:
        from data.alpaca_connector import AlpacaConnector
        from data.angel_one_connector import AngelOneConnector
        
        # Test Alpaca
        alpaca = AlpacaConnector()
        alpaca_account = await alpaca.get_account_info()
        alpaca_status = "✅ Connected" if alpaca_account else "❌ Failed"
        print(f"🇺🇸 Alpaca (US Markets): {alpaca_status}")
        
        # Test Angel One
        angel_one = AngelOneConnector()
        angel_profile = await angel_one.get_profile()
        angel_status = "✅ Connected" if angel_profile and 'error' not in angel_profile else "❌ Failed"
        print(f"🇮🇳 Angel One (Indian Markets): {angel_status}")
        
        if alpaca_account and angel_profile and 'error' not in angel_profile:
            print("🎉 All connections successful! Ready for trading.")
            return True
        else:
            print("⚠️ Some connections failed. Check your API credentials.")
            return False
            
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False

async def start_trading_system():
    """Start the main trading system"""
    try:
        print("🚀 Starting AI Trading System...")
        
        # Import and start the AI trader
        from ai_real_trader import ai_trader
        await ai_trader.run_trading_session()
        
    except KeyboardInterrupt:
        print("\n⏹️ Trading system stopped by user")
    except Exception as e:
        print(f"❌ Trading system error: {e}")
        logger.error(f"Trading system error: {e}")

async def main():
    """Main launcher function"""
    display_trading_banner()
    
    # Check market status
    indian_open, us_open = check_market_status()
    
    if not indian_open and not us_open:
        print("⏸️ No markets are currently open.")
        print("The system will wait and start trading when markets open.")
        print()
    
    # Test connections
    connections_ok = await test_connections()
    print()
    
    if not connections_ok:
        print("❌ Cannot start trading without proper API connections.")
        print("Please check your .env file and ensure all credentials are correct.")
        return
    
    # Start trading system
    try:
        print("🤖 Initializing AI Trading Engine...")
        print("📊 The system will:")
        print("   • Monitor both markets during trading hours")
        print("   • Generate AI-driven trading signals")
        print("   • Execute real trades with virtual capital")
        print("   • Track performance and P&L")
        print("   • Apply risk management automatically")
        print()
        print("Press Ctrl+C to stop the trading system")
        print("=" * 80)
        
        await start_trading_system()
        
    except KeyboardInterrupt:
        print("\n" + "=" * 80)
        print("🛑 AI Trading System Stopped")
        print("Thank you for using the Intelligent Cross-Market Trading System!")
        print("=" * 80)

if __name__ == "__main__":
    asyncio.run(main())