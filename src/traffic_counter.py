import cv2
import numpy as np
from collections import defaultdict

class TrafficCounter:
    def __init__(self, counting_lines=None):
        self.vehicle_counts = defaultdict(int)
        self.crossed_vehicles = set()
        self.counting_lines = counting_lines or []
        self.total_vehicles = 0
        
    def add_counting_line(self, start_point, end_point, direction="both"):
        self.counting_lines.append({
            'start': start_point,
            'end': end_point,
            'direction': direction
        })
    
    def count_vehicles(self, detections, frame_shape):
        if not self.counting_lines:
            # Default counting line in the middle of frame
            h, w = frame_shape[:2]
            self.add_counting_line((0, h//2), (w, h//2))
        
        for detection in detections:
            vehicle_id = detection['id']
            center_x, center_y = detection['center']
            
            for i, line in enumerate(self.counting_lines):
                if self._crossed_line(center_x, center_y, line, vehicle_id):
                    if f"{vehicle_id}_{i}" not in self.crossed_vehicles:
                        self.crossed_vehicles.add(f"{vehicle_id}_{i}")
                        self.vehicle_counts[f"line_{i}"] += 1
                        self.total_vehicles += 1
    
    def _crossed_line(self, x, y, line, vehicle_id):
        # Simple line crossing detection
        start_x, start_y = line['start']
        end_x, end_y = line['end']
        
        # Check if point is near the line (within 10 pixels)
        distance = abs((end_y - start_y) * x - (end_x - start_x) * y + end_x * start_y - end_y * start_x) / \
                  np.sqrt((end_y - start_y)**2 + (end_x - start_x)**2)
        
        return distance < 10
    
    def draw_counting_lines(self, frame):
        for i, line in enumerate(self.counting_lines):
            cv2.line(frame, line['start'], line['end'], (0, 0, 255), 3)
            
            # Display count near the line
            mid_x = (line['start'][0] + line['end'][0]) // 2
            mid_y = (line['start'][1] + line['end'][1]) // 2
            count = self.vehicle_counts[f"line_{i}"]
            cv2.putText(frame, f"Count: {count}", (mid_x, mid_y - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        return frame
    
    def get_statistics(self):
        return {
            'total_vehicles': self.total_vehicles,
            'line_counts': dict(self.vehicle_counts)
        }