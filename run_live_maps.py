#!/usr/bin/env python3
"""
Run Live Maps Dashboard with Backend
"""

import threading
import time
import sys
import os

def start_backend():
    """Start live maps backend"""
    try:
        from backend.live_maps_backend import LiveMapsBackend
        backend = LiveMapsBackend()
        backend.start_backend()
        
        print("✅ Live backend started - generating real-time data")
        
        while True:
            time.sleep(1)
            
    except Exception as e:
        print(f"❌ Backend error: {e}")

def start_dashboard():
    """Start live maps dashboard"""
    try:
        from web.live_maps_dashboard import LiveMapsDashboard
        dashboard = LiveMapsDashboard()
        dashboard.run(debug=False, port=5000)
        
    except Exception as e:
        print(f"❌ Dashboard error: {e}")

def main():
    print("🗺️ MUMBAI LIVE MAPS SYSTEM")
    print("=" * 40)
    print("✅ Interactive Mumbai traffic maps")
    print("✅ Real-time data backend")
    print("✅ Live traffic monitoring")
    print("📊 Dashboard: http://localhost:5000")
    print()
    
    # Create directories
    os.makedirs('data', exist_ok=True)
    os.makedirs('database', exist_ok=True)
    
    # Start backend in separate thread
    backend_thread = threading.Thread(target=start_backend, daemon=True)
    backend_thread.start()
    
    # Give backend time to start
    time.sleep(2)
    
    # Start dashboard (main thread)
    try:
        print("🚀 Starting live maps dashboard...")
        start_dashboard()
        
    except KeyboardInterrupt:
        print("\n🛑 Shutting down live maps system...")

if __name__ == "__main__":
    main()