"""
Start Live AI Trading System
Main entry point for real-world AI trading
"""
import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ai_real_trader import AIRealWorldTrader
from loguru import logger
from datetime import datetime
import signal

class LiveTradingManager:
    """Manages the live trading process"""
    
    def __init__(self):
        self.trader = None
        self.running = False
        
    async def start_trading(self):
        """Start the live trading system"""
        try:
            print("🚀 STARTING AI LIVE TRADING SYSTEM")
            print("=" * 60)
            
            # Initialize trader
            print("📋 Initializing AI Trading System...")
            self.trader = AIRealWorldTrader()
            print("   ✅ AI Trading System ready")
            
            # Check market status
            current_market = self.trader.get_current_market()
            print(f"📊 Current Market Status: {current_market}")
            
            if current_market == "CLOSED":
                print("⏰ Markets are currently closed.")
                print("📅 Next trading sessions:")
                print("   🇮🇳 Indian Market: 9:30 AM - 3:30 PM IST")
                print("   🇺🇸 US Market: 7:00 PM - 1:30 AM IST")
                print("\\n🔄 System will monitor and trade when markets open...")
            
            self.running = True
            
            # Main trading loop
            while self.running:
                try:
                    current_time = datetime.now()
                    current_market = self.trader.get_current_market()
                    
                    if current_market == "INDIAN":
                        print(f"\\n🇮🇳 {current_time.strftime('%H:%M:%S')} - INDIAN MARKET ACTIVE")
                        await self.trade_indian_market()
                        
                    elif current_market == "US":
                        print(f"\\n🇺🇸 {current_time.strftime('%H:%M:%S')} - US MARKET ACTIVE")
                        await self.trade_us_market()
                        
                    else:
                        # Markets closed - wait and monitor
                        print(f"\\r💤 {current_time.strftime('%H:%M:%S')} - Markets closed, monitoring...", end="", flush=True)
                    
                    # Wait 30 seconds before next check
                    await asyncio.sleep(30)
                    
                except KeyboardInterrupt:
                    print("\\n\\n⏹️ Shutting down trading system...")
                    break
                except Exception as e:
                    logger.error(f"Trading loop error: {e}")
                    await asyncio.sleep(60)  # Wait 1 minute on error
            
        except Exception as e:
            logger.error(f"Failed to start trading system: {e}")
            
    async def trade_indian_market(self):
        """Execute Indian market trading"""
        try:
            opportunities = await self.trader.get_indian_market_opportunities()  # type: ignore
            
            if opportunities:
                print(f"   📊 Found {len(opportunities)} Indian market opportunities")
                
                for opportunity in opportunities[:3]:  # Limit to top 3
                    symbol = opportunity['symbol']
                    confidence = opportunity['confidence']
                    
                    if confidence > 0.7:  # High confidence trades only
                        print(f"   🎯 Trading {symbol} (confidence: {confidence:.1%})")
                        # Execute trade with proper parameters
                        signal = opportunity.get('signal', 'BUY')
                        amount = opportunity.get('amount', 10000)
                        await self.trader.execute_indian_trade(symbol, signal, amount)  # type: ignore
                        await asyncio.sleep(5)  # Brief pause between trades
            else:
                print("   📊 No high-quality opportunities found")
                
        except Exception as e:
            logger.error(f"Indian market trading error: {e}")
            
    async def trade_us_market(self):
        """Execute US market trading"""
        try:
            opportunities = await self.trader.get_us_market_opportunities()  # type: ignore
            
            if opportunities:
                print(f"   📊 Found {len(opportunities)} US market opportunities")
                
                for opportunity in opportunities[:3]:  # Limit to top 3
                    symbol = opportunity['symbol']
                    confidence = opportunity['confidence']
                    
                    if confidence > 0.7:  # High confidence trades only
                        print(f"   🎯 Trading {symbol} (confidence: {confidence:.1%})")
                        # Execute trade with proper parameters
                        signal = opportunity.get('signal', 'BUY')
                        amount = opportunity.get('amount', 5000)
                        await self.trader.execute_us_trade(symbol, signal, amount)  # type: ignore
                        await asyncio.sleep(5)  # Brief pause between trades
            else:
                print("   📊 No high-quality opportunities found")
                
        except Exception as e:
            logger.error(f"US market trading error: {e}")
    
    def stop_trading(self):
        """Stop the trading system"""
        self.running = False
        print("\\n🛑 Trading system stop requested")

async def main():
    """Main entry point"""
    manager = LiveTradingManager()
    
    # Handle graceful shutdown
    def signal_handler(signum, frame):
        print("\\n\\n🛑 Received shutdown signal")
        manager.stop_trading()
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Start trading
    await manager.start_trading()
    
    print("\\n📊 Trading session ended.")
    print("💰 Check your virtual portfolio for results!")

if __name__ == "__main__":
    print("🤖 AI LIVE TRADING SYSTEM v1.0")
    print("💰 Virtual Capital: ₹5,00,000")
    print("🌍 Markets: Indian (NSE/BSE) + US (NASDAQ/NYSE)")
    print("⚡ AI Models: XGBoost + LightGBM")
    print()
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\\n👋 Trading system shut down successfully!")
    except Exception as e:
        print(f"\\n❌ System error: {e}")
        logger.error(f"Main system error: {e}")