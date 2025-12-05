import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import os

class TrafficAnalytics:
    def __init__(self, data_file="data/traffic_data.csv"):
        self.data_file = data_file
        self.data = []
        self.load_existing_data()
    
    def load_existing_data(self):
        if os.path.exists(self.data_file):
            try:
                df = pd.read_csv(self.data_file)
                self.data = df.to_dict('records')
            except:
                self.data = []
    
    def record_data(self, vehicle_count, traffic_density, light_state, timestamp=None):
        if timestamp is None:
            timestamp = datetime.now()
        
        record = {
            'timestamp': timestamp,
            'vehicle_count': vehicle_count,
            'traffic_density': traffic_density,
            'light_state': light_state,
            'hour': timestamp.hour,
            'day_of_week': timestamp.weekday()
        }
        
        self.data.append(record)
    
    def save_data(self):
        if self.data:
            df = pd.DataFrame(self.data)
            os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
            df.to_csv(self.data_file, index=False)
    
    def generate_hourly_report(self):
        if not self.data:
            return "No data available"
        
        df = pd.DataFrame(self.data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        hourly_stats = df.groupby('hour').agg({
            'vehicle_count': ['mean', 'max', 'sum'],
            'traffic_density': 'mean'
        }).round(2)
        
        return hourly_stats
    
    def plot_traffic_patterns(self, save_path="data/traffic_patterns.png"):
        if not self.data:
            print("No data available for plotting")
            return
        
        df = pd.DataFrame(self.data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
        
        # Hourly traffic pattern
        hourly_avg = df.groupby('hour')['vehicle_count'].mean()
        ax1.plot(hourly_avg.index, hourly_avg.values, marker='o')
        ax1.set_title('Average Vehicle Count by Hour')
        ax1.set_xlabel('Hour of Day')
        ax1.set_ylabel('Average Vehicle Count')
        ax1.grid(True)
        
        # Traffic density over time
        df_recent = df.tail(100)  # Last 100 records
        ax2.plot(df_recent.index, df_recent['traffic_density'], color='red')
        ax2.set_title('Recent Traffic Density')
        ax2.set_xlabel('Time')
        ax2.set_ylabel('Traffic Density')
        ax2.grid(True)
        
        plt.tight_layout()
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path)
        plt.close()
        
        print(f"Traffic patterns plot saved to {save_path}")
    
    def get_peak_hours(self):
        if not self.data:
            return []
        
        df = pd.DataFrame(self.data)
        hourly_avg = df.groupby('hour')['vehicle_count'].mean()
        
        # Find hours with above-average traffic
        avg_traffic = hourly_avg.mean()
        peak_hours = hourly_avg[hourly_avg > avg_traffic].index.tolist()
        
        return peak_hours
    
    def calculate_efficiency_metrics(self):
        if not self.data:
            return {}
        
        df = pd.DataFrame(self.data)
        
        metrics = {
            'avg_vehicle_count': df['vehicle_count'].mean(),
            'max_vehicle_count': df['vehicle_count'].max(),
            'avg_traffic_density': df['traffic_density'].mean(),
            'peak_hours': self.get_peak_hours(),
            'total_records': len(df)
        }
        
        return metrics