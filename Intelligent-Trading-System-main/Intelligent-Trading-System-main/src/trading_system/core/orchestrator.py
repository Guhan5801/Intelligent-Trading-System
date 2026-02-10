"""
Multi-Market Orchestrator
Manages trading sessions across Indian and US markets with timezone awareness
"""
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime, time
import pytz
from enum import Enum
from loguru import logger

try:
    from ..data.alpaca_connector import AlpacaConnector
    from ..data.angel_one_connector import AngelOneConnector
    from ..core.config import get_config
except ImportError:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from data.alpaca_connector import AlpacaConnector
    from data.angel_one_connector import AngelOneConnector
    from core.config import get_config


class MarketSession(Enum):
    CLOSED = "closed"
    PRE_MARKET = "pre_market"
    REGULAR = "regular"
    AFTER_HOURS = "after_hours"


class MarketRegion(Enum):
    US = "us"
    INDIA = "india"


class MultiMarketOrchestrator:
    """Orchestrates trading operations across multiple markets"""
    
    def __init__(self):
        self.config = get_config()
        
        # Initialize connectors
        self.alpaca = AlpacaConnector()
        self.angel_one = AngelOneConnector()
        
        # Timezone setup
        self.ist = pytz.timezone(self.config.ist_timezone)
        self.est = pytz.timezone(self.config.est_timezone)
        
        # Market status
        self.market_status = {
            MarketRegion.US: MarketSession.CLOSED,
            MarketRegion.INDIA: MarketSession.CLOSED
        }
        
        # Connection status
        self.connection_status = {
            MarketRegion.US: False,
            MarketRegion.INDIA: False
        }
        
        # Active tasks
        self._monitoring_task = None
        self._running = False
    
    async def start(self):
        """Start the multi-market orchestrator"""
        logger.info("Starting Multi-Market Orchestrator")
        
        # Test connections
        await self._test_connections()
        
        # Start monitoring
        self._running = True
        self._monitoring_task = asyncio.create_task(self._monitor_markets())
        
        # Start AI real-world trading
        try:
            import sys
            import os
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
            sys.path.insert(0, project_root)
            from ai_trader_enhanced import EnhancedAITrader
            ai_trader = EnhancedAITrader()
            asyncio.create_task(ai_trader.run())
            logger.info("🤖 AI Real-World Trader started")
        except Exception as e:
            logger.warning(f"Could not start AI trader: {e}")
        
        logger.info("Multi-Market Orchestrator started successfully")
    
    async def stop(self):
        """Stop the orchestrator"""
        logger.info("Stopping Multi-Market Orchestrator")
        
        self._running = False
        if self._monitoring_task:
            self._monitoring_task.cancel()
            try:
                await self._monitoring_task
            except asyncio.CancelledError:
                pass
        
        # Stop any active streams
        try:
            await self.alpaca.stop_real_time_stream()  # type: ignore
        except:
            pass
        
        logger.info("Multi-Market Orchestrator stopped")
    
    async def _test_connections(self):
        """Test connections to all brokers"""
        # Test Alpaca connection
        try:
            account_info = await self.alpaca.get_account_info()
            if account_info:
                self.connection_status[MarketRegion.US] = True
                logger.info("Alpaca connection successful")
            else:
                logger.warning("Alpaca connection failed")
        except Exception as e:
            logger.error(f"Alpaca connection error: {e}")
        
        # Test Angel One connection
        try:
            profile = await self.angel_one.get_profile()
            if profile and 'error' not in profile:
                self.connection_status[MarketRegion.INDIA] = True
                logger.info("Angel One connection successful")
            else:
                logger.warning("Angel One connection failed or not configured")
        except Exception as e:
            logger.error(f"Angel One connection error: {e}")
    
    async def _monitor_markets(self):
        """Monitor market sessions and update status"""
        while self._running:
            try:
                # Update market status
                await self._update_market_status()
                
                # Log status changes
                await self._log_market_changes()
                
                # Wait before next check
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Error in market monitoring: {e}")
                await asyncio.sleep(60)
    
    async def _update_market_status(self):
        """Update market session status for both regions"""
        now_ist = datetime.now(self.ist)
        now_est = datetime.now(self.est)
        
        # Update US market status
        old_us_status = self.market_status[MarketRegion.US]
        self.market_status[MarketRegion.US] = self._get_us_market_session(now_est)
        
        # Update Indian market status  
        old_india_status = self.market_status[MarketRegion.INDIA]
        self.market_status[MarketRegion.INDIA] = self._get_indian_market_session(now_ist)
        
        # Notify on status changes
        if old_us_status != self.market_status[MarketRegion.US]:
            await self._on_market_status_change(MarketRegion.US, old_us_status, self.market_status[MarketRegion.US])
        
        if old_india_status != self.market_status[MarketRegion.INDIA]:
            await self._on_market_status_change(MarketRegion.INDIA, old_india_status, self.market_status[MarketRegion.INDIA])
    
    def _get_us_market_session(self, now_est: datetime) -> MarketSession:
        """Determine US market session"""
        # Skip weekends
        if now_est.weekday() >= 5:  # Saturday = 5, Sunday = 6
            return MarketSession.CLOSED
        
        current_time = now_est.time()
        
        # Pre-market: 4:00 AM - 9:30 AM EST
        if time(4, 0) <= current_time < time(9, 30):
            return MarketSession.PRE_MARKET
        
        # Regular session: 9:30 AM - 4:00 PM EST
        elif time(9, 30) <= current_time < time(16, 0):
            return MarketSession.REGULAR
        
        # After hours: 4:00 PM - 8:00 PM EST
        elif time(16, 0) <= current_time < time(20, 0):
            return MarketSession.AFTER_HOURS
        
        else:
            return MarketSession.CLOSED
    
    def _get_indian_market_session(self, now_ist: datetime) -> MarketSession:
        """Determine Indian market session"""
        # Skip weekends
        if now_ist.weekday() >= 5:  # Saturday = 5, Sunday = 6
            return MarketSession.CLOSED
        
        current_time = now_ist.time()
        
        # Pre-market: 9:00 AM - 9:15 AM IST
        if time(9, 0) <= current_time < time(9, 15):
            return MarketSession.PRE_MARKET
        
        # Regular session: 9:15 AM - 3:30 PM IST
        elif time(9, 15) <= current_time < time(15, 30):
            return MarketSession.REGULAR
        
        else:
            return MarketSession.CLOSED
    
    async def _on_market_status_change(self, region: MarketRegion, old_status: MarketSession, new_status: MarketSession):
        """Handle market status changes"""
        logger.info(f"{region.value.upper()} market status changed: {old_status.value} -> {new_status.value}")
        
        # Implement specific actions based on status changes
        if new_status == MarketSession.REGULAR:
            await self._on_market_open(region)
        elif old_status == MarketSession.REGULAR and new_status != MarketSession.REGULAR:
            await self._on_market_close(region)
    
    async def _on_market_open(self, region: MarketRegion):
        """Handle market opening"""
        logger.info(f"{region.value.upper()} market opened")
        
        # Start real-time data streams if needed
        # Trigger opening strategies
        # Update position monitoring
    
    async def _on_market_close(self, region: MarketRegion):
        """Handle market closing"""
        logger.info(f"{region.value.upper()} market closed")
        
        # Stop real-time streams
        # Execute end-of-day procedures
        # Generate reports
    
    async def _log_market_changes(self):
        """Log current market status"""
        # This could be enhanced to store in database for analytics
        pass
    
    # Public interface methods
    
    def is_market_open(self, region: MarketRegion) -> bool:
        """Check if market is open for trading"""
        return self.market_status[region] == MarketSession.REGULAR
    
    def get_market_status(self, region: MarketRegion) -> MarketSession:
        """Get current market session status"""
        return self.market_status[region]
    
    def is_connected(self, region: MarketRegion) -> bool:
        """Check if connected to market"""
        return self.connection_status[region]
    
    async def get_account_info(self, region: MarketRegion) -> Dict[str, Any]:
        """Get account information for specified region"""
        if region == MarketRegion.US:
            return await self.alpaca.get_account_info()
        elif region == MarketRegion.INDIA:
            return await self.angel_one.get_profile()
        else:
            return {}
    
    async def get_positions(self, region: MarketRegion) -> List[Dict[str, Any]]:
        """Get positions for specified region"""
        if region == MarketRegion.US:
            return await self.alpaca.get_positions()
        elif region == MarketRegion.INDIA:
            return await self.angel_one.get_positions()
        else:
            return []
    
    async def place_order(
        self,
        region: MarketRegion,
        symbol: str,
        qty: float,
        side: str,
        order_type: str = "market",
        price: float = 0.0
    ) -> Optional[str]:
        """Place order in specified region"""
        if not self.is_connected(region):
            logger.error(f"Not connected to {region.value} market")
            return None
        
        if region == MarketRegion.US:
            if order_type.lower() == "market":
                return await self.alpaca.place_market_order(symbol, qty, side)  # type: ignore
            else:
                return await self.alpaca.place_limit_order(symbol, qty, side, price)  # type: ignore
        
        elif region == MarketRegion.INDIA:
            return await self.angel_one.place_order(  # type: ignore
                symbol, side, float(qty), order_type.upper(), price
            )
        
        return None
    
    async def get_historical_data(
        self,
        region: MarketRegion,
        symbols: List[str],
        timeframe: str = "1Day",
        days_back: int = 365
    ):
        """Get historical data from specified region"""
        if region == MarketRegion.US:
            return await self.alpaca.get_historical_data(symbols, timeframe, limit=days_back)  # type: ignore
        elif region == MarketRegion.INDIA and symbols:
            # Angel One API takes one symbol at a time
            return await self.angel_one.get_historical_data(symbols[0], timeframe=timeframe)
        else:
            return None
    
    def get_cross_market_opportunities(self) -> Dict[str, Any]:
        """Identify cross-market trading opportunities"""
        opportunities = {
            'adr_arbitrage': [],
            'overnight_gaps': [],
            'correlation_plays': [],
            'currency_hedges': []
        }
        
        # This would contain logic to identify opportunities
        # between US and Indian markets
        
        return opportunities
    
    async def setup_angel_one_credentials(self, api_key: str, client_id: str, password: str, totp_secret: str):
        """Setup Angel One credentials"""
        success = await self.angel_one.setup_credentials(api_key, client_id, password, totp_secret)  # type: ignore
        if success:
            await self._test_connections()
        return success