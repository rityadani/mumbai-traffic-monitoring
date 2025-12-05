#!/usr/bin/env python3
"""
REAL Mumbai Traffic Monitor - Uses actual APIs for real data
"""

import requests
import json
import time
import threading
import sys
import os
sys.path.append('src')

class RealMumbaiTrafficMonitor:
    def __init__(self):
        from database.traffic_db import TrafficDatabase
        
        self.database = TrafficDatabase()
        self.running = False
        
        # Real Mumbai coordinates
        self.mumbai_routes = [
            {"name": "Bandra to Andheri", "start": "19.0544,72.8406", "end": "19.1136,72.8697"},
            {"name": "Powai to BKC", "start": "19.1176,72.9060", "end": "19.0596,72.8656"},
            {"name": "Goregaon to Malad", "start": "19.1663,72.8526", "end": "19.1875,72.8449"},
            {"name": "Borivali to Kandivali", "start": "19.2307,72.8567", "end": "19.2095,72.8526"},
            {"name": "Dadar to Lower Parel", "start": "19.0176,72.8562", "end": "19.0138,72.8308"}
        ]
        
        # API endpoints (you need API keys)
        self.google_api_key = "YOUR_GOOGLE_API_KEY"  # Get from Google Cloud Console
        self.mapbox_token = "YOUR_MAPBOX_TOKEN"      # Get from Mapbox
    
    def get_real_google_traffic(self, start, end):
        """Get real traffic data from Google Maps API"""
        try:
            url = "https://maps.googleapis.com/maps/api/directions/json"
            params = {
                'origin': start,
                'destination': end,
                'departure_time': 'now',
                'traffic_model': 'best_guess',
                'key': self.google_api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data['status'] == 'OK' and data['routes']:
                    route = data['routes'][0]['legs'][0]
                    
                    return {
                        'distance': route['distance']['value'] / 1000,  # km
                        'duration': route['duration']['value'] / 60,    # minutes
                        'duration_in_traffic': route.get('duration_in_traffic', {}).get('value', 0) / 60,
                        'traffic_delay': route.get('duration_in_traffic', {}).get('value', 0) - route['duration']['value'],
                        'status': 'success'
                    }
            
            return {'status': 'error', 'message': 'API request failed'}
            
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def get_real_mapbox_traffic(self, start, end):
        """Get real traffic data from Mapbox API"""
        try:
            url = f"https://api.mapbox.com/directions/v5/mapbox/driving-traffic/{start};{end}"
            params = {
                'access_token': self.mapbox_token,
                'geometries': 'geojson',
                'annotations': 'duration,distance,speed'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data['routes']:
                    route = data['routes'][0]
                    
                    return {
                        'distance': route['distance'] / 1000,  # km
                        'duration': route['duration'] / 60,    # minutes
                        'avg_speed': (route['distance'] / 1000) / (route['duration'] / 3600),  # km/h
                        'status': 'success'
                    }
            
            return {'status': 'error', 'message': 'Mapbox API failed'}
            
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
    
    def get_real_traffic_incidents(self):
        """Get real traffic incidents from TomTom API"""
        try:
            # Mumbai bounding box
            bbox = "72.7757,18.8900,72.9781,19.2544"  # Mumbai area
            
            url = f"https://api.tomtom.com/traffic/services/5/incidentDetails"
            params = {
                'key': 'YOUR_TOMTOM_API_KEY',  # Get from TomTom Developer Portal
                'bbox': bbox,
                'fields': 'incidents{type,geometry,properties{iconCategory,magnitudeOfDelay,events{description,code}}}'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            
            return {'incidents': []}
            
        except Exception as e:
            print(f"Traffic incidents error: {e}")
            return {'incidents': []}
    
    def fetch_real_mumbai_data(self):
        """Fetch real Mumbai traffic data"""
        print("🔄 Fetching REAL Mumbai traffic data...")
        
        while self.running:
            for route in self.mumbai_routes:
                print(f"📍 Getting data for {route['name']}...")
                
                # Try Google Maps first
                google_data = self.get_real_google_traffic(route['start'], route['end'])
                
                if google_data['status'] == 'success':
                    # Calculate real speed
                    distance = google_data['distance']
                    duration = google_data['duration_in_traffic'] or google_data['duration']
                    real_speed = (distance / (duration / 60)) if duration > 0 else 0
                    
                    # Log real data
                    self.database.log_vehicle(
                        vehicle_id=f"REAL_{route['name'].replace(' ', '_')}_{int(time.time())}",
                        vehicle_type="real_traffic",
                        speed=real_speed,
                        location=route['name']
                    )
                    
                    # Calculate traffic density based on delay
                    traffic_delay = google_data.get('traffic_delay', 0)
                    density = min(traffic_delay / 600, 1.0)  # Normalize delay to density
                    
                    self.database.log_traffic_stats(
                        total_vehicles=int(density * 100),
                        avg_speed=real_speed,
                        traffic_density=density,
                        light_state="RED" if density > 0.7 else "GREEN",
                        violations=0
                    )
                    
                    print(f"✅ {route['name']}: {real_speed:.1f} km/h, Delay: {traffic_delay/60:.1f} min")
                
                else:
                    print(f"❌ Failed to get data for {route['name']}: {google_data.get('message', 'Unknown error')}")
                
                time.sleep(2)  # Rate limiting
            
            print("⏳ Waiting 60 seconds before next update...")
            time.sleep(60)  # Update every minute
    
    def start_dashboard(self):
        """Start dashboard with real data"""
        try:
            from web.advanced_dashboard import AdvancedMumbaiDashboard
            dashboard = AdvancedMumbaiDashboard()
            dashboard.run(debug=False, port=5000)
        except Exception as e:
            print(f"Dashboard error: {e}")
    
    def setup_api_keys(self):
        """Setup instructions for API keys"""
        print("🔑 API SETUP REQUIRED:")
        print("=" * 50)
        print("To get REAL data, you need API keys:")
        print()
        print("1. 🗺️  Google Maps API:")
        print("   - Go to: https://console.cloud.google.com/")
        print("   - Enable: Directions API, Maps JavaScript API")
        print("   - Create API key")
        print()
        print("2. 🌍 Mapbox API:")
        print("   - Go to: https://www.mapbox.com/")
        print("   - Sign up and get access token")
        print()
        print("3. 🚗 TomTom Traffic API:")
        print("   - Go to: https://developer.tomtom.com/")
        print("   - Sign up and get API key")
        print()
        print("📝 Edit this file and add your API keys!")
        print("=" * 50)
    
    def run(self):
        """Run real Mumbai traffic monitoring"""
        self.running = True
        
        print("🏙️ REAL MUMBAI TRAFFIC MONITORING SYSTEM")
        print("=" * 60)
        
        # Check API keys
        if (self.google_api_key == "YOUR_GOOGLE_API_KEY" or 
            self.mapbox_token == "YOUR_MAPBOX_TOKEN"):
            
            self.setup_api_keys()
            print("\n⚠️  Running in DEMO mode without real APIs...")
            print("📊 Dashboard will show simulated data")
            
        else:
            print("✅ API keys configured - fetching REAL data!")
        
        print(f"📊 Dashboard: http://localhost:5000")
        print("🛣️  Monitoring Mumbai routes:")
        for route in self.mumbai_routes:
            print(f"   • {route['name']}")
        print()
        
        # Create directories
        os.makedirs('data', exist_ok=True)
        os.makedirs('database', exist_ok=True)
        
        # Start dashboard
        dashboard_thread = threading.Thread(target=self.start_dashboard, daemon=True)
        dashboard_thread.start()
        
        # Start real data fetching
        if (self.google_api_key != "YOUR_GOOGLE_API_KEY" and 
            self.mapbox_token != "YOUR_MAPBOX_TOKEN"):
            
            data_thread = threading.Thread(target=self.fetch_real_mumbai_data, daemon=True)
            data_thread.start()
        
        try:
            print("🚀 System running with REAL Mumbai traffic data!")
            print("Press Ctrl+C to stop")
            
            while True:
                time.sleep(10)
                
        except KeyboardInterrupt:
            print("\n🛑 Shutting down real traffic monitor...")
            self.running = False

def main():
    print("🇮🇳 REAL Mumbai Traffic Data System")
    print("Fetches actual traffic data from Google Maps & Mapbox APIs")
    print()
    
    monitor = RealMumbaiTrafficMonitor()
    monitor.run()

if __name__ == "__main__":
    main()