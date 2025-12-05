import time
from enum import Enum

class TrafficLightState(Enum):
    RED = "RED"
    GREEN = "GREEN"
    YELLOW = "YELLOW"

class TrafficLightController:
    def __init__(self, green_time=30, red_time=5, yellow_time=3):
        self.green_time = green_time
        self.red_time = red_time
        self.yellow_time = yellow_time
        self.current_state = TrafficLightState.RED
        self.state_start_time = time.time()
        self.adaptive_enabled = True
        
    def update_state(self, vehicle_count=0, traffic_density=0):
        current_time = time.time()
        elapsed_time = current_time - self.state_start_time
        
        if self.current_state == TrafficLightState.RED:
            if elapsed_time >= self.red_time:
                self._change_state(TrafficLightState.GREEN)
                
        elif self.current_state == TrafficLightState.GREEN:
            # Adaptive timing based on traffic
            green_duration = self._calculate_adaptive_green_time(vehicle_count, traffic_density)
            if elapsed_time >= green_duration:
                self._change_state(TrafficLightState.YELLOW)
                
        elif self.current_state == TrafficLightState.YELLOW:
            if elapsed_time >= self.yellow_time:
                self._change_state(TrafficLightState.RED)
    
    def _calculate_adaptive_green_time(self, vehicle_count, traffic_density):
        if not self.adaptive_enabled:
            return self.green_time
            
        # Adjust green time based on traffic density
        base_time = self.green_time
        
        if traffic_density > 0.8:  # High traffic
            return min(base_time * 1.5, 60)
        elif traffic_density > 0.5:  # Medium traffic
            return base_time
        else:  # Low traffic
            return max(base_time * 0.7, 15)
    
    def _change_state(self, new_state):
        self.current_state = new_state
        self.state_start_time = time.time()
    
    def get_current_state(self):
        return self.current_state
    
    def get_remaining_time(self):
        elapsed = time.time() - self.state_start_time
        
        if self.current_state == TrafficLightState.RED:
            return max(0, self.red_time - elapsed)
        elif self.current_state == TrafficLightState.GREEN:
            return max(0, self.green_time - elapsed)
        elif self.current_state == TrafficLightState.YELLOW:
            return max(0, self.yellow_time - elapsed)
    
    def force_state(self, state):
        """Manually override traffic light state"""
        self.current_state = state
        self.state_start_time = time.time()