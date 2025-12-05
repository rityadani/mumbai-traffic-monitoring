import cv2
import yaml
import time
import threading
from datetime import datetime
from vehicle_detector import VehicleDetector
from traffic_counter import TrafficCounter
from traffic_light_controller import TrafficLightController, TrafficLightState
from analytics import TrafficAnalytics
from speed_detector import SpeedDetector
from license_plate_detector import LicensePlateDetector
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from database.traffic_db import TrafficDatabase

class AdvancedTrafficMonitor:
    def __init__(self, config_path="config/config.yaml"):
        self.load_config(config_path)
        
        # Initialize components
        self.detector = VehicleDetector(
            model_path=self.config['traffic_monitoring']['detection_model'],
            confidence=self.config['traffic_monitoring']['confidence_threshold']
        )
        self.counter = TrafficCounter()
        self.traffic_light = TrafficLightController(
            green_time=self.config['traffic_lights']['default_green_time'],
            red_time=self.config['traffic_lights']['default_red_time']
        )
        self.analytics = TrafficAnalytics(self.config['analytics']['data_file'])
        self.speed_detector = SpeedDetector()
        self.plate_detector = LicensePlateDetector()
        self.database = TrafficDatabase()
        
        self.cap = None
        self.running = False
        self.frame_count = 0
        
        # Performance monitoring
        self.fps_counter = 0
        self.fps_start_time = time.time()
        self.current_fps = 0
        
        # Multi-threading for better performance
        self.processing_thread = None
        self.dashboard_thread = None
        
    def load_config(self, config_path):
        with open(config_path, 'r') as file:
            self.config = yaml.safe_load(file)
    
    def initialize_camera(self):
        video_source = self.config['traffic_monitoring']['video_source']
        self.cap = cv2.VideoCapture(video_source)
        
        if not self.cap.isOpened():
            raise Exception(f"Could not open video source: {video_source}")
        
        # Set camera properties for better performance
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        # Set up counting line
        ret, frame = self.cap.read()
        if ret:
            h, w = frame.shape[:2]
            self.counter.add_counting_line((0, h//2), (w, h//2))
    
    def process_frame(self, frame):
        """Advanced frame processing with all features"""
        current_time = time.time()
        
        # Detect vehicles
        detections = self.detector.detect_vehicles(frame)
        
        # Process each detection
        for detection in detections:
            vehicle_id = detection['id']
            center = detection['center']
            bbox = detection['bbox']
            
            # Calculate speed
            speed = self.speed_detector.calculate_speed(vehicle_id, center, current_time)
            
            # Detect license plate
            plate_info = self.plate_detector.detect_license_plate(frame, bbox)
            self.plate_detector.track_vehicle_plates(vehicle_id, plate_info)
            
            # Log to database
            best_plate = self.plate_detector.get_best_plate(vehicle_id)
            plate_text = best_plate['text'] if best_plate else None
            
            self.database.log_vehicle(
                vehicle_id=str(vehicle_id),
                vehicle_type=self._get_vehicle_type(detection['class']),
                speed=speed if speed > 0 else None,
                license_plate=plate_text
            )
            
            # Check for speed violations
            if speed > self.speed_detector.speed_limit:
                self.database.log_speed_violation(
                    vehicle_id=str(vehicle_id),
                    speed=speed,
                    speed_limit=self.speed_detector.speed_limit,
                    license_plate=plate_text
                )
        
        # Count vehicles
        self.counter.count_vehicles(detections, frame.shape)
        
        # Calculate traffic density
        traffic_density = self.calculate_traffic_density(detections, frame.shape)
        
        # Update traffic light
        self.traffic_light.update_state(len(detections), traffic_density)
        
        # Log traffic statistics every 30 frames
        if self.frame_count % 30 == 0:
            speed_stats = self.speed_detector.get_speed_statistics()
            self.database.log_traffic_stats(
                total_vehicles=self.counter.total_vehicles,
                avg_speed=speed_stats.get('avg_speed', 0),
                traffic_density=traffic_density,
                light_state=self.traffic_light.get_current_state().value,
                violations=speed_stats.get('violations', 0)
            )
        
        return detections, traffic_density
    
    def _get_vehicle_type(self, class_id):
        """Convert class ID to vehicle type"""
        vehicle_types = {2: 'car', 3: 'motorcycle', 5: 'bus', 7: 'truck'}
        return vehicle_types.get(class_id, 'unknown')
    
    def calculate_traffic_density(self, detections, frame_shape):
        if not detections:
            return 0.0
        
        frame_area = frame_shape[0] * frame_shape[1]
        vehicle_area = sum([det['bbox'][2] * det['bbox'][3] for det in detections])
        
        return min(vehicle_area / frame_area, 1.0)
    
    def draw_advanced_ui(self, frame, detections, traffic_density):
        """Draw comprehensive UI with all information"""
        # Basic UI
        frame = self.draw_basic_ui(frame, detections)
        
        # Speed information
        frame = self.speed_detector.draw_speed_info(frame, detections)
        
        # License plate information
        frame = self.plate_detector.draw_plate_info(frame, detections)
        
        # Advanced statistics
        speed_stats = self.speed_detector.get_speed_statistics()
        
        # Traffic density bar
        density_width = int(200 * traffic_density)
        cv2.rectangle(frame, (10, 270), (210, 290), (100, 100, 100), 2)
        cv2.rectangle(frame, (10, 270), (10 + density_width, 290), (0, 255, 255), -1)
        cv2.putText(frame, f"Density: {traffic_density:.2f}", (10, 310),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Speed statistics
        if speed_stats:
            cv2.putText(frame, f"Avg Speed: {speed_stats.get('avg_speed', 0):.1f} km/h", (10, 340),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, f"Violations: {speed_stats.get('violations', 0)}", (10, 370),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)
        
        # System status
        cv2.putText(frame, f"Frame: {self.frame_count}", (frame.shape[1] - 150, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, f"DB Connected", (frame.shape[1] - 150, 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        
        return frame
    
    def draw_basic_ui(self, frame, detections):
        """Draw basic UI elements"""
        # Traffic light state
        state = self.traffic_light.get_current_state()
        remaining_time = int(self.traffic_light.get_remaining_time())
        
        light_colors = {
            TrafficLightState.RED: (0, 0, 255),
            TrafficLightState.GREEN: (0, 255, 0),
            TrafficLightState.YELLOW: (0, 255, 255)
        }
        
        cv2.circle(frame, (50, 50), 30, light_colors[state], -1)
        cv2.putText(frame, f"{state.value}: {remaining_time}s", (10, 120),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Statistics
        stats = self.counter.get_statistics()
        cv2.putText(frame, f"Total: {stats['total_vehicles']}", (10, 150),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, f"Current: {len(detections)}", (10, 180),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, f"FPS: {self.current_fps:.1f}", (10, 210),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    def start_dashboard(self):
        """Start web dashboard in separate thread"""
        try:
            from web.dashboard import TrafficDashboard
            dashboard = TrafficDashboard()
            dashboard.run(debug=False, port=8050)
        except Exception as e:
            print(f"Dashboard error: {e}")
    
    def run(self):
        """Main execution loop"""
        self.initialize_camera()
        self.running = True
        
        # Start dashboard in separate thread
        self.dashboard_thread = threading.Thread(target=self.start_dashboard, daemon=True)
        self.dashboard_thread.start()
        
        print("🚦 Advanced Smart Traffic Monitoring System Started")
        print("📊 Web Dashboard: http://localhost:8050")
        print("⌨️  Controls: 'q' to quit, 's' to save, 'r' for report, 'c' to cleanup DB")
        
        try:
            while self.running:
                ret, frame = self.cap.read()
                if not ret:
                    break
                
                self.frame_count += 1
                
                # Process frame
                detections, traffic_density = self.process_frame(frame)
                
                # Draw visualizations
                frame = self.detector.draw_detections(frame, detections)
                frame = self.counter.draw_counting_lines(frame)
                frame = self.draw_advanced_ui(frame, detections, traffic_density)
                
                # Calculate FPS
                self.fps_counter += 1
                if self.fps_counter % 30 == 0:
                    self.current_fps = 30 / (time.time() - self.fps_start_time)
                    self.fps_start_time = time.time()
                
                # Display frame
                if self.config['display']['show_video']:
                    cv2.imshow('Advanced Traffic Monitor', frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    self.analytics.save_data()
                    print("✅ Analytics data saved")
                elif key == ord('r'):
                    print("📈 Generating reports...")
                    self.analytics.generate_hourly_report()
                    summary = self.database.get_traffic_summary(24)
                    print(f"📊 24h Summary: {summary}")
                elif key == ord('c'):
                    result = self.database.cleanup_old_data(30)
                    print(f"🧹 {result}")
                
        except KeyboardInterrupt:
            print("\n🛑 Shutting down...")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Cleanup resources"""
        self.running = False
        
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        
        # Save final data
        self.analytics.save_data()
        
        # Log system shutdown
        self.database.log_system_event("SHUTDOWN", "System shutdown completed")
        
        print("✅ Cleanup completed")

def main():
    monitor = AdvancedTrafficMonitor()
    monitor.run()

if __name__ == "__main__":
    main()