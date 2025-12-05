#!/usr/bin/env python3
"""
Advanced Smart Traffic Monitoring System Launcher
Features: Speed Detection, License Plate Recognition, Web Dashboard, Database
"""

import sys
import os
import subprocess
import time
import threading

# Add src to path
sys.path.append('src')

def check_dependencies():
    """Check if advanced dependencies are installed"""
    required_packages = [
        'opencv-python', 'ultralytics', 'easyocr', 'dash', 
        'plotly', 'pandas', 'matplotlib', 'pyyaml'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    return missing

def install_dependencies(packages):
    """Install missing dependencies"""
    print("Installing missing dependencies...")
    for package in packages:
        print(f"Installing {package}...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', package])

def start_dashboard():
    """Start web dashboard"""
    try:
        from web.dashboard import TrafficDashboard
        print("🌐 Starting Web Dashboard...")
        dashboard = TrafficDashboard()
        dashboard.run(debug=False, port=8050)
    except Exception as e:
        print(f"❌ Dashboard failed to start: {e}")

def main():
    print("=" * 60)
    print("🚦 ADVANCED SMART TRAFFIC MONITORING SYSTEM")
    print("=" * 60)
    print()
    print("🔧 Features:")
    print("   ✅ AI Vehicle Detection (YOLOv8)")
    print("   ✅ Speed Detection & Violations")
    print("   ✅ License Plate Recognition")
    print("   ✅ Adaptive Traffic Lights")
    print("   ✅ Real-time Web Dashboard")
    print("   ✅ SQLite Database Storage")
    print("   ✅ Advanced Analytics")
    print()
    
    # Check dependencies
    print("🔍 Checking dependencies...")
    missing = check_dependencies()
    
    if missing:
        print(f"❌ Missing packages: {', '.join(missing)}")
        choice = input("Install missing packages? (y/n): ").lower()
        if choice == 'y':
            install_dependencies(missing)
        else:
            print("❌ Cannot run without required packages")
            return
    else:
        print("✅ All dependencies found")
    
    # Create directories
    os.makedirs('data', exist_ok=True)
    os.makedirs('database', exist_ok=True)
    
    print()
    print("🚀 Starting Advanced Traffic Monitor...")
    print("📊 Web Dashboard will be available at: http://localhost:8050")
    print()
    print("⌨️  Controls:")
    print("   'q' - Quit system")
    print("   's' - Save analytics data")
    print("   'r' - Generate reports")
    print("   'c' - Cleanup old database records")
    print()
    
    try:
        # Import and run advanced system
        from src.advanced_main import AdvancedTrafficMonitor
        
        # Use advanced config if available
        config_path = "config/advanced_config.yaml"
        if not os.path.exists(config_path):
            config_path = "config/config.yaml"
        
        monitor = AdvancedTrafficMonitor(config_path)
        monitor.run()
        
    except FileNotFoundError as e:
        print(f"❌ Configuration file not found: {e}")
        print("💡 Make sure config/config.yaml exists")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print()
        print("🔧 Troubleshooting:")
        print("1. Check camera connection")
        print("2. Verify all packages installed: pip install -r requirements_advanced.txt")
        print("3. Check config file settings")
        print("4. Try running simple_demo.py first")

if __name__ == "__main__":
    main()