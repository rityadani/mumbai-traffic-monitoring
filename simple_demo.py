#!/usr/bin/env python3
"""
Simple demo for Smart Traffic Monitoring System
Works with basic OpenCV and built-in libraries
"""

import cv2
import time
import os
from datetime import datetime

class SimpleTrafficMonitor:
    def __init__(self):
        self.vehicle_count = 0
        self.total_vehicles = 0
        self.light_state = "RED"
        self.light_timer = time.time()
        self.green_time = 30
        self.red_time = 5
        
    def detect_motion(self, frame, bg_subtractor):
        """Simple motion detection as vehicle proxy"""
        fg_mask = bg_subtractor.apply(frame)
        contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        vehicles = []
        for contour in contours:
            if cv2.contourArea(contour) > 500:  # Filter small movements
                x, y, w, h = cv2.boundingRect(contour)
                vehicles.append((x, y, w, h))
        
        return vehicles
    
    def update_traffic_light(self, vehicle_count):
        """Simple traffic light logic"""
        elapsed = time.time() - self.light_timer
        
        if self.light_state == "RED" and elapsed > self.red_time:
            self.light_state = "GREEN"
            self.light_timer = time.time()
        elif self.light_state == "GREEN":
            # Adaptive timing based on vehicles
            green_duration = self.green_time + (vehicle_count * 2)  # Extra time for more vehicles
            if elapsed > green_duration:
                self.light_state = "RED"
                self.light_timer = time.time()
    
    def draw_ui(self, frame, vehicles):
        """Draw interface elements"""
        # Traffic light
        color = (0, 0, 255) if self.light_state == "RED" else (0, 255, 0)
        cv2.circle(frame, (50, 50), 30, color, -1)
        cv2.putText(frame, self.light_state, (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Vehicle count
        cv2.putText(frame, f"Vehicles: {len(vehicles)}", (10, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, f"Total: {self.total_vehicles}", (10, 180), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Draw vehicle boxes
        for x, y, w, h in vehicles:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        
        # Counting line
        h, w = frame.shape[:2]
        cv2.line(frame, (0, h//2), (w, h//2), (0, 0, 255), 2)
        cv2.putText(frame, "Counting Line", (w//2 - 50, h//2 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
        return frame
    
    def run(self):
        """Main monitoring loop"""
        print("Simple Traffic Monitor Starting...")
        print("Press 'q' to quit")
        
        cap = cv2.VideoCapture(0)  # Use webcam
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        # Background subtractor for motion detection
        bg_subtractor = cv2.createBackgroundSubtractorMOG2(detectShadows=True)
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Detect vehicles (using motion detection)
                vehicles = self.detect_motion(frame, bg_subtractor)
                
                # Count vehicles crossing the line
                current_count = len(vehicles)
                if current_count > self.vehicle_count:
                    self.total_vehicles += (current_count - self.vehicle_count)
                self.vehicle_count = current_count
                
                # Update traffic light
                self.update_traffic_light(current_count)
                
                # Draw UI
                frame = self.draw_ui(frame, vehicles)
                
                # Show frame
                cv2.imshow('Simple Traffic Monitor', frame)
                
                # Handle keys
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                
        except KeyboardInterrupt:
            print("\nShutting down...")
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            print(f"Session complete. Total vehicles detected: {self.total_vehicles}")

def main():
    print("=" * 40)
    print("Simple Traffic Monitor Demo")
    print("=" * 40)
    print("This uses basic motion detection.")
    print("Move objects in front of camera to simulate vehicles.")
    print()
    
    try:
        monitor = SimpleTrafficMonitor()
        monitor.run()
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure your camera is connected and working.")

if __name__ == "__main__":
    main()