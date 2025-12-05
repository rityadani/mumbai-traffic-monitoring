import sqlite3
import json
from datetime import datetime
import os

class TrafficDatabase:
    def __init__(self, db_path="database/traffic.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Vehicles table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id TEXT,
                timestamp DATETIME,
                vehicle_type TEXT,
                speed REAL,
                license_plate TEXT,
                location TEXT,
                violation_type TEXT
            )
        ''')
        
        # Traffic statistics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS traffic_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                total_vehicles INTEGER,
                avg_speed REAL,
                traffic_density REAL,
                light_state TEXT,
                violations INTEGER
            )
        ''')
        
        # Speed violations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS speed_violations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_id TEXT,
                timestamp DATETIME,
                speed REAL,
                speed_limit REAL,
                license_plate TEXT,
                location TEXT
            )
        ''')
        
        # System events table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                event_type TEXT,
                description TEXT,
                data TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def log_vehicle(self, vehicle_id, vehicle_type, speed=None, license_plate=None, location="main_road"):
        """Log vehicle detection"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO vehicles (vehicle_id, timestamp, vehicle_type, speed, license_plate, location)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (vehicle_id, datetime.now(), vehicle_type, speed, license_plate, location))
        
        conn.commit()
        conn.close()
    
    def log_traffic_stats(self, total_vehicles, avg_speed, traffic_density, light_state, violations):
        """Log traffic statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO traffic_stats (timestamp, total_vehicles, avg_speed, traffic_density, light_state, violations)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (datetime.now(), total_vehicles, avg_speed, traffic_density, light_state, violations))
        
        conn.commit()
        conn.close()
    
    def log_speed_violation(self, vehicle_id, speed, speed_limit, license_plate=None, location="main_road"):
        """Log speed violation"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO speed_violations (vehicle_id, timestamp, speed, speed_limit, license_plate, location)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (vehicle_id, datetime.now(), speed, speed_limit, license_plate, location))
        
        conn.commit()
        conn.close()
    
    def log_system_event(self, event_type, description, data=None):
        """Log system events"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        data_json = json.dumps(data) if data else None
        
        cursor.execute('''
            INSERT INTO system_events (timestamp, event_type, description, data)
            VALUES (?, ?, ?, ?)
        ''', (datetime.now(), event_type, description, data_json))
        
        conn.commit()
        conn.close()
    
    def get_traffic_summary(self, hours=24):
        """Get traffic summary for last N hours"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                COUNT(*) as total_vehicles,
                AVG(speed) as avg_speed,
                MAX(speed) as max_speed,
                COUNT(CASE WHEN violation_type IS NOT NULL THEN 1 END) as violations
            FROM vehicles 
            WHERE timestamp > datetime('now', '-{} hours')
        '''.format(hours))
        
        result = cursor.fetchone()
        conn.close()
        
        return {
            'total_vehicles': result[0] or 0,
            'avg_speed': result[1] or 0,
            'max_speed': result[2] or 0,
            'violations': result[3] or 0
        }
    
    def get_hourly_traffic(self, days=7):
        """Get hourly traffic data for charts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                strftime('%H', timestamp) as hour,
                COUNT(*) as vehicle_count,
                AVG(speed) as avg_speed
            FROM vehicles 
            WHERE timestamp > datetime('now', '-{} days')
            GROUP BY strftime('%H', timestamp)
            ORDER BY hour
        '''.format(days))
        
        results = cursor.fetchall()
        conn.close()
        
        return [{'hour': r[0], 'count': r[1], 'avg_speed': r[2] or 0} for r in results]
    
    def get_speed_violations(self, limit=50):
        """Get recent speed violations"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT vehicle_id, timestamp, speed, speed_limit, license_plate, location
            FROM speed_violations 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,))
        
        results = cursor.fetchall()
        conn.close()
        
        return [{
            'vehicle_id': r[0],
            'timestamp': r[1],
            'speed': r[2],
            'speed_limit': r[3],
            'license_plate': r[4],
            'location': r[5]
        } for r in results]
    
    def cleanup_old_data(self, days=30):
        """Clean up old data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        tables = ['vehicles', 'traffic_stats', 'speed_violations', 'system_events']
        
        for table in tables:
            cursor.execute(f'''
                DELETE FROM {table} 
                WHERE timestamp < datetime('now', '-{days} days')
            ''')
        
        conn.commit()
        conn.close()
        
        return f"Cleaned data older than {days} days"