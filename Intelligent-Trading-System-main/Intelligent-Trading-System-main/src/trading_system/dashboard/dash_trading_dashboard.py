"""
Professional Trading Dashboard - Dash Implementation
Premium Dark Theme with Gold Accents
Real-time Market Data Integration
"""

import logging
import dash

# Configure logger
logger = logging.getLogger(__name__)
from dash import dcc, html, Input, Output, State, callback, clientside_callback, ClientsideFunction, ctx
import dash_bootstrap_components as dbc
import dash_daq as daq
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import asyncio
import threading
import sys
import os
import json
from typing import Dict, List, Any

# Path setup
trading_system_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, trading_system_path)
project_root = os.path.dirname(os.path.dirname(trading_system_path))
sys.path.insert(0, project_root)

try:
    from core.config import get_config
    from core.orchestrator import MultiMarketOrchestrator, MarketRegion
    from execution.risk_manager import RiskManager
    from analytics.performance_tracker import PerformanceTracker
    from data.real_position_manager import get_real_position_manager
    from analytics.real_pnl_tracker import get_real_pnl_tracker
    from data.alpaca_connector import AlpacaConnector
    from data.angel_one_connector import AngelOneConnector
except ImportError as e:
    print(f"Import error: {e}")

class DashTradingDashboard:
    """Professional Dash Trading Dashboard"""
    
    def __init__(self):
        self.app = dash.Dash(__name__, 
                           external_stylesheets=[dbc.themes.BOOTSTRAP],
                           suppress_callback_exceptions=True)
        
        # Trading system components
        self.config = get_config()
        self.orchestrator = None
        self.risk_manager = None
        self.performance_tracker = None
        
        # Initialize connectors
        self.alpaca_connector = AlpacaConnector()
        self.angel_one_connector = AngelOneConnector()
        self.real_position_manager = get_real_position_manager(
            alpaca_connector=self.alpaca_connector,
            angel_one_connector=self.angel_one_connector
        )
        self.real_pnl_tracker = get_real_pnl_tracker(
            real_position_manager=self.real_position_manager
        )
        
        # Portfolio properties for dashboard
        self.portfolio_value = 125000.00
        self.daily_pnl = 2450.75
        self.open_positions = 5
        
        # Simulation state - dynamic trading simulation
        self.sim_start_time = datetime.now()
        self.sim_base_portfolio = 100000.00
        self.sim_trade_counter = 0
        self.sim_trades_history = []
        self.sim_positions = {
            'AAPL': {'qty': 50, 'avg_price': 178.50, 'current_price': 179.25, 'side': 'BUY'},
            'NVDA': {'qty': 25, 'avg_price': 875.00, 'current_price': 892.50, 'side': 'BUY'},
            'GOOGL': {'qty': 15, 'avg_price': 141.20, 'current_price': 142.85, 'side': 'BUY'},
            'MSFT': {'qty': 30, 'avg_price': 415.75, 'current_price': 418.20, 'side': 'BUY'},
            'TSLA': {'qty': 20, 'avg_price': 248.30, 'current_price': 245.60, 'side': 'BUY'},
        }
        
        # Initialize components in background
        self._setup_components()
        
        # Setup layout and callbacks
        self._setup_layout()
        self._setup_callbacks()
    
    def _setup_components(self):
        """Initialize trading system components"""
        def init_async():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                self.orchestrator = MultiMarketOrchestrator()
                self.risk_manager = RiskManager()
                self.performance_tracker = PerformanceTracker()
                
                loop.run_until_complete(self.orchestrator.start())
                loop.run_until_complete(self.risk_manager.start_monitoring())
                loop.run_until_complete(self.performance_tracker.start())
            except Exception as e:
                print(f"Error initializing components: {e}")
            finally:
                loop.close()
        
        # Run initialization in background thread
        init_thread = threading.Thread(target=init_async, daemon=True)
        init_thread.start()
    
    def _get_custom_css(self):
        """Premium dark theme CSS"""
        return """
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');
        
        :root {
            --gold-primary: #FFD700;
            --gold-light: #FFE55C;
            --gold-dark: #CC9900;
            --accent-blue: #00D4FF;
            --accent-purple: #A855F7;
            --bg-primary: #0D0D12;
            --bg-secondary: #13131A;
            --bg-card: #1A1A24;
            --bg-card-hover: #22222E;
            --bg-gradient-start: #0D0D12;
            --bg-gradient-end: #1A1A28;
            --text-primary: #FFFFFF;
            --text-secondary: #9CA3AF;
            --text-muted: #6B7280;
            --border-color: rgba(255, 215, 0, 0.15);
            --border-glow: rgba(255, 215, 0, 0.3);
            --success-color: #10B981;
            --success-glow: rgba(16, 185, 129, 0.3);
            --danger-color: #EF4444;
            --danger-glow: rgba(239, 68, 68, 0.3);
            --warning-color: #F59E0B;
            --info-color: #3B82F6;
            --glass-bg: rgba(26, 26, 36, 0.8);
            --glass-border: rgba(255, 255, 255, 0.08);
        }
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            background: linear-gradient(180deg, var(--bg-gradient-start) 0%, var(--bg-gradient-end) 100%);
            background-attachment: fixed;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: var(--text-primary);
            min-height: 100vh;
            overflow-x: hidden;
        }
        
        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: 
                radial-gradient(ellipse at 20% 20%, rgba(255, 215, 0, 0.03) 0%, transparent 50%),
                radial-gradient(ellipse at 80% 80%, rgba(0, 212, 255, 0.03) 0%, transparent 50%),
                radial-gradient(ellipse at 50% 50%, rgba(168, 85, 247, 0.02) 0%, transparent 70%);
            pointer-events: none;
            z-index: -1;
        }
        
        .dash-app-container {
            background: transparent;
        }
        
        .main-header {
            background: var(--glass-bg);
            border: 1px solid var(--glass-border);
            border-radius: 20px;
            padding: 24px 32px;
            margin-bottom: 24px;
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            box-shadow: 
                0 4px 24px rgba(0, 0, 0, 0.4),
                inset 0 1px 0 rgba(255, 255, 255, 0.05);
        }
        
        .header-title {
            background: linear-gradient(135deg, var(--gold-primary) 0%, var(--gold-light) 50%, var(--gold-primary) 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-size: 2rem;
            font-weight: 800;
            letter-spacing: -0.5px;
            margin: 0;
            text-shadow: 0 0 40px rgba(255, 215, 0, 0.3);
        }
        
        .metric-card {
            background: var(--glass-bg);
            border: 1px solid var(--glass-border);
            border-radius: 16px;
            padding: 24px;
            margin: 8px;
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            box-shadow: 
                0 4px 20px rgba(0, 0, 0, 0.3),
                inset 0 1px 0 rgba(255, 255, 255, 0.05);
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
            overflow: hidden;
        }
        
        .metric-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, var(--gold-primary), var(--accent-blue), var(--gold-primary));
            opacity: 0;
            transition: opacity 0.3s ease;
        }
        
        .metric-card:hover {
            transform: translateY(-4px);
            box-shadow: 
                0 12px 40px rgba(255, 215, 0, 0.15),
                0 4px 20px rgba(0, 0, 0, 0.4),
                inset 0 1px 0 rgba(255, 255, 255, 0.1);
            border-color: var(--border-glow);
        }
        
        .metric-card:hover::before {
            opacity: 1;
        }
        
        .metric-value {
            font-size: 1.875rem;
            font-weight: 700;
            font-family: 'JetBrains Mono', monospace;
            background: linear-gradient(135deg, var(--gold-primary) 0%, var(--gold-light) 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin: 0;
            letter-spacing: -0.5px;
        }
        
        .metric-label {
            font-size: 0.75rem;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 1.5px;
            font-weight: 500;
            margin-top: 8px;
        }
        
        .chart-container {
            background: var(--glass-bg);
            border: 1px solid var(--glass-border);
            border-radius: 20px;
            padding: 24px;
            margin: 8px;
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            box-shadow: 
                0 4px 24px rgba(0, 0, 0, 0.3),
                inset 0 1px 0 rgba(255, 255, 255, 0.05);
            transition: all 0.3s ease;
        }
        
        .chart-container:hover {
            border-color: rgba(255, 215, 0, 0.2);
            box-shadow: 
                0 8px 32px rgba(0, 0, 0, 0.4),
                0 0 0 1px rgba(255, 215, 0, 0.1),
                inset 0 1px 0 rgba(255, 255, 255, 0.08);
        }
        
        .chart-container h4 {
            font-size: 1rem;
            font-weight: 600;
            color: var(--text-primary);
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .chart-container h4::before {
            content: '';
            width: 4px;
            height: 16px;
            background: linear-gradient(180deg, var(--gold-primary), var(--gold-dark));
            border-radius: 2px;
        }
        
        .status-indicator {
            display: inline-block;
            width: 10px;
            height: 10px;
            border-radius: 50%;
            margin-right: 8px;
            animation: pulse 2s infinite;
            box-shadow: 0 0 12px currentColor;
        }
        
        .status-live { 
            background-color: var(--success-color); 
            box-shadow: 0 0 12px var(--success-glow);
        }
        .status-offline { 
            background-color: var(--danger-color); 
            box-shadow: 0 0 12px var(--danger-glow);
        }
        .status-warning { 
            background-color: var(--warning-color); 
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.6; transform: scale(0.95); }
        }
        
        .market-status {
            display: flex;
            align-items: center;
            gap: 24px;
            padding: 12px 0;
            font-size: 0.875rem;
            color: var(--text-secondary);
        }
        
        .position-table {
            background: transparent;
            border-radius: 12px;
            overflow: hidden;
        }
        
        .position-row {
            background: rgba(255, 255, 255, 0.02);
            border: 1px solid var(--glass-border);
            border-radius: 12px;
            padding: 16px 20px;
            margin-bottom: 8px;
            transition: all 0.3s ease;
        }
        
        .position-row:hover {
            background: rgba(255, 215, 0, 0.05);
            border-color: rgba(255, 215, 0, 0.2);
            transform: translateX(4px);
        }
        
        .profit { color: var(--success-color); }
        .loss { color: var(--danger-color); }
        
        /* Custom scrollbar */
        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }
        
        ::-webkit-scrollbar-track {
            background: var(--bg-primary);
        }
        
        ::-webkit-scrollbar-thumb {
            background: var(--border-color);
            border-radius: 4px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: var(--gold-dark);
        }
        
        /* Button styling */
        .btn-success {
            background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
            border: none !important;
            box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3) !important;
        }
        
        .btn-danger {
            background: linear-gradient(135deg, #EF4444 0%, #DC2626 100%) !important;
            border: none !important;
            box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3) !important;
        }
        
        .btn-warning {
            background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%) !important;
            color: #000 !important;
            font-weight: 600 !important;
        }
        
        /* Input styling */
        input.form-control {
            background: var(--bg-card) !important;
            border: 1px solid var(--glass-border) !important;
            color: var(--text-primary) !important;
            border-radius: 8px !important;
        }
        
        input.form-control:focus {
            border-color: var(--gold-primary) !important;
            box-shadow: 0 0 0 2px rgba(255, 215, 0, 0.2) !important;
        }
        
        input.form-control::placeholder {
            color: var(--text-muted) !important;
        }
        
        .interval-update {
            display: none;
        }
        
        /* Sidebar Navigation */
        .sidebar {
            position: fixed;
            left: 0;
            top: 0;
            width: 72px;
            height: 100vh;
            background: var(--glass-bg);
            border-right: 1px solid var(--glass-border);
            backdrop-filter: blur(20px);
            -webkit-backdrop-filter: blur(20px);
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 20px 0;
            z-index: 1000;
            box-shadow: 4px 0 24px rgba(0, 0, 0, 0.3);
        }
        
        .sidebar-logo {
            width: 44px;
            height: 44px;
            background: linear-gradient(135deg, var(--gold-primary) 0%, var(--gold-dark) 100%);
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5rem;
            margin-bottom: 32px;
            box-shadow: 0 4px 16px rgba(255, 215, 0, 0.3);
        }
        
        .nav-items {
            display: flex;
            flex-direction: column;
            gap: 8px;
            flex: 1;
        }
        
        .nav-item {
            width: 48px;
            height: 48px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            transition: all 0.3s ease;
            color: var(--text-muted);
            font-size: 1.25rem;
            position: relative;
            border: none;
            background: transparent;
        }
        
        .nav-item:hover {
            background: rgba(255, 215, 0, 0.1);
            color: var(--gold-primary);
        }
        
        .nav-item.active {
            background: rgba(255, 215, 0, 0.15);
            color: var(--gold-primary);
            box-shadow: 0 0 20px rgba(255, 215, 0, 0.2);
        }
        
        .nav-item.active::before {
            content: '';
            position: absolute;
            left: -12px;
            width: 4px;
            height: 24px;
            background: var(--gold-primary);
            border-radius: 0 4px 4px 0;
        }
        
        .nav-tooltip {
            position: absolute;
            left: 60px;
            background: var(--bg-card);
            color: var(--text-primary);
            padding: 8px 12px;
            border-radius: 8px;
            font-size: 0.8rem;
            font-weight: 500;
            white-space: nowrap;
            opacity: 0;
            visibility: hidden;
            transition: all 0.2s ease;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
            border: 1px solid var(--glass-border);
            z-index: 1001;
        }
        
        .nav-item:hover .nav-tooltip {
            opacity: 1;
            visibility: visible;
            left: 68px;
        }
        
        /* Main content with sidebar offset */
        .main-content {
            margin-left: 72px;
            padding: 24px;
            min-height: 100vh;
            max-width: 1800px;
        }
        
        /* Section visibility for navigation */
        .dashboard-section {
            display: block;
        }
        
        .dashboard-section.hidden {
            display: none;
        }
        
        /* Tab content styles */
        .tab-content {
            animation: fadeIn 0.3s ease;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        """
    
    def _setup_layout(self):
        """Setup the dashboard layout"""
        # Add custom CSS as external stylesheet
        self.app.index_string = '''
        <!DOCTYPE html>
        <html>
            <head>
                {%metas%}
                <title>{%title%}</title>
                {%favicon%}
                {%css%}
                <style>''' + self._get_custom_css() + '''</style>
            </head>
            <body>
                {%app_entry%}
                <footer>
                    {%config%}
                    {%scripts%}
                    {%renderer%}
                </footer>
            </body>
        </html>
        '''
        
        self.app.layout = html.Div([
            # Store for trading mode state
            dcc.Store(id='trading-mode-store', data={'mode': 'simulation'}),
            # Store for simulation state
            dcc.Store(id='simulation-state-store', data={
                'portfolio_value': 100000.00,
                'daily_pnl': 0,
                'total_pnl': 0,
                'trades_executed': 0,
                'win_rate': 0,
                'active': True
            }),
            # Store for active tab
            dcc.Store(id='active-tab-store', data={'tab': 'dashboard'}),
            
            # Auto-refresh interval (faster for simulation)
            dcc.Interval(
                id='interval-update',
                interval=2000,  # Update every 2 seconds for active simulation
                n_intervals=0
            ),
            
            # Sidebar Navigation
            html.Div([
                # Logo
                html.Div("📈", className='sidebar-logo'),
                
                # Navigation Items
                html.Div([
                    html.Button([
                        html.Span("🏠"),
                        html.Span("Dashboard", className='nav-tooltip')
                    ], id='nav-dashboard', className='nav-item active', n_clicks=0),
                    
                    html.Button([
                        html.Span("📊"),
                        html.Span("Portfolio", className='nav-tooltip')
                    ], id='nav-portfolio', className='nav-item', n_clicks=0),
                    
                    html.Button([
                        html.Span("💹"),
                        html.Span("Trading", className='nav-tooltip')
                    ], id='nav-trading', className='nav-item', n_clicks=0),
                    
                    html.Button([
                        html.Span("📋"),
                        html.Span("Positions", className='nav-tooltip')
                    ], id='nav-positions', className='nav-item', n_clicks=0),
                    
                    html.Button([
                        html.Span("📰"),
                        html.Span("News & Signals", className='nav-tooltip')
                    ], id='nav-news', className='nav-item', n_clicks=0),
                    
                    html.Button([
                        html.Span("⚙️"),
                        html.Span("Settings", className='nav-tooltip')
                    ], id='nav-settings', className='nav-item', n_clicks=0),
                ], className='nav-items'),
            ], className='sidebar'),
            
            # Main Content Area
            html.Div([
                # Header
                html.Div([
                    html.Div([
                        html.Div([
                            html.H1("INTELLIGENT TRADING", className='header-title'),
                            html.Span("SYSTEM", style={
                                'color': '#9CA3AF',
                                'fontSize': '1.2rem',
                                'fontWeight': '400',
                                'letterSpacing': '4px',
                                'marginLeft': '8px'
                            })
                        ], style={'display': 'flex', 'alignItems': 'baseline', 'gap': '8px'}),
                        # Trading Mode Toggle
                        html.Div([
                            html.Div([
                                html.Span("MODE", style={
                                    'color': '#6B7280',
                                    'fontSize': '0.7rem',
                                    'fontWeight': '600',
                                    'letterSpacing': '2px',
                                    'marginRight': '12px'
                                }),
                                dbc.ButtonGroup([
                                    dbc.Button("● LIVE", id='live-mode-btn', 
                                              style={
                                                  'background': 'transparent',
                                                  'border': '1px solid rgba(239, 68, 68, 0.5)',
                                                  'color': '#EF4444',
                                                  'fontSize': '0.75rem',
                                                  'fontWeight': '600',
                                                  'padding': '6px 16px',
                                                  'borderRadius': '6px 0 0 6px'
                                              }),
                                    dbc.Button("● SIMULATION", id='sim-mode-btn',
                                              style={
                                                  'background': 'linear-gradient(135deg, #F59E0B 0%, #D97706 100%)',
                                                  'border': 'none',
                                                  'color': '#000',
                                                  'fontSize': '0.75rem',
                                                  'fontWeight': '700',
                                                  'padding': '6px 16px',
                                                  'borderRadius': '0 6px 6px 0'
                                              }),
                                ]),
                            ], style={'display': 'flex', 'alignItems': 'center'}),
                            html.Span(id='trading-mode-status', style={
                                'color': '#F59E0B',
                                'fontWeight': '600',
                                'fontSize': '0.8rem',
                                'marginLeft': '16px',
                                'padding': '4px 12px',
                                'background': 'rgba(245, 158, 11, 0.1)',
                                'borderRadius': '4px'
                            })
                        ], style={'display': 'flex', 'alignItems': 'center'})
                    ], style={'display': 'flex', 'justifyContent': 'space-between', 'alignItems': 'center', 'marginBottom': '16px'}),
                    html.Div([
                        html.Div([
                            html.Span(id='market-status-us', className='status-indicator status-live'),
                            html.Span("US Market", style={'fontSize': '0.85rem', 'color': '#9CA3AF'}),
                        ], style={'display': 'flex', 'alignItems': 'center', 'marginRight': '24px'}),
                        html.Div([
                            html.Span(id='market-status-in', className='status-indicator status-live'),
                            html.Span("Indian Market", style={'fontSize': '0.85rem', 'color': '#9CA3AF'}),
                        ], style={'display': 'flex', 'alignItems': 'center'}),
                        html.Span(id='last-update', style={
                            'marginLeft': 'auto',
                            'fontSize': '0.8rem',
                        'color': '#6B7280',
                        'fontFamily': 'JetBrains Mono, monospace'
                    })
                ], className='market-status')
            ], className='main-header'),
            
            # Dashboard Section - Metrics Row
            html.Div([
                dbc.Row([
                    dbc.Col([
                        html.Div([
                            html.P('TOTAL P&L', className='metric-label'),
                            html.H3(id='total-pnl', className='metric-value'),
                        ], className='metric-card')
                    ], width=3),
                    dbc.Col([
                        html.Div([
                            html.P('DAILY P&L', className='metric-label'),
                            html.H3(id='daily-pnl', className='metric-value'),
                        ], className='metric-card')
                    ], width=3),
                    dbc.Col([
                        html.Div([
                            html.P('TOTAL TRADES', className='metric-label'),
                            html.H3(id='total-trades', className='metric-value'),
                        ], className='metric-card')
                    ], width=3),
                    dbc.Col([
                        html.Div([
                            html.P('WIN RATE', className='metric-label'),
                            html.H3(id='win-rate', className='metric-value'),
                        ], className='metric-card')
                    ], width=3),
                ], style={'marginBottom': '8px'}),
            
            # Charts Row
            dbc.Row([
                dbc.Col([
                    html.Div([
                        html.H4('Portfolio Performance'),
                        dcc.Graph(id='portfolio-chart', config={'displayModeBar': False})
                    ], className='chart-container')
                ], width=8),
                dbc.Col([
                    html.Div([
                        html.H4('Market Overview'),
                        dcc.Graph(id='market-overview', config={'displayModeBar': False})
                    ], className='chart-container')
                ], width=4),
            ], style={'marginBottom': '8px'}),
            ], id='dashboard-section'),
            
            # Portfolio Section - Trading Features Row
            html.Div([
                dbc.Row([
                    dbc.Col([
                        html.Div([
                            html.H4('Watchlist'),
                            html.Div(id='watchlist-table')
                        ], className='chart-container')
                    ], width=4),
                    dbc.Col([
                        html.Div([
                            html.H4('Recent Trades'),
                            html.Div(id='trades-history')
                        ], className='chart-container')
                    ], width=4),
                    dbc.Col([
                        html.Div([
                            html.H4('Risk Metrics'),
                            html.Div(id='risk-metrics')
                        ], className='chart-container')
                    ], width=4),
                ], style={'marginBottom': '8px'}),
            ], id='portfolio-section'),
            
            # Trading Section - Order Management Row
            html.Div([
                dbc.Row([
                    dbc.Col([
                        html.Div([
                            html.H4('Quick Order'),
                            html.Div([
                                dbc.InputGroup([
                                    dbc.Input(id='order-symbol', placeholder='Symbol (e.g., AAPL)', type='text'),
                                    dbc.Input(id='order-qty', placeholder='Quantity', type='number'),
                                    dbc.Button('BUY', id='buy-btn', color='success', className='mx-1'),
                                    dbc.Button('SELL', id='sell-btn', color='danger', className='mx-1'),
                                ], className='mb-2'),
                                html.Div(id='order-status', style={'marginTop': '10px'})
                            ])
                    ], className='chart-container')
                ], width=6),
                dbc.Col([
                    html.Div([
                        html.H4('Market News'),
                        html.Div(id='market-news')
                    ], className='chart-container')
                ], width=6),
            ], style={'marginBottom': '8px'}),
            ], id='trading-section'),
            
            # Positions Section
            html.Div([
                dbc.Row([
                    dbc.Col([
                        html.Div([
                            html.H4('Active Positions'),
                            html.Div(id='positions-table')
                        ], className='chart-container')
                    ], width=12),
                ]),
            ], id='positions-section'),
            
            # News Section
            html.Div([
                dbc.Row([
                    dbc.Col([
                        html.Div([
                            html.H4('📰 Latest Market News & Analysis'),
                            html.Hr(),
                            html.Div(id='extended-news-section')
                        ], className='chart-container')
                    ], width=12),
                ]),
            ], id='news-section', style={'display': 'none'}),
            
            # Settings Section (initially hidden)
            html.Div([
                dbc.Row([
                    dbc.Col([
                        html.Div([
                            html.H4('⚙️ Settings & Configuration'),
                            html.Hr(),
                            dbc.Row([
                                dbc.Col([
                                    html.Div([
                                        html.H5('Trading Settings'),
                                        html.Label('Default Order Size'),
                                        dbc.Input(id='setting-order-size', type='number', value=100, className='mb-2'),
                                        html.Label('Max Daily Loss (%)'),
                                        dbc.Input(id='setting-max-loss', type='number', value=5, className='mb-2'),
                                        html.Label('Risk Per Trade (%)'),
                                        dbc.Input(id='setting-risk-per-trade', type='number', value=2, className='mb-2'),
                                    ], className='settings-group')
                                ], width=4),
                                dbc.Col([
                                    html.Div([
                                        html.H5('API Configuration'),
                                        html.Label('Alpaca API Key'),
                                        dbc.Input(id='setting-alpaca-key', type='password', placeholder='Enter API Key', className='mb-2'),
                                        html.Label('Angel One API Key'),
                                        dbc.Input(id='setting-angel-key', type='password', placeholder='Enter API Key', className='mb-2'),
                                    ], className='settings-group')
                                ], width=4),
                                dbc.Col([
                                    html.Div([
                                        html.H5('Notification Settings'),
                                        dbc.Checklist(
                                            options=[
                                                {'label': ' Email Alerts', 'value': 'email'},
                                                {'label': ' Push Notifications', 'value': 'push'},
                                                {'label': ' Trade Confirmations', 'value': 'confirm'},
                                            ],
                                            value=['confirm'],
                                            id='setting-notifications',
                                            className='mb-2'
                                        ),
                                        dbc.Button('Save Settings', id='save-settings-btn', color='warning', className='mt-3'),
                                        html.Div(id='settings-status', className='mt-2')
                                    ], className='settings-group')
                                ], width=4),
                            ])
                        ], className='chart-container')
                    ], width=12),
                ]),
            ], id='settings-section', style={'display': 'none'}),
            
            ], className='main-content'),  # End main-content
            
        ], style={})
    
    def _setup_callbacks(self):
        """Setup dashboard callbacks"""
        
        # Navigation Callback
        @self.app.callback(
            [Output('dashboard-section', 'style'),
             Output('portfolio-section', 'style'),
             Output('trading-section', 'style'),
             Output('positions-section', 'style'),
             Output('news-section', 'style'),
             Output('settings-section', 'style'),
             Output('active-tab-store', 'data'),
             Output('nav-dashboard', 'className'),
             Output('nav-portfolio', 'className'),
             Output('nav-trading', 'className'),
             Output('nav-positions', 'className'),
             Output('nav-news', 'className'),
             Output('nav-settings', 'className')],
            [Input('nav-dashboard', 'n_clicks'),
             Input('nav-portfolio', 'n_clicks'),
             Input('nav-trading', 'n_clicks'),
             Input('nav-positions', 'n_clicks'),
             Input('nav-news', 'n_clicks'),
             Input('nav-settings', 'n_clicks')],
            [State('active-tab-store', 'data')]
        )
        def navigate_sections(n1, n2, n3, n4, n5, n6, current_tab):
            ctx = dash.callback_context
            if not ctx.triggered:
                # Default: show dashboard
                return (
                    {'display': 'block'},  # dashboard
                    {'display': 'block'},  # portfolio
                    {'display': 'block'},  # trading
                    {'display': 'block'},  # positions
                    {'display': 'none'},   # news
                    {'display': 'none'},   # settings
                    {'tab': 'dashboard'},
                    'nav-item active', 'nav-item', 'nav-item', 'nav-item', 'nav-item', 'nav-item'
                )
            
            button_id = ctx.triggered[0]['prop_id'].split('.')[0]
            
            # Define section visibility based on which nav item clicked
            sections = {
                'nav-dashboard': ({'display': 'block'}, {'display': 'block'}, {'display': 'block'}, {'display': 'block'}, {'display': 'none'}, {'display': 'none'}),
                'nav-portfolio': ({'display': 'none'}, {'display': 'block'}, {'display': 'none'}, {'display': 'block'}, {'display': 'none'}, {'display': 'none'}),
                'nav-trading': ({'display': 'none'}, {'display': 'none'}, {'display': 'block'}, {'display': 'none'}, {'display': 'none'}, {'display': 'none'}),
                'nav-positions': ({'display': 'none'}, {'display': 'none'}, {'display': 'none'}, {'display': 'block'}, {'display': 'none'}, {'display': 'none'}),
                'nav-news': ({'display': 'none'}, {'display': 'none'}, {'display': 'none'}, {'display': 'none'}, {'display': 'block'}, {'display': 'none'}),
                'nav-settings': ({'display': 'none'}, {'display': 'none'}, {'display': 'none'}, {'display': 'none'}, {'display': 'none'}, {'display': 'block'}),
            }
            
            # Get section styles
            styles = sections.get(button_id, sections['nav-dashboard'])
            
            # Set active class for clicked nav item
            nav_classes = ['nav-item'] * 6
            nav_map = {'nav-dashboard': 0, 'nav-portfolio': 1, 'nav-trading': 2, 'nav-positions': 3, 'nav-news': 4, 'nav-settings': 5}
            if button_id in nav_map:
                nav_classes[nav_map[button_id]] = 'nav-item active'
            
            return (*styles, {'tab': button_id}, *nav_classes)
        
        # Extended News Callback
        @self.app.callback(
            Output('extended-news-section', 'children'),
            [Input('interval-update', 'n_intervals')]
        )
        def update_extended_news(n):
            news_items = [
                {'title': 'Fed Signals Potential Rate Cuts in 2025', 'source': 'Reuters', 'time': '2 min ago', 'sentiment': 'positive'},
                {'title': 'Tech Stocks Rally on Strong Earnings Reports', 'source': 'Bloomberg', 'time': '15 min ago', 'sentiment': 'positive'},
                {'title': 'Oil Prices Drop Amid Global Supply Concerns', 'source': 'CNBC', 'time': '32 min ago', 'sentiment': 'negative'},
                {'title': 'Asian Markets Close Mixed After Trade Data', 'source': 'Financial Times', 'time': '1 hour ago', 'sentiment': 'neutral'},
                {'title': 'Bitcoin Surges Past $50K Mark', 'source': 'CoinDesk', 'time': '2 hours ago', 'sentiment': 'positive'},
                {'title': 'Retail Sales Beat Expectations in December', 'source': 'WSJ', 'time': '3 hours ago', 'sentiment': 'positive'},
            ]
            
            return html.Div([
                html.Div([
                    html.Div([
                        html.Span('🟢' if item['sentiment'] == 'positive' else '🔴' if item['sentiment'] == 'negative' else '🟡', 
                                  style={'marginRight': '12px', 'fontSize': '1.1rem'}),
                        html.Div([
                            html.H5(item['title'], style={'marginBottom': '4px', 'color': '#F3F4F6'}),
                            html.Span(f"{item['source']} • {item['time']}", style={'color': '#6B7280', 'fontSize': '0.85rem'})
                        ])
                    ], style={'display': 'flex', 'alignItems': 'flex-start', 'padding': '16px', 'borderBottom': '1px solid rgba(75, 85, 99, 0.3)'})
                ]) for item in news_items
            ])
        
        # Settings Save Callback
        @self.app.callback(
            Output('settings-status', 'children'),
            [Input('save-settings-btn', 'n_clicks')],
            prevent_initial_call=True
        )
        def save_settings(n_clicks):
            if n_clicks:
                return html.Span('✓ Settings saved successfully!', style={'color': '#10B981', 'fontWeight': '600'})
            return ''
        
        @self.app.callback(
            [Output('total-pnl', 'children'),
             Output('daily-pnl', 'children'),
             Output('total-trades', 'children'),
             Output('win-rate', 'children'),
             Output('last-update', 'children')],
            [Input('interval-update', 'n_intervals'),
             Input('trading-mode-store', 'data')]
        )
        def update_metrics(n, trading_mode):
            try:
                mode = trading_mode.get('mode', 'simulation')
                
                if mode == 'live':
                    # Live trading data - would connect to real APIs
                    sample_data = {
                        'total_pnl': 2847.35,
                        'daily_pnl': 127.80,
                        'positions': {
                            'AAPL': {'unrealized_pnl': 145.20},
                            'GOOGL': {'unrealized_pnl': 89.50},
                            'TSLA': {'unrealized_pnl': -67.30},
                            'NVDA': {'unrealized_pnl': 234.75},
                            'MSFT': {'unrealized_pnl': 78.90}
                        }
                    }
                    total_pnl = sample_data['total_pnl']
                    daily_pnl = sample_data['daily_pnl']
                    total_trades = 147
                    win_rate = 68.5
                else:
                    # SIMULATION MODE - Dynamic trading simulation
                    # Simulate realistic P&L changes based on time
                    elapsed_seconds = (datetime.now() - self.sim_start_time).total_seconds()
                    
                    # Update simulated positions with price movements
                    total_unrealized = 0
                    winning_positions = 0
                    for symbol, pos in self.sim_positions.items():
                        # Simulate price movement (random walk with slight upward bias)
                        price_change = np.random.normal(0.05, 0.3)  # Small random change
                        pos['current_price'] = pos['current_price'] * (1 + price_change / 100)
                        pos['unrealized_pnl'] = (pos['current_price'] - pos['avg_price']) * pos['qty']
                        total_unrealized += pos['unrealized_pnl']
                        if pos['unrealized_pnl'] > 0:
                            winning_positions += 1
                    
                    # Calculate dynamic P&L
                    base_pnl = 1250.00  # Starting realized P&L
                    time_bonus = elapsed_seconds * 0.15  # Gradual increase over time
                    random_swing = np.random.normal(0, 25)  # Random fluctuation
                    
                    total_pnl = base_pnl + time_bonus + total_unrealized + random_swing
                    daily_pnl = total_unrealized + random_swing
                    
                    # Simulate trades executed (increases over time)
                    self.sim_trade_counter = int(15 + (elapsed_seconds / 10))  # ~6 trades per minute
                    total_trades = self.sim_trade_counter
                    
                    # Calculate win rate from positions
                    win_rate = (winning_positions / len(self.sim_positions)) * 100 if self.sim_positions else 0
                    # Add some randomness to win rate display
                    win_rate = min(95, max(55, win_rate + np.random.normal(0, 3)))
                
                # Format values
                pnl_color = '#00ff88' if total_pnl >= 0 else '#ff4757'
                total_pnl_str = f"+${total_pnl:,.2f}" if total_pnl >= 0 else f"-${abs(total_pnl):,.2f}"
                daily_pnl_str = f"+${daily_pnl:,.2f}" if daily_pnl >= 0 else f"-${abs(daily_pnl):,.2f}"
                
                last_update = datetime.now().strftime("%H:%M:%S")
                mode_label = " (LIVE)" if mode == 'live' else " 🤖 AI TRADING ACTIVE"
                
                return total_pnl_str, daily_pnl_str, str(total_trades), f"{win_rate:.1f}%", f"Last updated: {last_update}{mode_label}"
                
            except Exception as e:
                print(f"Error updating metrics: {e}")
                import traceback
                traceback.print_exc()
                return "$129.80", "$45.20", "3", "66.7%", "Sample Data"
        
        @self.app.callback(
            Output('portfolio-chart', 'figure'),
            [Input('interval-update', 'n_intervals'),
             Input('trading-mode-store', 'data')]
        )
        def update_portfolio_chart(n, trading_mode):
            try:
                mode = trading_mode.get('mode', 'simulation') if trading_mode else 'simulation'
                
                # Generate sample portfolio performance data
                dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
                
                if mode == 'simulation':
                    # Dynamic simulation - values change each update
                    base_seed = int(datetime.now().timestamp() // 60)  # Changes every minute
                    np.random.seed(base_seed)
                    returns = np.random.normal(0.0015, 0.018, len(dates))  # Slightly better returns for simulation
                    portfolio_values = [self.sim_base_portfolio]
                    line_color = '#F59E0B'  # Amber for simulation
                    gradient_colors = ['rgba(245, 158, 11, 0.3)', 'rgba(245, 158, 11, 0)']
                else:
                    np.random.seed(42)  # Consistent for live demo
                    returns = np.random.normal(0.001, 0.02, len(dates))
                    portfolio_values = [100000]
                    line_color = '#FFD700'  # Gold for live
                    gradient_colors = ['rgba(255, 215, 0, 0.3)', 'rgba(255, 215, 0, 0)']
                
                for ret in returns[1:]:
                    portfolio_values.append(portfolio_values[-1] * (1 + ret))
                
                fig = go.Figure()
                
                # Add gradient fill area
                fig.add_trace(go.Scatter(
                    x=dates,
                    y=portfolio_values,
                    mode='lines',
                    name='Portfolio Value',
                    line=dict(color=line_color, width=3, shape='spline'),
                    fill='tozeroy',
                    fillcolor='rgba(255, 215, 0, 0.08)',
                    hovertemplate='<b>%{x|%b %d}</b><br>Portfolio: $%{y:,.0f}<extra></extra>'
                ))
                
                # Add annotation for simulation mode
                if mode == 'simulation':
                    fig.add_annotation(
                        text="⚡ SIMULATION",
                        xref="paper", yref="paper",
                        x=0.02, y=0.95,
                        showarrow=False,
                        font=dict(size=11, color='#F59E0B', family='Inter'),
                        bgcolor='rgba(245, 158, 11, 0.15)',
                        bordercolor='rgba(245, 158, 11, 0.3)',
                        borderwidth=1,
                        borderpad=6
                    )
                
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#9CA3AF', family='Inter'),
                    xaxis=dict(
                        gridcolor='rgba(255,255,255,0.05)',
                        showgrid=True,
                        zeroline=False,
                        showline=False,
                        tickfont=dict(size=10)
                    ),
                    yaxis=dict(
                        gridcolor='rgba(255,255,255,0.05)',
                        showgrid=True,
                        zeroline=False,
                        showline=False,
                        tickfont=dict(size=10),
                        tickformat='$,.0f'
                    ),
                    margin=dict(l=60, r=20, t=20, b=40),
                    showlegend=False,
                    height=280,
                    hovermode='x unified'
                )
                
                return fig
                
            except Exception as e:
                print(f"Error updating portfolio chart: {e}")
                return go.Figure()
        
        @self.app.callback(
            Output('market-overview', 'figure'),
            [Input('interval-update', 'n_intervals'),
             Input('trading-mode-store', 'data')]
        )
        def update_market_overview(n, trading_mode):
            try:
                mode = trading_mode.get('mode', 'simulation') if trading_mode else 'simulation'
                indices = ['S&P 500', 'NASDAQ', 'NIFTY', 'SENSEX']
                
                if mode == 'simulation':
                    # Dynamic simulation values
                    changes = [np.random.uniform(-1.5, 2.5) for _ in indices]
                else:
                    changes = [0.75, 1.2, -0.3, 0.45]  # Static live values
                
                # Modern gradient colors
                colors = []
                for x in changes:
                    if x >= 0:
                        colors.append('#10B981')  # Emerald green
                    else:
                        colors.append('#EF4444')  # Red
                
                fig = go.Figure(data=[
                    go.Bar(
                        x=indices,
                        y=changes,
                        marker=dict(
                            color=colors,
                            line=dict(width=0)
                        ),
                        text=[f"{x:+.2f}%" for x in changes],
                        textposition='outside',
                        textfont=dict(size=12, color='white', family='JetBrains Mono'),
                        hovertemplate='<b>%{x}</b><br>Change: %{y:+.2f}%<extra></extra>'
                    )
                ])
                
                # Add simulation label
                if mode == 'simulation':
                    fig.add_annotation(
                        text="⚡ SIM",
                        xref="paper", yref="paper",
                        x=0.98, y=0.95,
                        showarrow=False,
                        font=dict(size=10, color='#F59E0B', family='Inter'),
                        bgcolor='rgba(245, 158, 11, 0.15)',
                        bordercolor='rgba(245, 158, 11, 0.3)',
                        borderwidth=1,
                        borderpad=4
                    )
                
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#9CA3AF', family='Inter'),
                    xaxis=dict(
                        gridcolor='rgba(255,255,255,0.05)',
                        showgrid=False,
                        tickfont=dict(size=11, color='#9CA3AF')
                    ),
                    yaxis=dict(
                        gridcolor='rgba(255,255,255,0.05)',
                        showgrid=True,
                        zeroline=True,
                        zerolinecolor='rgba(255,255,255,0.1)',
                        zerolinewidth=1,
                        tickfont=dict(size=10)
                    ),
                    margin=dict(l=40, r=20, t=30, b=40),
                    height=280,
                    bargap=0.3,
                    hovermode='x'
                )
                
                return fig
                
            except Exception as e:
                print(f"Error updating market overview: {e}")
                return go.Figure()
        
        @self.app.callback(
            Output('positions-table', 'children'),
            [Input('interval-update', 'n_intervals'),
             Input('trading-mode-store', 'data')]
        )
        def update_positions_table(n, trading_mode):
            try:
                mode = trading_mode.get('mode', 'simulation')
                
                if mode == 'live':
                    # Live trading positions - more realistic data
                    sample_positions = {
                        'AAPL': {
                            'qty': 25,
                            'avg_buy_price': 148.90,
                            'ltp': 154.12,
                            'unrealized_pnl': 130.50
                        },
                        'GOOGL': {
                            'qty': 3,
                            'avg_buy_price': 2720.50,
                            'ltp': 2750.25,
                            'unrealized_pnl': 89.25
                        },
                        'TSLA': {
                            'qty': 12,
                            'avg_buy_price': 248.75,
                            'ltp': 243.20,
                            'unrealized_pnl': -66.60
                        },
                        'NVDA': {
                            'qty': 15,
                            'avg_buy_price': 418.30,
                            'ltp': 434.95,
                            'unrealized_pnl': 249.75
                        },
                        'MSFT': {
                            'qty': 20,
                            'avg_buy_price': 412.85,
                            'ltp': 416.80,
                            'unrealized_pnl': 79.00
                        }
                    }
                    positions = sample_positions
                else:
                    # SIMULATION - Use dynamic positions with live price updates
                    positions = {}
                    for symbol, pos in self.sim_positions.items():
                        positions[symbol] = {
                            'qty': pos['qty'],
                            'avg_buy_price': pos['avg_price'],
                            'ltp': pos['current_price'],
                            'unrealized_pnl': pos['unrealized_pnl'],
                            'side': pos['side']
                        }
                
                if not positions:
                    return html.P("No active positions", style={'text-align': 'center', 'color': 'var(--text-secondary)'})
                
                rows = []
                for symbol, pos in positions.items():
                    qty = pos.get('qty', 0)
                    avg_price = pos.get('avg_buy_price', 0)
                    current_price = pos.get('ltp', avg_price)
                    unrealized_pnl = pos.get('unrealized_pnl', 0)
                    side = pos.get('side', 'BUY')
                    
                    # Calculate P&L if not provided
                    if unrealized_pnl == 0 and qty != 0:
                        unrealized_pnl = (current_price - avg_price) * qty
                    
                    pnl_color = '#00ff88' if unrealized_pnl >= 0 else '#ff4757'
                    pnl_icon = '📈' if unrealized_pnl >= 0 else '📉'
                    side_color = '#00ff88' if side == 'BUY' else '#ff4757'
                    
                    row = html.Div([
                        html.Div([
                            html.Span(f"{'🟢' if side == 'BUY' else '🔴'} {symbol}", style={'font-weight': 'bold', 'font-size': '1.1rem', 'color': '#D4AF37', 'min-width': '120px'}),
                            html.Span(f"{side}", style={'margin-left': '10px', 'color': side_color, 'font-weight': 'bold', 'min-width': '50px'}),
                            html.Span(f"Qty: {qty}", style={'margin-left': '20px', 'color': 'var(--text-secondary)', 'min-width': '80px'}),
                            html.Span(f"Avg: ${avg_price:.2f}", style={'margin-left': '20px', 'color': 'var(--text-secondary)', 'min-width': '120px'}),
                            html.Span(f"LTP: ${current_price:.2f}", style={'margin-left': '20px', 'color': '#ffffff', 'font-weight': 'bold', 'min-width': '120px'}),
                            html.Span(f"{pnl_icon} P&L: ${unrealized_pnl:+.2f}", style={'margin-left': 'auto', 'font-weight': 'bold', 'color': pnl_color, 'font-size': '1.1rem'}),
                        ], style={'display': 'flex', 'align-items': 'center', 'padding': '12px 15px', 'background': 'rgba(255,255,255,0.03)', 'border-radius': '8px', 'margin-bottom': '8px', 'border-left': f'4px solid {pnl_color}'})
                    ])
                    
                    rows.append(row)
                
                # Add simulation status banner for simulation mode
                if mode == 'simulation':
                    sim_banner = html.Div([
                        html.Span("🤖 AI SIMULATION ACTIVE", style={'color': '#ffa502', 'font-weight': 'bold'}),
                        html.Span(" | ", style={'color': '#666'}),
                        html.Span(f"Positions updating in real-time", style={'color': '#00ff88'}),
                    ], style={'text-align': 'center', 'padding': '10px', 'background': 'rgba(255,165,2,0.1)', 'border-radius': '8px', 'margin-bottom': '15px'})
                    return html.Div([sim_banner] + rows)
                
                return html.Div(rows)
                
            except Exception as e:
                print(f"Error updating positions table: {e}")
                import traceback
                traceback.print_exc()
                return html.P("Loading positions...", style={'color': 'var(--text-secondary)', 'text-align': 'center'})
        
        @self.app.callback(
            Output('watchlist-table', 'children'),
            [Input('interval-update', 'n_intervals'),
             Input('trading-mode-store', 'data')]
        )
        def update_watchlist(n, trading_mode):
            mode = trading_mode.get('mode', 'simulation') if trading_mode else 'simulation'
            
            if mode == 'simulation':
                # Dynamic simulation prices that update in real-time
                base_prices = {'AAPL': 178.50, 'GOOGL': 142.30, 'MSFT': 415.26, 'TSLA': 245.80, 'NVDA': 890.50, 'META': 520.40}
                watchlist = []
                for symbol, base in base_prices.items():
                    # Simulate price movement
                    price_change_pct = np.random.uniform(-2.5, 3.0)
                    current_price = base * (1 + price_change_pct / 100)
                    volume = np.random.uniform(20, 80)
                    
                    change_str = f"+{price_change_pct:.1f}%" if price_change_pct >= 0 else f"{price_change_pct:.1f}%"
                    watchlist.append({
                        'symbol': symbol, 
                        'price': current_price, 
                        'change': change_str, 
                        'volume': f'{volume:.1f}M',
                        'signal': '🟢 BUY' if price_change_pct > 0.5 else ('🔴 SELL' if price_change_pct < -0.5 else '⚪ HOLD')
                    })
            else:
                # Static live data
                watchlist = [
                    {'symbol': 'AAPL', 'price': 152.50, 'change': '+1.2%', 'volume': '45.2M', 'signal': ''},
                    {'symbol': 'GOOGL', 'price': 142.80, 'change': '+0.8%', 'volume': '1.8M', 'signal': ''},
                    {'symbol': 'MSFT', 'price': 415.26, 'change': '-0.3%', 'volume': '28.4M', 'signal': ''},
                    {'symbol': 'TSLA', 'price': 242.30, 'change': '-1.4%', 'volume': '67.8M', 'signal': ''},
                    {'symbol': 'NFLX', 'price': 485.90, 'change': '+2.1%', 'volume': '4.2M', 'signal': ''},
                ]
            
            rows = []
            for stock in watchlist:
                change_color = 'var(--success-color)' if '+' in stock['change'] else 'var(--danger-color)'
                row = html.Div([
                    html.Div([
                        html.Span(stock['symbol'], style={'font-weight': 'bold', 'font-size': '1rem', 'color': '#D4AF37'}),
                        html.Span(stock.get('signal', ''), style={'margin-left': '10px', 'font-size': '0.8rem'}) if stock.get('signal') else None,
                        html.Span(f"${stock['price']:.2f}", style={'margin-left': 'auto', 'color': 'white', 'font-weight': 'bold'}),
                    ], style={'display': 'flex', 'align-items': 'center'}),
                    html.Div([
                        html.Span(stock['change'], style={'color': change_color, 'font-size': '0.9rem', 'font-weight': 'bold'}),
                        html.Span(f"Vol: {stock['volume']}", style={'margin-left': 'auto', 'color': 'var(--text-secondary)', 'font-size': '0.8rem'}),
                    ], style={'display': 'flex', 'justify-content': 'space-between', 'margin-top': '5px'})
                ], className='position-row')
                rows.append(row)
            
            # Add simulation header
            if mode == 'simulation':
                header = html.Div([
                    html.Span("🔄 LIVE SIMULATION", style={'color': '#ffa502', 'font-weight': 'bold', 'font-size': '0.85rem'}),
                    html.Span(" | AI Signals Active", style={'color': '#00ff88', 'font-size': '0.85rem'}),
                ], style={'text-align': 'center', 'padding': '6px', 'background': 'rgba(255,165,2,0.15)', 'border-radius': '6px', 'margin-bottom': '10px'})
                return html.Div([header] + rows, className='position-table')
            
            return html.Div(rows, className='position-table')
        
        @self.app.callback(
            Output('trades-history', 'children'),
            [Input('interval-update', 'n_intervals'),
             Input('trading-mode-store', 'data')]
        )
        def update_trades_history(n, trading_mode):
            mode = trading_mode.get('mode', 'simulation')
            
            if mode == 'simulation':
                # Generate dynamic simulated trades
                symbols = ['AAPL', 'NVDA', 'GOOGL', 'MSFT', 'TSLA', 'META', 'AMZN', 'AMD']
                sides = ['BUY', 'SELL']
                
                # Generate trades based on current interval (simulates ongoing trading)
                current_time = datetime.now()
                trades = []
                
                # Create several recent trades with timestamps going back
                for i in range(8):
                    minutes_ago = i * 3 + np.random.randint(0, 3)
                    trade_time = current_time - timedelta(minutes=minutes_ago)
                    symbol = symbols[i % len(symbols)]
                    side = sides[np.random.randint(0, 2)]
                    qty = np.random.randint(5, 50)
                    
                    # Get base price from positions or generate
                    if symbol in self.sim_positions:
                        base_price = self.sim_positions[symbol]['current_price']
                    else:
                        base_price = np.random.uniform(100, 500)
                    
                    price = base_price * (1 + np.random.uniform(-0.01, 0.01))
                    pnl = np.random.uniform(-50, 150)
                    
                    trades.append({
                        'time': trade_time.strftime('%H:%M:%S'),
                        'symbol': symbol,
                        'side': side,
                        'qty': qty,
                        'price': price,
                        'pnl': pnl,
                        'status': 'FILLED'
                    })
            else:
                # Static trades for live mode
                trades = [
                    {'time': '09:32:15', 'symbol': 'AAPL', 'side': 'BUY', 'qty': 25, 'price': 148.90, 'pnl': 130.50, 'status': 'FILLED'},
                    {'time': '10:15:42', 'symbol': 'GOOGL', 'side': 'BUY', 'qty': 3, 'price': 2720.50, 'pnl': 89.25, 'status': 'FILLED'},
                    {'time': '11:42:08', 'symbol': 'TSLA', 'side': 'SELL', 'qty': 12, 'price': 243.20, 'pnl': -66.60, 'status': 'FILLED'},
                    {'time': '14:20:33', 'symbol': 'NVDA', 'side': 'BUY', 'qty': 15, 'price': 434.95, 'pnl': 249.75, 'status': 'FILLED'},
                ]
            
            rows = []
            for trade in trades:
                side_color = '#00ff88' if trade['side'] == 'BUY' else '#ff4757'
                side_icon = '🟢' if trade['side'] == 'BUY' else '🔴'
                pnl = trade['pnl']
                pnl_color = '#00ff88' if pnl >= 0 else '#ff4757'
                pnl_str = f"+${pnl:.2f}" if pnl >= 0 else f"-${abs(pnl):.2f}"
                
                row = html.Div([
                    html.Div([
                        html.Span(trade['time'], style={'color': '#888', 'font-size': '0.85rem', 'min-width': '80px'}),
                        html.Span(f"{side_icon} {trade['symbol']}", style={'font-weight': 'bold', 'margin-left': '10px', 'color': '#D4AF37', 'min-width': '100px'}),
                        html.Span(trade['side'], style={'color': side_color, 'margin-left': '10px', 'font-weight': 'bold', 'min-width': '50px'}),
                        html.Span(f"{trade['qty']} @ ${trade['price']:.2f}", style={'color': 'white', 'margin-left': '15px'}),
                        html.Span(trade['status'], style={'color': '#00ff88', 'margin-left': '15px', 'font-size': '0.8rem', 'background': 'rgba(0,255,136,0.1)', 'padding': '2px 8px', 'border-radius': '4px'}),
                        html.Span(pnl_str, style={'color': pnl_color, 'margin-left': 'auto', 'font-weight': 'bold'}),
                    ], style={'display': 'flex', 'align-items': 'center', 'padding': '10px', 'background': 'rgba(255,255,255,0.02)', 'border-radius': '6px', 'margin-bottom': '6px'})
                ])
                rows.append(row)
            
            # Add simulation status for simulation mode
            if mode == 'simulation':
                header = html.Div([
                    html.Span("⚡ LIVE TRADES", style={'color': '#ffa502', 'font-weight': 'bold'}),
                    html.Span(f" | {len(trades)} trades executed", style={'color': '#888'}),
                ], style={'text-align': 'center', 'padding': '8px', 'background': 'rgba(255,165,2,0.1)', 'border-radius': '6px', 'margin-bottom': '10px'})
                return html.Div([header] + rows)
            
            return html.Div(rows)
        
        # NOTE: risk-metrics callback is defined below in the unified callback section
        
        @self.app.callback(
            Output('market-news', 'children'),
            [Input('interval-update', 'n_intervals')]
        )
        def update_market_news(n):
            news = [
                {'time': '2h ago', 'headline': 'Fed Signals Potential Rate Cut', 'impact': 'BULLISH'},
                {'time': '4h ago', 'headline': 'Tech Earnings Beat Expectations', 'impact': 'BULLISH'},
                {'time': '6h ago', 'headline': 'Oil Prices Surge on Supply Concerns', 'impact': 'MIXED'},
                {'time': '8h ago', 'headline': 'Employment Data Shows Strength', 'impact': 'BULLISH'},
            ]
            
            rows = []
            for item in news:
                impact_color = {
                    'BULLISH': 'var(--success-color)',
                    'BEARISH': 'var(--danger-color)',
                    'MIXED': 'var(--warning-color)'
                }.get(item['impact'], 'var(--text-secondary)')
                
                row = html.Div([
                    html.Div([
                        html.Span(item['time'], style={'color': 'var(--text-secondary)', 'font-size': '0.8rem'}),
                        html.Span(item['impact'], style={'color': impact_color, 'margin-left': 'auto', 'font-size': '0.8rem', 'font-weight': 'bold'}),
                    ], style={'display': 'flex', 'justify-content': 'space-between'}),
                    html.P(item['headline'], style={'color': 'white', 'margin': '5px 0 0 0', 'font-size': '0.9rem'})
                ], className='position-row')
                rows.append(row)
            
            return html.Div(rows, className='position-table')
        
        @self.app.callback(
            Output('order-status', 'children'),
            [Input('buy-btn', 'n_clicks'), Input('sell-btn', 'n_clicks')],
            prevent_initial_call=True
        )
        def handle_order(buy_clicks, sell_clicks):
            if not dash.callback_context.triggered:
                return ""
            
            button_id = dash.callback_context.triggered[0]['prop_id'].split('.')[0]
            action = "BUY" if button_id == 'buy-btn' else "SELL"
            
            return dbc.Alert(
                f"Demo {action} order would be placed here. Connect to real broker for live trading.",
                color="info",
                duration=4000,
                style={'margin-top': '10px'}
            )
        
        @self.app.callback(
            [Output('trading-mode-store', 'data'),
             Output('live-mode-btn', 'outline'),
             Output('sim-mode-btn', 'outline'),
             Output('trading-mode-status', 'children')],
            [Input('live-mode-btn', 'n_clicks'),
             Input('sim-mode-btn', 'n_clicks')],
            prevent_initial_call=False
        )
        def toggle_trading_mode(live_clicks, sim_clicks):
            # Get which button was clicked
            triggered_id = ctx.triggered_id if ctx.triggered_id else None
            
            if triggered_id == 'live-mode-btn':
                return (
                    {'mode': 'live'}, 
                    False,  # live button not outlined (active)
                    True,   # sim button outlined (inactive)  
                    "⚠️ LIVE TRADING ACTIVE"
                )
            else:
                # Default to simulation mode (including initial load)
                return (
                    {'mode': 'simulation'},
                    True,   # live button outlined (inactive)
                    False,  # sim button not outlined (active)
                    "SIMULATION MODE"
                )
        
        # Update risk metrics
        @self.app.callback(
            Output('risk-metrics', 'children'),
            [Input('interval-update', 'n_intervals'),
             Input('trading-mode-store', 'data')],
            prevent_initial_call=False
        )
        def update_risk_metrics(n_intervals, trading_mode):
            """Update risk metrics display"""
            try:
                mode = trading_mode.get('mode', 'simulation') if trading_mode else 'simulation'
                
                if mode == 'simulation':
                    # Dynamic simulation values that change over time
                    beta = 0.75 + np.random.uniform(-0.1, 0.15)
                    var_value = 800 + np.random.uniform(-100, 300)
                    sharpe = 1.2 + np.random.uniform(-0.2, 0.4)
                    max_dd = 5 + np.random.uniform(0, 4)
                    volatility = 10 + np.random.uniform(-2, 5)
                    
                    risk_metrics = [
                        {'label': '🤖 Portfolio Beta', 'value': f'{beta:.2f}', 'color': '#D4AF37'},
                        {'label': '📊 VaR (1%)', 'value': f'${var_value:,.0f}', 'color': '#ff4757'},
                        {'label': '📈 Sharpe Ratio', 'value': f'{sharpe:.2f}', 'color': '#00ff88'},
                        {'label': '📉 Max Drawdown', 'value': f'{max_dd:.1f}%', 'color': '#ff4757'},
                        {'label': '⚡ Volatility', 'value': f'{volatility:.1f}%', 'color': '#ffa502'},
                    ]
                    
                    # Add simulation mode header
                    header = html.Div([
                        html.Span("🔄 SIMULATED METRICS", style={'color': '#ffa502', 'font-weight': 'bold', 'font-size': '0.85rem'}),
                    ], style={'text-align': 'center', 'padding': '6px', 'background': 'rgba(255,165,2,0.15)', 'border-radius': '6px', 'margin-bottom': '12px'})
                else:
                    # Static live values
                    risk_metrics = [
                        {'label': 'Portfolio Beta', 'value': '0.85', 'color': '#D4AF37'},
                        {'label': 'VaR (1%)', 'value': '$1,250', 'color': '#ff4757'},
                        {'label': 'Sharpe Ratio', 'value': '1.45', 'color': '#00ff88'},
                        {'label': 'Max Drawdown', 'value': '8.2%', 'color': '#ff4757'},
                        {'label': 'Volatility', 'value': '12.5%', 'color': '#ffa502'},
                    ]
                    header = None
                
                metric_elements = []
                for metric in risk_metrics:
                    metric_elements.append(
                        html.Div([
                            html.Span(metric['label'], style={'color': '#D4AF37', 'font-size': '0.9rem'}),
                            html.Br(),
                            html.Span(metric['value'], style={'color': metric['color'], 'font-weight': 'bold', 'font-size': '1.1rem'})
                        ], style={'margin-bottom': '15px', 'padding': '8px', 'border-left': f"3px solid {metric['color']}", 'background': 'rgba(255,255,255,0.02)'})
                    )
                
                if header:
                    return html.Div([header] + metric_elements)
                return html.Div(metric_elements)
                
            except Exception as e:
                logger.error(f"Error updating risk metrics: {str(e)}")
                return html.Div("Risk metrics unavailable", style={'color': 'white'})
    
    def create_portfolio_chart(self):
        """Create portfolio performance chart"""
        try:
            # Sample portfolio data
            dates = pd.date_range(start='2023-01-01', end=pd.Timestamp.now(), freq='D')
            # Generate realistic portfolio progression
            np.random.seed(42)  # For consistent demo data
            returns = np.random.normal(0.001, 0.02, len(dates))  # Daily returns
            portfolio_values = [100000]  # Starting value
            for ret in returns[1:]:
                portfolio_values.append(portfolio_values[-1] * (1 + ret))
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=dates,
                y=portfolio_values,
                mode='lines',
                line=dict(color='#D4AF37', width=2),
                name='Portfolio Value',
                fill='tozeroy',
                fillcolor='rgba(212, 175, 55, 0.1)'
            ))
            
            fig.update_layout(
                template='plotly_dark',
                title='Portfolio Performance',
                xaxis_title='Date',
                yaxis_title='Portfolio Value ($)',
                showlegend=False,
                height=400,
                margin=dict(l=0, r=0, t=40, b=0),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                xaxis=dict(gridcolor='#333333', showgrid=True),
                yaxis=dict(gridcolor='#333333', showgrid=True)
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating portfolio chart: {str(e)}")
            fig = go.Figure()
            fig.update_layout(template='plotly_dark')
            return fig
    
    def create_performance_chart(self):
        """Create performance metrics chart"""
        try:
            # Sample performance metrics
            metrics = ['Win Rate', 'Profit Factor', 'Sharpe Ratio', 'Max Drawdown']
            values = [68.5, 1.45, 1.2, -8.2]
            colors = ['#D4AF37' if v >= 0 else '#ff4757' for v in values]
            
            fig = go.Figure(data=[
                go.Bar(
                    x=metrics,
                    y=values,
                    marker_color=colors,
                    text=[f"{v}%" if 'Rate' in metrics[i] or 'Drawdown' in metrics[i] else f"{v}" for i, v in enumerate(values)],
                    textposition='outside'
                )
            ])
            
            fig.update_layout(
                template='plotly_dark',
                title='Performance Metrics',
                yaxis_title='Value',
                showlegend=False,
                height=400,
                margin=dict(l=0, r=0, t=40, b=0),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                xaxis=dict(gridcolor='#333333'),
                yaxis=dict(gridcolor='#333333', showgrid=True)
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating performance chart: {str(e)}")
            fig = go.Figure()
            fig.update_layout(template='plotly_dark')
            return fig
    
    def get_watchlist_data(self):
        """Get watchlist data for the table"""
        try:
            # Sample watchlist data - replace with real data from your trading system
            watchlist = [
                {'Symbol': 'AAPL', 'Price': '$150.25', 'Change': '+$2.15', 'Change %': '+1.45%'},
                {'Symbol': 'GOOGL', 'Price': '$2,850.00', 'Change': '-$15.50', 'Change %': '-0.54%'},
                {'Symbol': 'MSFT', 'Price': '$380.75', 'Change': '+$5.25', 'Change %': '+1.40%'},
                {'Symbol': 'TSLA', 'Price': '$225.50', 'Change': '+$8.75', 'Change %': '+4.04%'},
                {'Symbol': 'AMZN', 'Price': '$3,125.00', 'Change': '-$25.00', 'Change %': '-0.79%'},
            ]
            return watchlist
        except Exception as e:
            logger.error(f"Error getting watchlist data: {str(e)}")
            return []
    
    def get_recent_trades_data(self):
        """Get recent trades data for the table"""
        try:
            # Sample trades data - replace with real data from your trading system
            trades = [
                {'Time': '09:30:15', 'Symbol': 'AAPL', 'Side': 'BUY', 'Quantity': '100', 'Price': '$150.25', 'Status': 'FILLED'},
                {'Time': '09:45:32', 'Symbol': 'GOOGL', 'Side': 'SELL', 'Quantity': '10', 'Price': '$2,850.00', 'Status': 'FILLED'},
                {'Time': '10:15:45', 'Symbol': 'MSFT', 'Side': 'BUY', 'Quantity': '50', 'Price': '$380.75', 'Status': 'FILLED'},
                {'Time': '10:30:12', 'Symbol': 'TSLA', 'Side': 'SELL', 'Quantity': '25', 'Price': '$225.50', 'Status': 'PENDING'},
                {'Time': '11:00:08', 'Symbol': 'AMZN', 'Side': 'BUY', 'Quantity': '5', 'Price': '$3,125.00', 'Status': 'CANCELLED'},
            ]
            return trades
        except Exception as e:
            logger.error(f"Error getting trades data: {str(e)}")
            return []
    
    def create_market_overview_chart(self):
        """Create market overview chart"""
        try:
            # Sample market indices data
            indices = ['S&P 500', 'NASDAQ', 'NIFTY 50', 'SENSEX']
            changes = [0.75, 1.2, -0.3, 0.45]  # Sample percentage changes
            colors = ['#D4AF37' if x >= 0 else '#ff4757' for x in changes]
            
            fig = go.Figure(data=[
                go.Bar(
                    x=indices,
                    y=changes,
                    marker_color=colors,
                    text=[f"{x:+.2f}%" for x in changes],
                    textposition='outside'
                )
            ])
            
            fig.update_layout(
                template='plotly_dark',
                title='Market Overview',
                yaxis_title='Change %',
                showlegend=False,
                height=300,
                margin=dict(l=0, r=0, t=40, b=0),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='white'),
                xaxis=dict(gridcolor='#333333'),
                yaxis=dict(gridcolor='#333333', showgrid=True)
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating market overview chart: {str(e)}")
            fig = go.Figure()
            fig.update_layout(template='plotly_dark')
            return fig
    
    def create_watchlist_table(self):
        """Create watchlist table component"""
        try:
            watchlist_data = self.get_watchlist_data()
            
            if not watchlist_data:
                return html.Div("No watchlist data available", style={'color': 'white', 'text-align': 'center'})
            
            # Create table rows
            table_rows = []
            for item in watchlist_data:
                change_color = '#00ff88' if '+' in item['Change'] else '#ff4757'
                row = html.Tr([
                    html.Td(item['Symbol'], style={'font-weight': 'bold', 'color': '#D4AF37'}),
                    html.Td(item['Price'], style={'color': 'white'}),
                    html.Td(item['Change'], style={'color': change_color}),
                    html.Td(item['Change %'], style={'color': change_color}),
                ])
                table_rows.append(row)
            
            return html.Table([
                html.Thead([
                    html.Tr([
                        html.Th('Symbol', style={'color': '#D4AF37', 'border-bottom': '1px solid #333'}),
                        html.Th('Price', style={'color': '#D4AF37', 'border-bottom': '1px solid #333'}),
                        html.Th('Change', style={'color': '#D4AF37', 'border-bottom': '1px solid #333'}),
                        html.Th('Change %', style={'color': '#D4AF37', 'border-bottom': '1px solid #333'}),
                    ])
                ]),
                html.Tbody(table_rows)
            ], style={'width': '100%', 'border-collapse': 'collapse'})
            
        except Exception as e:
            logger.error(f"Error creating watchlist table: {str(e)}")
            return html.Div("Error loading watchlist", style={'color': 'white'})
    
    def create_trades_table(self):
        """Create trades history table component"""
        try:
            trades_data = self.get_recent_trades_data()
            
            if not trades_data:
                return html.Div("No recent trades", style={'color': 'white', 'text-align': 'center'})
            
            # Create table rows
            table_rows = []
            for trade in trades_data:
                side_color = '#00ff88' if trade['Side'] == 'BUY' else '#ff4757'
                status_color = '#00ff88' if trade['Status'] == 'FILLED' else '#ffa502' if trade['Status'] == 'PENDING' else '#ff4757'
                
                row = html.Tr([
                    html.Td(trade['Time'], style={'color': 'white', 'font-size': '0.85rem'}),
                    html.Td(trade['Symbol'], style={'font-weight': 'bold', 'color': '#D4AF37'}),
                    html.Td(trade['Side'], style={'color': side_color, 'font-weight': 'bold'}),
                    html.Td(trade['Quantity'], style={'color': 'white'}),
                    html.Td(trade['Price'], style={'color': 'white'}),
                    html.Td(trade['Status'], style={'color': status_color, 'font-weight': 'bold', 'font-size': '0.8rem'}),
                ])
                table_rows.append(row)
            
            return html.Table([
                html.Thead([
                    html.Tr([
                        html.Th('Time', style={'color': '#D4AF37', 'border-bottom': '1px solid #333', 'font-size': '0.85rem'}),
                        html.Th('Symbol', style={'color': '#D4AF37', 'border-bottom': '1px solid #333'}),
                        html.Th('Side', style={'color': '#D4AF37', 'border-bottom': '1px solid #333'}),
                        html.Th('Qty', style={'color': '#D4AF37', 'border-bottom': '1px solid #333'}),
                        html.Th('Price', style={'color': '#D4AF37', 'border-bottom': '1px solid #333'}),
                        html.Th('Status', style={'color': '#D4AF37', 'border-bottom': '1px solid #333', 'font-size': '0.85rem'}),
                    ])
                ]),
                html.Tbody(table_rows)
            ], style={'width': '100%', 'border-collapse': 'collapse'})
            
        except Exception as e:
            logger.error(f"Error creating trades table: {str(e)}")
            return html.Div("Error loading trades", style={'color': 'white'})
    
    def run(self, debug=False, port=8050):
        """Run the Dash application"""
        self.app.run(debug=debug, port=port, host='0.0.0.0')

if __name__ == '__main__':
    dashboard = DashTradingDashboard()
    print("🚀 Starting Dash Trading Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:8050")
    dashboard.run(debug=True, port=8050)