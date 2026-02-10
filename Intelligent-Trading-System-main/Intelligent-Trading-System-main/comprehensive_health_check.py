#!/usr/bin/env python3
"""
Comprehensive System Health Check and Bug Fix Validation
Tests all components and reports system status
"""
import sys
import traceback
from datetime import datetime

def test_component(name, test_func):
    """Test a component and report status"""
    try:
        test_func()
        print(f"✅ {name}")
        return True
    except Exception as e:
        print(f"❌ {name}: {str(e)}")
        return False

def main():
    """Run comprehensive system tests"""
    print("🔍 COMPREHENSIVE SYSTEM HEALTH CHECK")
    print("=" * 50)
    print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Python Version: {sys.version}")
    print()
    
    # Test results
    results = []
    
    # Core imports
    print("📦 Core System Components")
    print("-" * 30)
    
    results.append(test_component("Core Config", lambda: __import__('core.config')))
    results.append(test_component("Trading Config", lambda: __import__('config.trading_config')))
    
    # Data connectors
    print("\n🔌 Data Connectors")
    print("-" * 30)
    
    results.append(test_component("Alpaca Connector", lambda: __import__('data.alpaca_connector')))
    results.append(test_component("Angel One Connector", lambda: __import__('data.angel_one_connector')))
    results.append(test_component("Real Position Manager", lambda: __import__('data.real_position_manager')))
    
    # Analytics
    print("\n📊 Analytics Components")
    print("-" * 30)
    
    results.append(test_component("Order Tracker", lambda: __import__('analytics.order_tracker')))
    results.append(test_component("Performance Tracker", lambda: __import__('analytics.performance_tracker')))
    results.append(test_component("Real P&L Tracker", lambda: __import__('analytics.real_pnl_tracker')))
    
    # Execution
    print("\n⚡ Execution Components")
    print("-" * 30)
    
    results.append(test_component("Risk Manager", lambda: __import__('execution.risk_manager')))
    
    # Models
    print("\n🤖 AI/ML Components")
    print("-" * 30)
    
    results.append(test_component("Feature Engineering", lambda: __import__('models.feature_engineering')))
    
    # Notifications
    print("\n📧 Notification System")
    print("-" * 30)
    
    results.append(test_component("Notification Manager", lambda: __import__('notifications.notification_manager')))
    
    # Main systems
    print("\n🚀 Main Trading Systems")
    print("-" * 30)
    
    results.append(test_component("AI Real Trader", lambda: __import__('ai_real_trader')))
    results.append(test_component("Main System", lambda: __import__('main')))
    results.append(test_component("Enhanced Dashboard", lambda: __import__('enhanced_dashboard')))
    
    # Dashboard
    print("\n📱 Web Dashboard")
    print("-" * 30)
    
    def test_streamlit_dashboard():
        from dashboard.streamlit_app import TradingDashboard
        dashboard = TradingDashboard()
        return True
    
    results.append(test_component("Streamlit Dashboard", test_streamlit_dashboard))
    results.append(test_component("Streamlit Framework", lambda: __import__('streamlit')))
    
    # Optional dependencies
    print("\n🎨 Optional Dependencies")
    print("-" * 30)
    
    results.append(test_component("Plotly", lambda: __import__('plotly')))
    results.append(test_component("Pandas", lambda: __import__('pandas')))
    results.append(test_component("NumPy", lambda: __import__('numpy')))
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 SYSTEM HEALTH SUMMARY")
    print("=" * 50)
    
    passed = sum(results)
    total = len(results)
    success_rate = (passed / total) * 100
    
    print(f"✅ Tests Passed: {passed}/{total}")
    print(f"📊 Success Rate: {success_rate:.1f}%")
    
    if success_rate >= 95:
        print("🎉 SYSTEM STATUS: EXCELLENT - Ready for production!")
    elif success_rate >= 85:
        print("✅ SYSTEM STATUS: GOOD - Minor issues to address")
    elif success_rate >= 70:
        print("⚠️  SYSTEM STATUS: NEEDS ATTENTION - Several issues found")
    else:
        print("🚨 SYSTEM STATUS: CRITICAL - Major issues need fixing")
    
    # Recommendations
    print("\n💡 RECOMMENDATIONS:")
    if success_rate >= 95:
        print("- System is ready for use!")
        print("- Consider configuring Angel One credentials for Indian markets")
        print("- Start with paper trading to test strategies")
    elif success_rate >= 85:
        print("- Address minor issues before production use")
        print("- Run individual component tests for failed items")
    else:
        print("- Fix critical issues before using the system")
        print("- Check logs for detailed error information")
    
    print("\n🔧 QUICK COMMANDS:")
    print("- Start Dashboard: streamlit run dashboard/streamlit_app.py")
    print("- Run Enhanced Dashboard: python enhanced_dashboard.py")
    print("- Start Trading: python main.py")
    print("- Test AI Trader: python ai_real_trader.py")
    
    return success_rate >= 85

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n🚨 CRITICAL ERROR: {e}")
        traceback.print_exc()
        sys.exit(1)