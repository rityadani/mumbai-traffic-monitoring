#!/usr/bin/env python3
"""
Camera Dashboard - Shows live camera feed with traffic detection
"""

import cv2
import numpy as np
import time
import threading
import sys
import os
sys.path.append('src')

class CameraDashboard:
    def __init__(self):
        from database.traffic_db import TrafficDatabase
        self.db = TrafficDatabase()
        self.running = False
        self.current_frame = None
        self.detections = []
        
        # Initialize background subtractor for motion detection
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(detectShadows=True)
        
    def process_camera_feed(self):
        """Process live camera feed"""
        print("📹 Starting camera feed...")
        
        # Try to connect to camera
        cap = cv2.VideoCapture(0)  # Default camera
        
        if not cap.isOpened():
            print("❌ Camera not found, using simulation")
            self.simulate_camera_feed()
            return
        
        print("✅ Camera connected")
        
        while self.running:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Detect vehicles using motion detection
            vehicles = self.detect_vehicles_in_frame(frame)
            
            # Draw detection boxes and info
            frame = self.draw_detections(frame, vehicles)
            
            # Store current frame for dashboard
            self.current_frame = frame.copy()
            self.detections = vehicles
            
            # Log detections to database
            if vehicles:
                self.log_camera_detections(vehicles)
            
            # Display frame
            cv2.imshow('Mumbai Traffic Camera Feed', frame)
            
            # Break on 'q' key
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            
            time.sleep(0.1)  # 10 FPS
        
        cap.release()
        cv2.destroyAllWindows()
    
    def simulate_camera_feed(self):
        """Simulate camera feed with moving objects"""
        print("🎮 Simulating camera feed...")
        
        while self.running:
            # Create simulated traffic scene
            frame = self.create_traffic_scene()
            
            # Simulate vehicle detections
            vehicles = self.simulate_vehicle_detections(frame)
            
            # Draw detections
            frame = self.draw_detections(frame, vehicles)
            
            # Store for dashboard
            self.current_frame = frame.copy()
            self.detections = vehicles
            
            # Log to database
            if vehicles:
                self.log_camera_detections(vehicles)
            
            # Display frame
            cv2.imshow('Mumbai Traffic Camera Simulation', frame)
            
            if cv2.waitKey(100) & 0xFF == ord('q'):
                break
            
            time.sleep(0.1)
    
    def create_traffic_scene(self):
        """Create simulated traffic scene"""
        # Create road background
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Draw road
        cv2.rectangle(frame, (0, 160), (640, 320), (50, 50, 50), -1)
        
        # Draw lane markings
        for i in range(0, 640, 40):
            cv2.rectangle(frame, (i, 235), (i+20, 245), (255, 255, 255), -1)
        
        # Add some buildings/background
        cv2.rectangle(frame, (0, 0), (640, 160), (100, 100, 100), -1)
        cv2.rectangle(frame, (0, 320), (640, 480), (80, 80, 80), -1)
        
        return frame
    
    def simulate_vehicle_detections(self, frame):
        """Simulate moving vehicles on the road"""
        import random
        
        vehicles = []
        num_vehicles = random.randint(2, 8)
        
        for i in range(num_vehicles):
            # Random vehicle position on road
            x = random.randint(50, 590)
            y = random.randint(170, 300)
            w = random.randint(40, 80)
            h = random.randint(20, 40)
            
            # Random vehicle color
            colors = [(0, 100, 255), (255, 100, 0), (0, 255, 100), (255, 255, 0)]
            color = random.choice(colors)
            
            # Draw vehicle
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, -1)
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 255, 255), 2)
            
            # Calculate speed (simulated)
            speed = random.randint(15, 70)
            
            vehicles.append({
                'bbox': (x, y, w, h),
                'speed': speed,
                'id': f"V{i}",
                'type': random.choice(['car', 'truck', 'motorcycle'])
            })
        
        return vehicles
    
    def detect_vehicles_in_frame(self, frame):
        """Detect vehicles using motion detection"""
        # Apply background subtraction
        fg_mask = self.bg_subtractor.apply(frame)
        
        # Find contours
        contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        vehicles = []
        for i, contour in enumerate(contours):
            area = cv2.contourArea(contour)
            
            # Filter by size (vehicle-like objects)
            if 500 < area < 10000:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Estimate speed (simplified)
                speed = min(60, max(10, area / 100))
                
                vehicles.append({
                    'bbox': (x, y, w, h),
                    'speed': speed,
                    'id': f"R{i}",
                    'type': 'detected'
                })
        
        return vehicles
    
    def draw_detections(self, frame, vehicles):
        """Draw vehicle detections on frame"""
        # Draw counting line
        h, w = frame.shape[:2]
        cv2.line(frame, (0, h//2), (w, h//2), (0, 255, 255), 3)
        cv2.putText(frame, "COUNTING LINE", (w//2 - 80, h//2 - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Draw vehicle detections
        for vehicle in vehicles:
            x, y, w, h = vehicle['bbox']
            speed = vehicle['speed']
            
            # Color based on speed
            if speed > 60:
                color = (0, 0, 255)  # Red for speeding
                status = "SPEEDING!"
            elif speed > 40:
                color = (0, 165, 255)  # Orange for moderate
                status = "MODERATE"
            else:
                color = (0, 255, 0)  # Green for slow
                status = "SLOW"
            
            # Draw bounding box
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            
            # Draw vehicle info
            cv2.putText(frame, f"ID: {vehicle['id']}", (x, y - 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            cv2.putText(frame, f"{speed:.0f} km/h", (x, y - 15), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            cv2.putText(frame, status, (x, y - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
        
        # Draw statistics
        cv2.rectangle(frame, (10, 10), (300, 100), (0, 0, 0), -1)
        cv2.putText(frame, f"Vehicles Detected: {len(vehicles)}", (15, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        if vehicles:
            avg_speed = sum(v['speed'] for v in vehicles) / len(vehicles)
            violations = sum(1 for v in vehicles if v['speed'] > 60)
            
            cv2.putText(frame, f"Avg Speed: {avg_speed:.1f} km/h", (15, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, f"Violations: {violations}", (15, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Add timestamp
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(frame, timestamp, (frame.shape[1] - 200, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def log_camera_detections(self, vehicles):
        """Log camera detections to database"""
        for vehicle in vehicles:
            self.db.log_vehicle(
                vehicle_id=f"CAM_{vehicle['id']}_{int(time.time())}",
                vehicle_type=vehicle['type'],
                speed=vehicle['speed'],
                location="Camera_Feed_1"
            )
            
            # Log speed violations
            if vehicle['speed'] > 60:
                self.db.log_speed_violation(
                    vehicle_id=f"CAM_{vehicle['id']}_{int(time.time())}",
                    speed=vehicle['speed'],
                    speed_limit=60,
                    location="Camera_Feed_1"
                )
    
    def start_dashboard_with_camera(self):
        """Start dashboard with camera feed"""
        try:
            from web.live_maps_dashboard import LiveMapsDashboard
            dashboard = LiveMapsDashboard()
            dashboard.run(debug=False, port=5000)
        except Exception as e:
            print(f"Dashboard error: {e}")
    
    def run(self):
        """Run camera dashboard system"""
        print("📹 MUMBAI TRAFFIC CAMERA DASHBOARD")
        print("=" * 50)
        print("✅ Live camera feed with vehicle detection")
        print("✅ Real-time speed monitoring")
        print("✅ Speed violation alerts")
        print("✅ Traffic counting and analytics")
        print("📊 Web Dashboard: http://localhost:5000")
        print("🎮 Controls: Press 'q' to quit camera feed")
        print()
        
        os.makedirs('data', exist_ok=True)
        os.makedirs('database', exist_ok=True)
        
        self.running = True
        
        # Start camera processing in separate thread
        camera_thread = threading.Thread(target=self.process_camera_feed, daemon=True)
        camera_thread.start()
        
        # Start web dashboard
        try:
            self.start_dashboard_with_camera()
        except KeyboardInterrupt:
            print("\n🛑 Shutting down camera dashboard...")
            self.running = False
            cv2.destroyAllWindows()

def main():
    camera_dashboard = CameraDashboard()
    camera_dashboard.run()

if __name__ == "__main__":
    main()