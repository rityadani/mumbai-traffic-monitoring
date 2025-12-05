#!/usr/bin/env python3
"""
Live Maps Backend - Real-time data processing for Mumbai traffic
"""

import time
import threading
import json
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from database.traffic_db import TrafficDatabase

class LiveMapsBackend:
    def __init__(self):
        self.db = TrafficDatabase()
        self.running = False
        
        # Mumbai live traffic points
        self.traffic_points = [
            {"id": 1, "name": "Bandra-Kurla Complex", "lat": 19.0596, "lng": 72.8656, "type": "junction"},
            {"id": 2, "name": "Andheri East Metro", "lat": 19.1136, "lng": 72.8697, "type": "metro"},
            {"id": 3, "name": "Powai Junction", "lat": 19.1176, "lng": 72.9060, "type": "junction"},
            {"id": 4, "name": "Goregaon Station", "lat": 19.1663, "lng": 72.8526, "type": "station"},
            {"id": 5, "name": "Malad West", "lat": 19.1875, "lng": 72.8449, "type": "residential"}
        ]
    
    def generate_live_traffic_data(self):
        """Generate realistic live traffic data"""
        import datetime
        import random
        
        current_hour = datetime.datetime.now().hour
        
        for point in self.traffic_points:
            # Generate realistic traffic based on location and time
            base_traffic = self.get_base_traffic(point['type'], current_hour)
            
            # Add variations
            variation = random.randint(-15, 15)
            traffic_level = max(5, min(95, base_traffic + variation))
            
            # Calculate speed based on traffic
            speed = max(8, 55 - (traffic_level * 0.5))
            
            # Generate vehicle count
            vehicle_count = int(traffic_level * 1.5)
            
            # Log to database
            self.db.log_vehicle(
                vehicle_id=f"LIVE_{point['id']}_{int(time.time())}",
                vehicle_type="live_traffic",
                speed=speed,
                location=point['name']
            )
            
            # Log traffic stats
            self.db.log_traffic_stats(
                total_vehicles=vehicle_count,
                avg_speed=speed,
                traffic_density=traffic_level / 100.0,
                light_state="RED" if traffic_level > 70 else "GREEN",
                violations=0
            )
            
            print(f"📍 {point['name']}: {traffic_level}% congestion, {speed:.1f} km/h")
    
    def get_base_traffic(self, location_type, hour):
        """Get base traffic level by location type and hour"""
        patterns = {
            'junction': [25, 20, 15, 12, 18, 35, 65, 85, 75, 60, 65, 70, 75, 70, 65, 60, 70, 85, 90, 80, 60, 40, 30, 28],
            'metro': [30, 25, 20, 15, 25, 45, 75, 90, 80, 65, 60, 65, 70, 65, 60, 55, 65, 80, 85, 75, 55, 35, 30, 32],
            'station': [35, 30, 25, 20, 30, 50, 80, 95, 85, 70, 65, 70, 75, 70, 65, 60, 70, 85, 90, 80, 60, 40, 35, 38],
            'residential': [15, 12, 10, 8, 12, 25, 45, 70, 60, 45, 40, 45, 50, 45, 40, 35, 50, 70, 80, 70, 50, 30, 20, 18]
        }
        
        return patterns.get(location_type, patterns['junction'])[hour]
    
    def run_live_backend(self):
        """Run live backend processing"""
        print("🔄 Starting live Mumbai traffic backend...")
        
        while self.running:
            try:
                self.generate_live_traffic_data()
                print("⏳ Next update in 10 seconds...")
                time.sleep(10)
                
            except Exception as e:
                print(f"❌ Backend error: {e}")
                time.sleep(5)
    
    def start_backend(self):
        """Start backend in separate thread"""
        self.running = True
        backend_thread = threading.Thread(target=self.run_live_backend, daemon=True)
        backend_thread.start()
        return backend_thread
    
    def stop_backend(self):
        """Stop backend processing"""
        self.running = False

def main():
    backend = LiveMapsBackend()
    
    try:
        backend.start_backend()
        print("✅ Backend running - generating live traffic data")
        
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        backend.stop_backend()

if __name__ == "__main__":
    main()