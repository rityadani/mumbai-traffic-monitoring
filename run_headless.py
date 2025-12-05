#!/usr/bin/env python3
"""
Headless Traffic Monitor - No GUI display, web dashboard only
"""

import sys
import os
import time
import threading
sys.path.append('src')

class HeadlessTrafficMonitor:
    def __init__(self):
        from src.vehicle_detector import VehicleDetector
        from src.traffic_counter import TrafficCounter
        from src.speed_detector import SpeedDetector
        from database.traffic_db import TrafficDatabase
        
        self.detector = VehicleDetector()
        self.counter = TrafficCounter()
        self.speed_detector = SpeedDetector()
        self.database = TrafficDatabase()
        self.running = False
        
    def simulate_traffic_data(self):
        """Generate simulated traffic data"""
        import random
        
        vehicle_id = 1
        while self.running:
            # Simulate 1-5 vehicles
            num_vehicles = random.randint(1, 5)
            
            for i in range(num_vehicles):
                speed = random.randint(30, 80)
                vehicle_type = random.choice(['car', 'truck', 'motorcycle'])
                
                # Log to database
                self.database.log_vehicle(
                    vehicle_id=str(vehicle_id),
                    vehicle_type=vehicle_type,
                    speed=speed
                )
                
                # Check violations
                if speed > 60:
                    self.database.log_speed_violation(
                        vehicle_id=str(vehicle_id),
                        speed=speed,
                        speed_limit=60
                    )
                
                vehicle_id += 1
            
            # Log traffic stats
            self.database.log_traffic_stats(
                total_vehicles=vehicle_id,
                avg_speed=random.randint(45, 65),
                traffic_density=random.uniform(0.2, 0.8),
                light_state=random.choice(['RED', 'GREEN']),
                violations=random.randint(0, 3)
            )
            
            time.sleep(2)  # Generate data every 2 seconds
    
    def start_dashboard(self):
        """Start web dashboard"""
        try:
            from web.dashboard import TrafficDashboard
            dashboard = TrafficDashboard()
            dashboard.run(debug=False, port=8050)
        except Exception as e:
            print(f"Dashboard error: {e}")
    
    def run(self):
        """Run headless monitoring"""
        self.running = True
        
        print("🚦 Headless Traffic Monitor Started")
        print("📊 Web Dashboard: http://localhost:8050")
        print("📈 Generating simulated traffic data...")
        print("Press Ctrl+C to stop")
        
        # Start dashboard
        dashboard_thread = threading.Thread(target=self.start_dashboard, daemon=True)
        dashboard_thread.start()
        
        # Start data simulation
        data_thread = threading.Thread(target=self.simulate_traffic_data, daemon=True)
        data_thread.start()
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Shutting down...")
            self.running = False

def main():
    print("=" * 50)
    print("🚦 HEADLESS TRAFFIC MONITORING SYSTEM")
    print("=" * 50)
    print("✅ No camera or display required")
    print("✅ Web dashboard with simulated data")
    print("✅ Database storage and analytics")
    print()
    
    try:
        os.makedirs('data', exist_ok=True)
        os.makedirs('database', exist_ok=True)
        
        monitor = HeadlessTrafficMonitor()
        monitor.run()
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()