import cv2
import easyocr
import numpy as np
import re
from collections import defaultdict

class LicensePlateDetector:
    def __init__(self):
        try:
            self.reader = easyocr.Reader(['en'])
            self.ocr_enabled = True
        except:
            print("Warning: EasyOCR not available. License plate detection disabled.")
            self.ocr_enabled = False
        
        self.detected_plates = defaultdict(list)
        self.plate_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_russian_plate_number.xml')
        
    def detect_license_plate(self, frame, vehicle_bbox):
        """Detect and read license plate from vehicle region"""
        if not self.ocr_enabled:
            return None
        
        x, y, w, h = vehicle_bbox
        
        # Extract vehicle region
        vehicle_roi = frame[y:y+h, x:x+w]
        
        # Preprocess for better OCR
        gray = cv2.cvtColor(vehicle_roi, cv2.COLOR_BGR2GRAY)
        
        # Try to detect plate region using Haar cascade
        plates = self.plate_cascade.detectMultiScale(gray, 1.1, 4)
        
        best_plate = None
        best_confidence = 0
        
        if len(plates) > 0:
            # Use detected plate region
            for (px, py, pw, ph) in plates:
                plate_roi = gray[py:py+ph, px:px+pw]
                plate_text = self._extract_text(plate_roi)
                if plate_text and self._validate_plate(plate_text):
                    return {
                        'text': plate_text,
                        'bbox': (x+px, y+py, pw, ph),
                        'confidence': 0.8
                    }
        else:
            # Use entire vehicle region
            plate_text = self._extract_text(gray)
            if plate_text and self._validate_plate(plate_text):
                return {
                    'text': plate_text,
                    'bbox': vehicle_bbox,
                    'confidence': 0.6
                }
        
        return None
    
    def _extract_text(self, image):
        """Extract text using OCR"""
        try:
            results = self.reader.readtext(image)
            
            for (bbox, text, confidence) in results:
                if confidence > 0.5:
                    # Clean text
                    text = re.sub(r'[^A-Z0-9]', '', text.upper())
                    if len(text) >= 4:
                        return text
        except:
            pass
        
        return None
    
    def _validate_plate(self, text):
        """Validate if text looks like a license plate"""
        if not text or len(text) < 4:
            return False
        
        # Common license plate patterns
        patterns = [
            r'^[A-Z]{2}[0-9]{2}[A-Z]{2}[0-9]{4}$',  # Indian format
            r'^[A-Z]{3}[0-9]{3,4}$',                # Simple format
            r'^[0-9]{2}[A-Z]{2}[0-9]{4}$',          # Number-letter format
        ]
        
        for pattern in patterns:
            if re.match(pattern, text):
                return True
        
        # Basic validation: mix of letters and numbers
        has_letter = any(c.isalpha() for c in text)
        has_number = any(c.isdigit() for c in text)
        
        return has_letter and has_number
    
    def track_vehicle_plates(self, vehicle_id, plate_info):
        """Track license plates for vehicles"""
        if plate_info:
            self.detected_plates[vehicle_id].append(plate_info)
            
            # Keep only recent detections
            if len(self.detected_plates[vehicle_id]) > 5:
                self.detected_plates[vehicle_id].pop(0)
    
    def get_best_plate(self, vehicle_id):
        """Get most confident plate reading for a vehicle"""
        if vehicle_id not in self.detected_plates:
            return None
        
        plates = self.detected_plates[vehicle_id]
        if not plates:
            return None
        
        # Return most confident detection
        return max(plates, key=lambda x: x['confidence'])
    
    def draw_plate_info(self, frame, detections):
        """Draw license plate information on frame"""
        for detection in detections:
            vehicle_id = detection['id']
            best_plate = self.get_best_plate(vehicle_id)
            
            if best_plate:
                x, y, w, h = detection['bbox']
                
                # Draw plate text
                cv2.putText(frame, best_plate['text'], (x, y - 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
                
                # Draw plate bounding box if available
                if 'bbox' in best_plate and best_plate['bbox'] != detection['bbox']:
                    px, py, pw, ph = best_plate['bbox']
                    cv2.rectangle(frame, (px, py), (px + pw, py + ph), (255, 255, 0), 2)
        
        return frame
    
    def get_all_detected_plates(self):
        """Get all detected license plates"""
        all_plates = []
        for vehicle_id, plates in self.detected_plates.items():
            if plates:
                best_plate = max(plates, key=lambda x: x['confidence'])
                all_plates.append({
                    'vehicle_id': vehicle_id,
                    'plate': best_plate['text'],
                    'confidence': best_plate['confidence']
                })
        
        return all_plates