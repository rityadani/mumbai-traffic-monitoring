import cv2
import numpy as np
from ultralytics import YOLO
from collections import defaultdict

class VehicleDetector:
    def __init__(self, model_path="yolov8n.pt", confidence=0.5):
        self.model = YOLO(model_path)
        self.confidence = confidence
        self.vehicle_classes = [2, 3, 5, 7]  # car, motorcycle, bus, truck
        self.track_history = defaultdict(lambda: [])
        
    def detect_vehicles(self, frame):
        results = self.model.track(frame, persist=True, conf=self.confidence)
        
        detections = []
        if results[0].boxes is not None:
            boxes = results[0].boxes.xywh.cpu()
            track_ids = results[0].boxes.id.int().cpu().tolist() if results[0].boxes.id is not None else []
            confidences = results[0].boxes.conf.float().cpu().tolist()
            classes = results[0].boxes.cls.int().cpu().tolist()
            
            for box, track_id, conf, cls in zip(boxes, track_ids, confidences, classes):
                if cls in self.vehicle_classes:
                    x, y, w, h = box
                    detections.append({
                        'id': track_id,
                        'bbox': (int(x-w/2), int(y-h/2), int(w), int(h)),
                        'confidence': conf,
                        'class': cls,
                        'center': (int(x), int(y))
                    })
                    
                    # Store track history
                    self.track_history[track_id].append((int(x), int(y)))
                    if len(self.track_history[track_id]) > 30:
                        self.track_history[track_id].pop(0)
        
        return detections
    
    def draw_detections(self, frame, detections):
        for detection in detections:
            x, y, w, h = detection['bbox']
            track_id = detection['id']
            
            # Draw bounding box
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            # Draw track ID
            cv2.putText(frame, f"ID: {track_id}", (x, y - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Draw track history
            track = self.track_history[track_id]
            points = np.hstack(track).astype(np.int32).reshape((-1, 1, 2))
            cv2.polylines(frame, [points], isClosed=False, color=(230, 230, 230), thickness=2)
        
        return frame