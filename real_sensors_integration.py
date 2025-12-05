#!/usr/bin/env python3
"""
Real Sensors & Data Integration for Mumbai Traffic
"""

import requests
import json
import time
import threading
import serial
import cv2
import sys
import os
sys.path.append('src')

class RealSensorsIntegration:
    def __init__(self):
        from database.traffic_db import TrafficDatabase
        self.db = TrafficDatabase()
        self.running = False
        
        # Real sensor configurations
        self.sensors = {
            'gps_tracker': {'port': 'COM3', 'enabled': False},
            'traffic_camera': {'url': 'http://192.168.1.100:8080/video', 'enabled': False},
            'speed_radar': {'port': 'COM4', 'enabled': False},
            'vehicle_counter': {'gpio_pin': 18, 'enabled': False}
        }
    
    def connect_gps_tracker(self):
        """Connect to real GPS tracker for vehicle positions"""
        try:
            # Connect to GPS device (Arduino/Raspberry Pi with GPS module)
            ser = serial.Serial(self.sensors['gps_tracker']['port'], 9600, timeout=1)
            
            while self.running:
                gps_data = ser.readline().decode('utf-8').strip()
                
                if gps_data.startswith('$GPGGA'):  # GPS fix data
                    parts = gps_data.split(',')
                    if len(parts) > 6 and parts[2] and parts[4]:
                        lat = float(parts[2][:2]) + float(parts[2][2:]) / 60
                        lng = float(parts[4][:3]) + float(parts[4][3:]) / 60
                        
                        # Log real GPS position
                        self.db.log_vehicle(
                            vehicle_id=f"GPS_{int(time.time())}",
                            vehicle_type="gps_tracked",
                            speed=self.calculate_speed_from_gps(lat, lng),
                            location=f"GPS:{lat},{lng}"
                        )
                        
                        print(f"📍 Real GPS: {lat:.6f}, {lng:.6f}")
                
                time.sleep(1)
                
        except Exception as e:
            print(f"❌ GPS connection failed: {e}")
            self.sensors['gps_tracker']['enabled'] = False
    
    def connect_traffic_camera(self):
        """Connect to real traffic camera feed"""
        try:
            cap = cv2.VideoCapture(self.sensors['traffic_camera']['url'])
            
            if not cap.isOpened():
                raise Exception("Camera not accessible")
            
            # Load vehicle detection model
            from src.vehicle_detector import VehicleDetector
            detector = VehicleDetector()
            
            while self.running:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Real vehicle detection from camera
                detections = detector.detect_vehicles(frame)
                
                # Log real detections
                for detection in detections:
                    self.db.log_vehicle(
                        vehicle_id=f"CAM_{detection['id']}",
                        vehicle_type="camera_detected",
                        speed=None,  # Speed calculated separately
                        location="Traffic_Camera_1"
                    )
                
                print(f"📹 Camera detected {len(detections)} vehicles")
                time.sleep(2)
            
            cap.release()
            
        except Exception as e:
            print(f"❌ Camera connection failed: {e}")
            self.sensors['traffic_camera']['enabled'] = False
    
    def connect_speed_radar(self):
        """Connect to real speed radar sensor"""
        try:
            # Connect to speed radar device
            ser = serial.Serial(self.sensors['speed_radar']['port'], 9600, timeout=1)
            
            while self.running:
                speed_data = ser.readline().decode('utf-8').strip()
                
                if speed_data.startswith('SPEED:'):
                    speed = float(speed_data.split(':')[1])
                    
                    # Log real speed detection
                    self.db.log_vehicle(
                        vehicle_id=f"RADAR_{int(time.time())}",
                        vehicle_type="radar_detected",
                        speed=speed,
                        location="Speed_Radar_1"
                    )
                    
                    # Check for violations
                    if speed > 60:
                        self.db.log_speed_violation(
                            vehicle_id=f"RADAR_{int(time.time())}",
                            speed=speed,
                            speed_limit=60,
                            location="Speed_Radar_1"
                        )
                    
                    print(f"⚡ Real speed detected: {speed} km/h")
                
                time.sleep(0.5)
                
        except Exception as e:
            print(f"❌ Speed radar connection failed: {e}")
            self.sensors['speed_radar']['enabled'] = False
    
    def connect_iot_sensors(self):
        """Connect to IoT traffic sensors"""
        try:
            # Connect to IoT platform (ThingSpeak, AWS IoT, etc.)
            iot_endpoints = [
                "https://api.thingspeak.com/channels/YOUR_CHANNEL/feeds.json?api_key=YOUR_KEY",
                "https://io.adafruit.com/api/v2/YOUR_USERNAME/feeds/traffic/data"
            ]
            
            while self.running:
                for endpoint in iot_endpoints:
                    try:
                        response = requests.get(endpoint, timeout=10)
                        
                        if response.status_code == 200:
                            data = response.json()
                            
                            # Parse IoT sensor data
                            if 'feeds' in data:
                                for feed in data['feeds'][-5:]:  # Last 5 readings
                                    vehicle_count = int(feed.get('field1', 0))
                                    avg_speed = float(feed.get('field2', 0))
                                    
                                    # Log IoT sensor data
                                    self.db.log_traffic_stats(
                                        total_vehicles=vehicle_count,
                                        avg_speed=avg_speed,
                                        traffic_density=min(vehicle_count / 50.0, 1.0),
                                        light_state="RED" if vehicle_count > 30 else "GREEN",
                                        violations=0
                                    )
                                    
                                    print(f"🌐 IoT Sensor: {vehicle_count} vehicles, {avg_speed} km/h")
                    
                    except Exception as e:
                        print(f"IoT endpoint error: {e}")
                
                time.sleep(30)  # Update every 30 seconds
                
        except Exception as e:
            print(f"❌ IoT connection failed: {e}")
    
    def connect_government_apis(self):
        """Connect to government traffic APIs"""
        try:
            # Mumbai Traffic Police API (if available)
            gov_apis = [
                "https://traffic.mumbaipolice.gov.in/api/live-traffic",
                "https://data.gov.in/api/datastore/resource.json?resource_id=TRAFFIC_ID"
            ]
            
            while self.running:
                for api_url in gov_apis:
                    try:
                        headers = {
                            'User-Agent': 'Mumbai Traffic Monitor',
                            'Authorization': 'Bearer YOUR_GOV_API_KEY'
                        }
                        
                        response = requests.get(api_url, headers=headers, timeout=15)
                        
                        if response.status_code == 200:
                            traffic_data = response.json()
                            
                            # Process government traffic data
                            if 'records' in traffic_data:
                                for record in traffic_data['records']:
                                    location = record.get('location', 'Unknown')
                                    congestion = record.get('congestion_level', 0)
                                    incidents = record.get('incidents', [])
                                    
                                    # Log government data
                                    self.db.log_traffic_stats(
                                        total_vehicles=int(congestion * 10),
                                        avg_speed=max(10, 60 - congestion),
                                        traffic_density=congestion / 100.0,
                                        light_state="RED" if congestion > 70 else "GREEN",
                                        violations=len(incidents)
                                    )
                                    
                                    print(f"🏛️ Gov API: {location} - {congestion}% congestion")
                    
                    except Exception as e:
                        print(f"Government API error: {e}")
                
                time.sleep(60)  # Update every minute
                
        except Exception as e:
            print(f"❌ Government API connection failed: {e}")
    
    def calculate_speed_from_gps(self, lat, lng):
        """Calculate speed from GPS coordinates"""
        # Store previous position for speed calculation
        if not hasattr(self, 'prev_gps'):
            self.prev_gps = {'lat': lat, 'lng': lng, 'time': time.time()}
            return 0
        
        # Calculate distance and time difference
        import math
        
        prev_lat, prev_lng, prev_time = self.prev_gps['lat'], self.prev_gps['lng'], self.prev_gps['time']
        current_time = time.time()
        
        # Haversine formula for distance
        R = 6371  # Earth's radius in km
        dlat = math.radians(lat - prev_lat)
        dlng = math.radians(lng - prev_lng)
        
        a = (math.sin(dlat/2) * math.sin(dlat/2) + 
             math.cos(math.radians(prev_lat)) * math.cos(math.radians(lat)) * 
             math.sin(dlng/2) * math.sin(dlng/2))
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        distance = R * c  # Distance in km
        
        time_diff = (current_time - prev_time) / 3600  # Time in hours
        speed = distance / time_diff if time_diff > 0 else 0
        
        # Update previous position
        self.prev_gps = {'lat': lat, 'lng': lng, 'time': current_time}
        
        return min(speed, 120)  # Cap at reasonable speed
    
    def start_all_sensors(self):
        """Start all available sensors"""
        print("🛰️ Starting Real Sensors Integration...")
        
        self.running = True
        threads = []
        
        # Try to connect each sensor
        sensor_functions = [
            self.connect_gps_tracker,
            self.connect_traffic_camera,
            self.connect_speed_radar,
            self.connect_iot_sensors,
            self.connect_government_apis
        ]
        
        for func in sensor_functions:
            thread = threading.Thread(target=func, daemon=True)
            thread.start()
            threads.append(thread)
            time.sleep(1)  # Stagger connections
        
        return threads
    
    def run(self):
        """Run real sensors system"""
        print("🛰️ REAL SENSORS & DATA INTEGRATION")
        print("=" * 50)
        print("🔌 Connecting to real sensors...")
        print("📡 GPS Trackers")
        print("📹 Traffic Cameras") 
        print("⚡ Speed Radars")
        print("🌐 IoT Sensors")
        print("🏛️ Government APIs")
        print()
        
        os.makedirs('data', exist_ok=True)
        os.makedirs('database', exist_ok=True)
        
        # Start all sensors
        threads = self.start_all_sensors()
        
        # Start dashboard
        try:
            from web.live_maps_dashboard import LiveMapsDashboard
            dashboard = LiveMapsDashboard()
            
            print("📊 Dashboard with REAL sensor data: http://localhost:5000")
            dashboard.run(debug=False, port=5000)
            
        except KeyboardInterrupt:
            print("\n🛑 Shutting down sensors...")
            self.running = False

def main():
    sensors = RealSensorsIntegration()
    sensors.run()

if __name__ == "__main__":
    main()