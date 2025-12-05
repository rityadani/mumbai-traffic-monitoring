import cv2
import numpy as np
import time
from collections import defaultdict

class SpeedDetector:
    def __init__(self, pixels_per_meter=50, fps=30):
        self.pixels_per_meter = pixels_per_meter
        self.fps = fps
        self.vehicle_positions = defaultdict(list)
        self.vehicle_speeds = {}
        self.speed_violations = []
        self.speed_limit = 60  # km/h
        
    def calculate_speed(self, vehicle_id, current_position, timestamp):
        """Calculate vehicle speed based on position history"""
        if vehicle_id not in self.vehicle_positions:
            self.vehicle_positions[vehicle_id] = []
        
        self.vehicle_positions[vehicle_id].append({
            'position': current_position,
            'timestamp': timestamp
        })
        
        # Keep only last 10 positions for calculation
        if len(self.vehicle_positions[vehicle_id]) > 10:
            self.vehicle_positions[vehicle_id].pop(0)
        
        positions = self.vehicle_positions[vehicle_id]
        if len(positions) < 2:
            return 0
        
        # Calculate speed using last two positions
        pos1 = positions[-2]
        pos2 = positions[-1]
        
        # Distance in pixels
        pixel_distance = np.sqrt(
            (pos2['position'][0] - pos1['position'][0])**2 + 
            (pos2['position'][1] - pos1['position'][1])**2
        )
        
        # Time difference
        time_diff = pos2['timestamp'] - pos1['timestamp']
        if time_diff == 0:
            return 0
        
        # Convert to real-world units
        distance_meters = pixel_distance / self.pixels_per_meter
        speed_mps = distance_meters / time_diff
        speed_kmh = speed_mps * 3.6
        
        self.vehicle_speeds[vehicle_id] = speed_kmh
        
        # Check for speed violations
        if speed_kmh > self.speed_limit:
            self.speed_violations.append({
                'vehicle_id': vehicle_id,
                'speed': speed_kmh,
                'timestamp': timestamp,
                'position': current_position
            })
        
        return speed_kmh
    
    def draw_speed_info(self, frame, detections):
        """Draw speed information on frame"""
        for detection in detections:
            vehicle_id = detection['id']
            x, y, w, h = detection['bbox']
            
            if vehicle_id in self.vehicle_speeds:
                speed = self.vehicle_speeds[vehicle_id]
                color = (0, 0, 255) if speed > self.speed_limit else (0, 255, 0)
                
                cv2.putText(frame, f"{speed:.1f} km/h", (x, y - 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                
                if speed > self.speed_limit:
                    cv2.putText(frame, "SPEEDING!", (x, y - 50),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
        # Draw speed limit
        cv2.putText(frame, f"Speed Limit: {self.speed_limit} km/h", (10, 240),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
        
        return frame
    
    def get_speed_statistics(self):
        """Get speed-related statistics"""
        if not self.vehicle_speeds:
            return {}
        
        speeds = list(self.vehicle_speeds.values())
        return {
            'avg_speed': np.mean(speeds),
            'max_speed': np.max(speeds),
            'min_speed': np.min(speeds),
            'violations': len(self.speed_violations),
            'total_vehicles': len(self.vehicle_speeds)
        }