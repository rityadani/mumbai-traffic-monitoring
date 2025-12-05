#!/usr/bin/env python3
"""
Demo Sensors - Simulates real sensor data without hardware
"""

import time
import threading
import random
import sys
import os
sys.path.append('src')

class DemoSensors:
    def __init__(self):
        from database.traffic_db import TrafficDatabase
        self.db = TrafficDatabase()
        self.running = False
    
    def simulate_gps_tracker(self):
        """Simulate GPS tracker data"""
        mumbai_routes = [
            {"name": "Western Express Highway", "lat": 19.0760, "lng": 72.8777},
            {"name": "Eastern Express Highway", "lat": 19.1136, "lng": 72.8697},
            {"name": "Bandra-Worli Sea Link", "lat": 19.0544, "lng": 72.8406}
        ]
        
        while self.running:
            for route in mumbai_routes:
                # Simulate moving GPS coordinates
                lat = route["lat"] + random.uniform(-0.01, 0.01)
                lng = route["lng"] + random.uniform(-0.01, 0.01)
                speed = random.randint(15, 60)
                
                self.db.log_vehicle(
                    vehicle_id=f"GPS_{int(time.time())}_{route['name'][:3]}",
                    vehicle_type="gps_tracked",
                    speed=speed,
                    location=route["name"]
                )
                
                print(f"📍 GPS Tracker: {route['name']} - {speed} km/h")
            
            time.sleep(5)
    
    def simulate_traffic_camera(self):
        """Simulate traffic camera detections"""
        cameras = [
            {"name": "Camera_BKC", "location": "Bandra-Kurla Complex"},
            {"name": "Camera_Andheri", "location": "Andheri Junction"},
            {"name": "Camera_Powai", "location": "Powai Circle"}
        ]
        
        while self.running:
            for camera in cameras:
                vehicle_count = random.randint(5, 25)
                
                for i in range(vehicle_count):
                    self.db.log_vehicle(
                        vehicle_id=f"CAM_{camera['name']}_{int(time.time())}_{i}",
                        vehicle_type="camera_detected",
                        speed=random.randint(10, 50),
                        location=camera["location"]
                    )
                
                print(f"📹 {camera['name']}: Detected {vehicle_count} vehicles")
            
            time.sleep(8)
    
    def simulate_speed_radar(self):
        """Simulate speed radar sensors"""
        radars = [
            {"name": "Radar_WEH", "location": "Western Express Highway"},
            {"name": "Radar_EEH", "location": "Eastern Express Highway"},
            {"name": "Radar_SV", "location": "SV Road"}
        ]
        
        while self.running:
            for radar in radars:
                speed = random.randint(20, 80)
                
                self.db.log_vehicle(
                    vehicle_id=f"RADAR_{radar['name']}_{int(time.time())}",
                    vehicle_type="radar_detected",
                    speed=speed,
                    location=radar["location"]
                )
                
                # Check violations
                if speed > 60:
                    self.db.log_speed_violation(
                        vehicle_id=f"RADAR_{radar['name']}_{int(time.time())}",
                        speed=speed,
                        speed_limit=60,
                        location=radar["location"]
                    )
                    print(f"🚨 VIOLATION: {radar['name']} - {speed} km/h")
                else:
                    print(f"⚡ {radar['name']}: {speed} km/h")
            
            time.sleep(3)
    
    def simulate_iot_sensors(self):
        """Simulate IoT traffic sensors"""
        iot_points = [
            {"name": "IoT_Dadar", "location": "Dadar TT Circle"},
            {"name": "IoT_Bandra", "location": "Bandra Station"},
            {"name": "IoT_Andheri", "location": "Andheri Metro"}
        ]
        
        while self.running:
            for iot in iot_points:
                vehicle_count = random.randint(10, 50)
                avg_speed = random.randint(15, 45)
                density = min(vehicle_count / 50.0, 1.0)
                
                self.db.log_traffic_stats(
                    total_vehicles=vehicle_count,
                    avg_speed=avg_speed,
                    traffic_density=density,
                    light_state="RED" if density > 0.7 else "GREEN",
                    violations=random.randint(0, 3)
                )
                
                print(f"🌐 {iot['name']}: {vehicle_count} vehicles, {avg_speed} km/h")
            
            time.sleep(10)
    
    def start_demo_sensors(self):
        """Start all demo sensors"""
        print("🛰️ Starting Demo Sensors (Simulated Real Data)...")
        
        self.running = True
        
        # Start sensor threads
        sensors = [
            threading.Thread(target=self.simulate_gps_tracker, daemon=True),
            threading.Thread(target=self.simulate_traffic_camera, daemon=True),
            threading.Thread(target=self.simulate_speed_radar, daemon=True),
            threading.Thread(target=self.simulate_iot_sensors, daemon=True)
        ]
        
        for sensor in sensors:
            sensor.start()
            time.sleep(0.5)
        
        return sensors
    
    def run(self):
        """Run demo sensors system"""
        print("🎮 DEMO SENSORS SYSTEM")
        print("=" * 40)
        print("✅ GPS Tracker Simulation")
        print("✅ Traffic Camera Simulation")
        print("✅ Speed Radar Simulation")
        print("✅ IoT Sensors Simulation")
        print("📊 Dashboard: http://localhost:5000")
        print()
        
        os.makedirs('data', exist_ok=True)
        os.makedirs('database', exist_ok=True)
        
        # Start demo sensors
        self.start_demo_sensors()
        
        # Start dashboard
        try:
            from web.live_maps_dashboard import LiveMapsDashboard
            dashboard = LiveMapsDashboard()
            dashboard.run(debug=False, port=5000)
            
        except KeyboardInterrupt:
            print("\n🛑 Shutting down demo sensors...")
            self.running = False

def main():
    demo = DemoSensors()
    demo.run()

if __name__ == "__main__":
    main()