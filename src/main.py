import cv2
import yaml
import time
from datetime import datetime
from vehicle_detector import VehicleDetector
from traffic_counter import TrafficCounter
from traffic_light_controller import TrafficLightController, TrafficLightState
from analytics import TrafficAnalytics

class SmartTrafficMonitor:
    def __init__(self, config_path="config/config.yaml"):
        self.load_config(config_path)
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
        
        self.cap = None
        self.running = False
        
    def load_config(self, config_path):
        with open(config_path, 'r') as file:
            self.config = yaml.safe_load(file)
    
    def initialize_camera(self):
        video_source = self.config['traffic_monitoring']['video_source']
        self.cap = cv2.VideoCapture(video_source)
        
        if not self.cap.isOpened():
            raise Exception(f"Could not open video source: {video_source}")
        
        # Set up counting line
        ret, frame = self.cap.read()
        if ret:
            h, w = frame.shape[:2]
            self.counter.add_counting_line((0, h//2), (w, h//2))
    
    def calculate_traffic_density(self, detections, frame_shape):
        if not detections:
            return 0.0
        
        frame_area = frame_shape[0] * frame_shape[1]
        vehicle_area = sum([det['bbox'][2] * det['bbox'][3] for det in detections])
        
        return min(vehicle_area / frame_area, 1.0)
    
    def draw_ui(self, frame, detections, fps):
        # Draw traffic light state
        state = self.traffic_light.get_current_state()
        remaining_time = int(self.traffic_light.get_remaining_time())
        
        # Traffic light visualization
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
        cv2.putText(frame, f"Total Vehicles: {stats['total_vehicles']}", (10, 150),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, f"Current Count: {len(detections)}", (10, 180),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, f"FPS: {fps:.1f}", (10, 210),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    def run(self):
        self.initialize_camera()
        self.running = True
        
        fps_counter = 0
        fps_start_time = time.time()
        current_fps = 0
        
        print("Smart Traffic Monitoring System Started")
        print("Press 'q' to quit, 's' to save analytics data")
        
        try:
            while self.running:
                ret, frame = self.cap.read()
                if not ret:
                    break
                
                # Detect vehicles
                detections = self.detector.detect_vehicles(frame)
                
                # Count vehicles
                self.counter.count_vehicles(detections, frame.shape)
                
                # Calculate traffic density
                traffic_density = self.calculate_traffic_density(detections, frame.shape)
                
                # Update traffic light
                self.traffic_light.update_state(len(detections), traffic_density)
                
                # Record analytics data
                if self.config['analytics']['save_data']:
                    self.analytics.record_data(
                        len(detections),
                        traffic_density,
                        self.traffic_light.get_current_state().value
                    )
                
                # Draw visualizations
                frame = self.detector.draw_detections(frame, detections)
                frame = self.counter.draw_counting_lines(frame)
                frame = self.draw_ui(frame, detections, current_fps)
                
                # Calculate FPS
                fps_counter += 1
                if fps_counter % 30 == 0:
                    current_fps = 30 / (time.time() - fps_start_time)
                    fps_start_time = time.time()
                
                # Display frame
                if self.config['display']['show_video']:
                    cv2.imshow('Smart Traffic Monitor', frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    self.analytics.save_data()
                    print("Analytics data saved")
                elif key == ord('r'):
                    self.analytics.generate_hourly_report()
                    print("Hourly report generated")
                
        except KeyboardInterrupt:
            print("\nShutting down...")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        
        # Save final analytics
        if self.config['analytics']['save_data']:
            self.analytics.save_data()
            print("Final analytics data saved")
        
        # Generate reports
        print("\nGenerating final reports...")
        metrics = self.analytics.calculate_efficiency_metrics()
        print(f"Session Statistics: {metrics}")
        
        self.analytics.plot_traffic_patterns()

def main():
    monitor = SmartTrafficMonitor()
    monitor.run()

if __name__ == "__main__":
    main()