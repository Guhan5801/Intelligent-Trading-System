"""
Main Trading System Entry Point
Orchestrates all components of the intelligent trading system
"""
import asyncio
import signal
import sys
import os
from datetime import datetime
from loguru import logger

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.trading_system.core.config import get_config
from src.trading_system.core.orchestrator import MultiMarketOrchestrator
from src.trading_system.execution.risk_manager import RiskManager
from src.trading_system.models.feature_engineering import FeatureEngineer
from src.trading_system.analytics.performance_tracker import PerformanceTracker
try:
    from src.trading_system.dashboard.streamlit_app import run_dashboard
except ImportError:
    def run_dashboard():
        print("Dashboard not available. Please install streamlit.")


class IntelligentTradingSystem:
    """Main trading system coordinator"""
    
    def __init__(self):
        self.config = get_config()
        self.orchestrator = MultiMarketOrchestrator()
        self.risk_manager = RiskManager()
        self.feature_engineer = FeatureEngineer()
        self.performance_tracker = PerformanceTracker()
        
        self._running = False
        self._setup_logging()
        
    def _setup_logging(self):
        """Configure logging"""
        log_format = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
        
        logger.remove()  # Remove default handler
        logger.add(
            sys.stdout,
            format=log_format,
            level=self.config.log_level,
            colorize=True
        )
        
        # File logging
        logger.add(
            "logs/trading_system_{time:YYYY-MM-DD}.log",
            format=log_format,
            level="INFO",
            rotation="1 day",
            retention="30 days",
            compression="zip"
        )
        
        logger.info("Logging configured")
    
    async def start(self):
        """Start the trading system"""
        try:
            logger.info("=" * 80)
            logger.info("INTELLIGENT CROSS-MARKET TRADING SYSTEM")
            logger.info("AI-Driven Learning System for Indian and US Markets")
            logger.info("=" * 80)
            
            # Setup signal handlers for graceful shutdown
            signal.signal(signal.SIGINT, self._signal_handler)
            signal.signal(signal.SIGTERM, self._signal_handler)
            
            # Start components
            logger.info("Starting system components...")
            
            # Start orchestrator
            await self.orchestrator.start()
            
            # Start risk manager
            await self.risk_manager.start_monitoring()
            
            # Start performance tracking
            await self.performance_tracker.start()
            
            self._running = True
            
            # System status check
            await self._system_health_check()
            
            # Start main trading loop
            logger.info("System startup complete. Beginning trading operations...")
            await self._main_trading_loop()
            
        except Exception as e:
            logger.error(f"Error starting trading system: {e}")
            await self.stop()
    
    async def stop(self):
        """Stop the trading system"""
        if not self._running:
            return
        
        logger.info("Shutting down trading system...")
        self._running = False
        
        try:
            # Stop components in reverse order
            await self.performance_tracker.stop()
            await self.risk_manager.stop_monitoring()
            await self.orchestrator.stop()
            
            logger.info("Trading system shutdown complete")
            
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}, initiating graceful shutdown...")
        asyncio.create_task(self.stop())
    
    async def _system_health_check(self):
        """Perform system health check"""
        logger.info("Performing system health check...")
        
        # Check API connections
        from core.orchestrator import MarketRegion
        
        # US market connection
        us_connected = self.orchestrator.is_connected(MarketRegion.US)
        logger.info(f"US Market (Alpaca) Connection: {'✓' if us_connected else '✗'}")
        
        # Indian market connection
        india_connected = self.orchestrator.is_connected(MarketRegion.INDIA)
        logger.info(f"Indian Market (Angel One) Connection: {'✓' if india_connected else '✗'}")
        
        # Get account information
        if us_connected:
            us_account = await self.orchestrator.get_account_info(MarketRegion.US)
            logger.info(f"US Account Value: ${us_account.get('portfolio_value', 0):,.2f}")
        
        if india_connected:
            india_account = await self.orchestrator.get_account_info(MarketRegion.INDIA)
            logger.info(f"Indian Account Connected: {bool(india_account)}")
        
        # Check market status
        us_status = self.orchestrator.get_market_status(MarketRegion.US)
        india_status = self.orchestrator.get_market_status(MarketRegion.INDIA)
        
        logger.info(f"US Market Status: {us_status.value}")
        logger.info(f"Indian Market Status: {india_status.value}")
        
        # Risk manager status
        risk_summary = self.risk_manager.get_risk_summary()
        logger.info(f"Portfolio Value: ${risk_summary['current_status']['portfolio_value']:,.2f}")
        logger.info(f"Active Positions: {risk_summary['current_status']['position_count']}")
        
        logger.info("System health check complete")
    
    async def _main_trading_loop(self):
        """Main trading loop"""
        logger.info("Starting main trading loop...")
        
        while self._running:
            try:
                # Market monitoring and signal generation
                await self._process_market_signals()
                
                # Risk monitoring
                await self._monitor_risk_metrics()
                
                # Performance tracking
                await self._update_performance_metrics()
                
                # Cross-market opportunity detection
                await self._scan_cross_market_opportunities()
                
                # Sleep between iterations
                await asyncio.sleep(60)  # 1-minute intervals
                
            except Exception as e:
                logger.error(f"Error in main trading loop: {e}")
                await asyncio.sleep(60)
    
    async def _process_market_signals(self):
        """Process market signals and generate trading decisions"""
        try:
            from core.orchestrator import MarketRegion
            
            # Check if any markets are open
            us_open = self.orchestrator.is_market_open(MarketRegion.US)
            india_open = self.orchestrator.is_market_open(MarketRegion.INDIA)
            
            if not (us_open or india_open):
                return  # No markets open
            
            # Get watchlist symbols
            watchlist = self._get_watchlist()
            
            for symbol_info in watchlist:
                symbol = symbol_info['symbol']
                region = symbol_info['region']
                
                # Skip if market not open
                if region == MarketRegion.US and not us_open:
                    continue
                if region == MarketRegion.INDIA and not india_open:
                    continue
                
                # Generate signals for symbol
                await self._analyze_symbol(symbol, region)
                
        except Exception as e:
            logger.error(f"Error processing market signals: {e}")
    
    async def _analyze_symbol(self, symbol: str, region):
        """Analyze a specific symbol and generate trading signals"""
        try:
            # Get recent price data
            historical_data = await self.orchestrator.get_historical_data(
                region, [symbol], timeframe="1Day", days_back=100
            )
            
            if historical_data is None or historical_data.empty:
                return
            
            # Create features
            features = self.feature_engineer.create_technical_features(historical_data)
            
            # Simple trading logic (placeholder for ML model)
            latest_features = features.iloc[-1]
            
            # Example signal generation
            signal = self._generate_simple_signal(latest_features)
            
            if signal != 0:  # Non-zero signal means trade
                await self._execute_signal(symbol, region, signal, latest_features)
                
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
    
    def _generate_simple_signal(self, features) -> int:
        """Generate simple trading signal (placeholder for ML model)"""
        try:
            # Simple moving average crossover strategy
            if 'sma_20' in features and 'sma_50' in features:
                if features['sma_20'] > features['sma_50'] * 1.02:  # 2% above
                    return 1  # Buy signal
                elif features['sma_20'] < features['sma_50'] * 0.98:  # 2% below
                    return -1  # Sell signal
            
            # RSI-based signals
            if 'rsi_14' in features:
                if features['rsi_14'] < 30:  # Oversold
                    return 1
                elif features['rsi_14'] > 70:  # Overbought
                    return -1
            
            return 0  # No signal
            
        except Exception as e:
            logger.error(f"Error generating signal: {e}")
            return 0
    
    async def _execute_signal(self, symbol: str, region, signal: int, features):
        """Execute trading signal"""
        try:
            current_price = features.get('close', 0)
            if current_price <= 0:
                return
            
            # Calculate position size
            stop_loss = current_price * (0.95 if signal > 0 else 1.05)
            quantity, risk_amount = self.risk_manager.calculate_position_size(
                symbol, current_price, stop_loss, region
            )
            
            if quantity <= 0:
                return
            
            # Validate order
            side = "buy" if signal > 0 else "sell"
            is_valid, reason = await self.risk_manager.validate_order(
                symbol, quantity, side, current_price, region
            )
            
            if not is_valid:
                logger.warning(f"Order validation failed for {symbol}: {reason}")
                return
            
            # Place order
            order_id = await self.orchestrator.place_order(
                region, symbol, quantity, side, "market"
            )
            
            if order_id:
                logger.info(f"Order placed: {order_id} - {side.upper()} {quantity} {symbol}")
                
                # Add to risk manager (simplified)
                from execution.risk_manager import Position
                position = Position(
                    symbol=symbol,
                    region=region,
                    quantity=quantity if signal > 0 else -quantity,
                    entry_price=current_price,
                    current_price=current_price,
                    unrealized_pnl=0,
                    stop_loss=stop_loss,
                    risk_amount=risk_amount
                )
                self.risk_manager.add_position(position)
                
        except Exception as e:
            logger.error(f"Error executing signal for {symbol}: {e}")
    
    def _get_watchlist(self):
        """Get trading watchlist"""
        from core.orchestrator import MarketRegion
        
        # Default watchlist
        return [
            {'symbol': 'AAPL', 'region': MarketRegion.US},
            {'symbol': 'MSFT', 'region': MarketRegion.US},
            {'symbol': 'GOOGL', 'region': MarketRegion.US},
            {'symbol': 'TSLA', 'region': MarketRegion.US},
            {'symbol': 'SPY', 'region': MarketRegion.US},
            # Add Indian symbols when Angel One is configured
            # {'symbol': 'TCS', 'region': MarketRegion.INDIA},
            # {'symbol': 'RELIANCE', 'region': MarketRegion.INDIA},
        ]
    
    async def _monitor_risk_metrics(self):
        """Monitor risk metrics"""
        try:
            risk_summary = self.risk_manager.get_risk_summary()
            
            # Log critical metrics every 5 minutes
            current_time = datetime.now()
            if current_time.minute % 5 == 0:
                logger.info(f"Risk Summary - Positions: {risk_summary['current_status']['position_count']}, "
                          f"Daily P&L: ${risk_summary['current_status']['daily_pnl']:.2f}")
                
        except Exception as e:
            logger.error(f"Error monitoring risk metrics: {e}")
    
    async def _update_performance_metrics(self):
        """Update performance tracking"""
        try:
            # Update performance metrics
            await self.performance_tracker.update_metrics()
            
        except Exception as e:
            logger.error(f"Error updating performance metrics: {e}")
    
    async def _scan_cross_market_opportunities(self):
        """Scan for cross-market trading opportunities"""
        try:
            opportunities = self.orchestrator.get_cross_market_opportunities()
            
            # Log any identified opportunities
            for opp_type, opportunities_list in opportunities.items():
                if opportunities_list:
                    logger.info(f"Cross-market opportunity detected: {opp_type}")
                    
        except Exception as e:
            logger.error(f"Error scanning cross-market opportunities: {e}")
    
    async def setup_angel_one(self, api_key: str, client_id: str, password: str, totp_secret: str):
        """Setup Angel One credentials"""
        try:
            success = await self.orchestrator.setup_angel_one_credentials(
                api_key, client_id, password, totp_secret
            )
            
            if success:
                logger.info("Angel One credentials configured successfully")
                await self._system_health_check()  # Re-run health check
            else:
                logger.error("Failed to configure Angel One credentials")
                
            return success
            
        except Exception as e:
            logger.error(f"Error setting up Angel One: {e}")
            return False


async def main():
    """Main entry point"""
    try:
        # Create and start trading system
        trading_system = IntelligentTradingSystem()
        
        # Display startup banner
        print("\n" + "=" * 80)
        print("INTELLIGENT CROSS-MARKET TRADING SYSTEM")
        print("AI-Driven Learning System for Indian and US Markets")
        print("=" * 80)
        print(f"Environment: {trading_system.config.environment}")
        print(f"Alpaca API: {'Configured' if trading_system.config.alpaca_api_key else 'Not Configured'}")
        print(f"Angel One API: {'Configured' if trading_system.config.angel_one_api_key else 'Not Configured'}")
        print("=" * 80 + "\n")
        
        # Start the system
        await trading_system.start()
        
    except KeyboardInterrupt:
        logger.info("System interrupted by user")
    except Exception as e:
        logger.error(f"System error: {e}")
    finally:
        logger.info("System shutdown complete")


if __name__ == "__main__":
    # Run the system
    asyncio.run(main())