#!/usr/bin/env python3
"""
Test demo without camera - simulates traffic monitoring
"""

import cv2
import numpy as np
import time
import random

class TrafficSimulator:
    def __init__(self):
        self.vehicle_count = 0
        self.total_vehicles = 0
        self.light_state = "RED"
        self.light_timer = time.time()
        self.vehicles = []
        
    def create_test_frame(self, width=800, height=600):
        """Create a test frame with simulated road"""
        frame = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Draw road
        cv2.rectangle(frame, (0, height//3), (width, 2*height//3), (50, 50, 50), -1)
        
        # Draw lane lines
        for i in range(0, width, 40):
            cv2.rectangle(frame, (i, height//2-2), (i+20, height//2+2), (255, 255, 255), -1)
        
        return frame
    
    def simulate_vehicles(self, frame):
        """Simulate moving vehicles"""
        # Randomly add new vehicles
        if random.random() < 0.1:  # 10% chance each frame
            self.vehicles.append({
                'x': 0,
                'y': random.randint(frame.shape[0]//3 + 20, 2*frame.shape[0]//3 - 40),
                'speed': random.randint(2, 6)
            })
        
        # Move and draw vehicles
        active_vehicles = []
        for vehicle in self.vehicles:
            vehicle['x'] += vehicle['speed']
            
            if vehicle['x'] < frame.shape[1]:  # Still on screen
                # Draw vehicle
                cv2.rectangle(frame, 
                            (vehicle['x'], vehicle['y']), 
                            (vehicle['x'] + 40, vehicle['y'] + 20), 
                            (0, 100, 255), -1)
                active_vehicles.append(vehicle)
                
                # Count if crossing middle line
                if vehicle['x'] == frame.shape[1]//2:
                    self.total_vehicles += 1
        
        self.vehicles = active_vehicles
        return len(self.vehicles)
    
    def update_traffic_light(self, vehicle_count):
        """Update traffic light based on vehicles"""
        elapsed = time.time() - self.light_timer
        
        if self.light_state == "RED" and elapsed > 3:
            self.light_state = "GREEN"
            self.light_timer = time.time()
        elif self.light_state == "GREEN" and elapsed > (5 + vehicle_count):
            self.light_state = "RED"
            self.light_timer = time.time()
    
    def draw_ui(self, frame, vehicle_count):
        """Draw monitoring interface"""
        # Traffic light
        color = (0, 0, 255) if self.light_state == "RED" else (0, 255, 0)
        cv2.circle(frame, (50, 50), 25, color, -1)
        cv2.putText(frame, self.light_state, (10, 100), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Statistics
        cv2.putText(frame, f"Current: {vehicle_count}", (10, 130), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        cv2.putText(frame, f"Total: {self.total_vehicles}", (10, 150), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        # Counting line
        h, w = frame.shape[:2]
        cv2.line(frame, (w//2, h//3), (w//2, 2*h//3), (0, 255, 255), 2)
        cv2.putText(frame, "COUNT LINE", (w//2 + 10, h//2), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 255), 1)
        
        # Instructions
        cv2.putText(frame, "Traffic Simulation - Press 'q' to quit", 
                   (10, frame.shape[0] - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def run(self):
        """Run the simulation"""
        print("Traffic Monitoring Simulation")
        print("Watch vehicles move and get counted!")
        print("Press 'q' to quit")
        
        try:
            while True:
                # Create test frame
                frame = self.create_test_frame()
                
                # Simulate vehicles
                vehicle_count = self.simulate_vehicles(frame)
                
                # Update traffic light
                self.update_traffic_light(vehicle_count)
                
                # Draw UI
                frame = self.draw_ui(frame, vehicle_count)
                
                # Show frame
                cv2.imshow('Traffic Monitor Simulation', frame)
                
                # Handle input
                key = cv2.waitKey(100) & 0xFF  # 100ms delay for animation
                if key == ord('q'):
                    break
                    
        except KeyboardInterrupt:
            print("\nShutting down...")
        
        finally:
            cv2.destroyAllWindows()
            print(f"\nSimulation complete!")
            print(f"Total vehicles counted: {self.total_vehicles}")
            print(f"Final traffic light state: {self.light_state}")

def main():
    print("=" * 50)
    print("Smart Traffic Monitoring - Test Simulation")
    print("=" * 50)
    print("This simulates a traffic monitoring system.")
    print("You'll see vehicles moving and being counted.")
    print()
    
    simulator = TrafficSimulator()
    simulator.run()

if __name__ == "__main__":
    main()