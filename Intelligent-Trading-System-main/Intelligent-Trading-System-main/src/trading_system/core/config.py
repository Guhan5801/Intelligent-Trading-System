"""
Configuration Management for Intelligent Trading System
Handles environment variables and system settings
"""
import os
from typing import Optional
try:
    from pydantic_settings import BaseSettings  # type: ignore
    PYDANTIC_AVAILABLE = True
except ImportError:
    print("pydantic-settings not installed. Install with: pip install pydantic-settings")
    PYDANTIC_AVAILABLE = False
    # Fallback BaseSettings
    class BaseSettings:  # type: ignore
        def __init__(self, **kwargs):
            for key, value in kwargs.items():
                setattr(self, key, value)
        
        @classmethod
        def from_env(cls):
            return cls()
            
from pydantic import Field
from enum import Enum


class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class TradingConfig(BaseSettings):  # type: ignore
    """Main configuration class for the trading system"""
    
    # Environment
    environment: Environment = Field(default=Environment.DEVELOPMENT)
    log_level: str = Field(default="INFO")
    
    # Alpaca Configuration
    alpaca_api_key: str = Field(default="")
    alpaca_secret_key: str = Field(default="")
    alpaca_base_url: str = Field(default="https://paper-api.alpaca.markets")
    alpaca_data_url: str = Field(default="https://data.alpaca.markets")
    
    # Angel One Configuration
    angel_one_api_key: Optional[str] = Field(default=None)
    angel_one_secret_key: Optional[str] = Field(default=None)
    angel_one_client_id: Optional[str] = Field(default=None)
    angel_one_password: Optional[str] = Field(default=None)
    angel_one_totp_secret: Optional[str] = Field(default=None)
    
    # Database Configuration
    database_url: str = Field(default="postgresql://trading_user:trading_password@localhost:5432/trading_db")
    redis_url: str = Field(default="redis://localhost:6379/0")
    
    # Risk Management
    max_capital_allocation: float = Field(default=0.05)  # 5%
    daily_loss_limit: float = Field(default=0.01)  # 1%
    position_risk_limit: float = Field(default=0.005)  # 0.5%
    
    # Timezone Settings
    ist_timezone: str = Field(default="Asia/Kolkata")
    est_timezone: str = Field(default="America/New_York")
    
    # Monitoring
    prometheus_port: int = Field(default=8000)
    dashboard_port: int = Field(default=8501)
    
    # News & Sentiment APIs
    news_api_key: Optional[str] = Field(default=None)
    twitter_bearer_token: Optional[str] = Field(default=None)
    fred_api_key: Optional[str] = Field(default=None)
    
    # Real-time Market Data APIs (Free Tiers)
    finnhub_api_key: Optional[str] = Field(default=None)
    twelve_data_api_key: Optional[str] = Field(default=None)
    iex_cloud_token: Optional[str] = Field(default=None)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global configuration instance
config = TradingConfig()


def get_config() -> TradingConfig:
    """Get the global configuration instance"""
    return config


def is_production() -> bool:
    """Check if running in production environment"""
    return config.environment == Environment.PRODUCTION


def is_development() -> bool:
    """Check if running in development environment"""
    return config.environment == Environment.DEVELOPMENT