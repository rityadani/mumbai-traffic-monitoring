# 🚦 Live Traffic Monitoring System

A comprehensive AI-powered traffic monitoring system for Mumbai with real-time vehicle detection, speed monitoring, and interactive dashboards.

![Traffic Monitoring](https://img.shields.io/badge/Traffic-Monitoring-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-red)
![Dash](https://img.shields.io/badge/Dash-2.14+-orange)

## 🎯 Features

### 🚗 **Vehicle Detection & Tracking**
- YOLOv8 AI model for accurate detection
- Real-time vehicle tracking with unique IDs
- Support for cars, motorcycles, buses, trucks
- Multi-object tracking across frames

### ⚡ **Speed Detection & Violations**
- Real-time speed calculation using computer vision
- Automatic speed violation detection
- Configurable speed limits
- Speed statistics and analytics

### 🔍 **License Plate Recognition**
- OCR-based license plate detection
- Multiple plate format support
- Violation linking with plate numbers
- Confidence-based plate validation

### 📊 **Interactive Dashboard**
- Real-time traffic statistics
- Interactive Mumbai traffic maps
- Speed violation reports
- Hourly traffic patterns
- Live system monitoring

### 📹 **Live Camera Feed**
- Real camera integration
- Vehicle detection overlay
- Speed monitoring display
- Traffic counting visualization

### 🗄️ **Database Integration**
- SQLite database for data storage
- Vehicle tracking history
- Speed violation records
- Traffic pattern analysis

## 🚀 Quick Start

### Prerequisites
```bash
Python 3.8+
Webcam (optional)
```

### Installation
```bash
# Clone the repository
git clone https://github.com/rityadani/live-traffic-monitoring.git
cd live-traffic-monitoring

# Install dependencies
pip install -r requirements.txt
```

### Run the System
```bash
# Complete system with camera feed
python camera_dashboard.py

# Demo with simulated sensors
python demo_sensors.py

# Live maps dashboard
python run_live_maps.py

# Free real data scraper
python real_data_scraper.py
```

### Access Dashboard
```
http://localhost:5000
```

## 📊 System Architecture

```
├── src/                          # Core modules
│   ├── vehicle_detector.py       # AI vehicle detection
│   ├── speed_detector.py         # Speed calculation
│   ├── license_plate_detector.py # OCR plate recognition
│   ├── traffic_counter.py        # Vehicle counting
│   ├── traffic_light_controller.py # Adaptive traffic lights
│   └── analytics.py              # Data analysis
├── web/                          # Dashboard interfaces
│   ├── dashboard.py              # Basic dashboard
│   ├── advanced_dashboard.py     # Advanced analytics
│   └── live_maps_dashboard.py    # Interactive maps
├── database/                     # Data storage
│   └── traffic_db.py             # Database operations
├── backend/                      # Data processing
│   └── live_maps_backend.py      # Real-time backend
├── config/                       # Configuration files
│   ├── config.yaml               # Basic settings
│   └── advanced_config.yaml      # Advanced settings
└── data/                         # Generated data
```

## 🗺️ Mumbai Locations Monitored

- **Bandra-Kurla Complex** - Business district
- **Western Express Highway** - Major highway
- **Eastern Express Highway** - Major highway
- **Bandra-Worli Sea Link** - Iconic bridge
- **Andheri East** - Commercial hub
- **Powai** - IT corridor
- **Dadar TT Circle** - Central junction
- **SV Road** - Arterial road
- **LBS Road** - Connecting road
- **JVLR** - Link road

## 📈 Dashboard Features

### **Real-time Metrics**
- Total vehicles detected
- Average speed monitoring
- Current violations count
- Traffic density analysis

### **Interactive Charts**
- Hourly traffic volume
- Speed distribution
- Violation trends
- Peak hour analysis
- Congestion heatmap

### **Live Maps**
- Interactive Mumbai traffic map
- Real-time traffic density markers
- Route connections
- Traffic incidents display

## 🛠️ Technology Stack

| Component | Technology |
|-----------|------------|
| **AI/ML** | YOLOv8, OpenCV, Ultralytics |
| **Backend** | Python, SQLite, Threading |
| **Frontend** | Dash, Plotly, HTML/CSS |
| **Data** | Pandas, NumPy, Matplotlib |
| **APIs** | Google Maps, Weather APIs |

## ⚙️ Configuration

### Basic Configuration (`config/config.yaml`)
```yaml
traffic_monitoring:
  video_source: 0  # Camera or video file
  detection_model: "yolov8n.pt"
  confidence_threshold: 0.5

traffic_lights:
  default_green_time: 30
  adaptive_timing: true

analytics:
  save_data: true
  data_file: "data/traffic_data.csv"
```

### Advanced Configuration (`config/advanced_config.yaml`)
```yaml
speed_detection:
  enabled: true
  speed_limit: 60  # km/h
  pixels_per_meter: 50

license_plate:
  enabled: true
  ocr_confidence: 0.5

web_dashboard:
  port: 5000
  auto_refresh: 5  # seconds
```

## 🎮 Usage Examples

### 1. **Complete System with Camera**
```bash
python camera_dashboard.py
```
- Live camera feed with vehicle detection
- Real-time speed monitoring
- Web dashboard integration

### 2. **Demo Mode (No Hardware Required)**
```bash
python demo_sensors.py
```
- Simulated sensor data
- Realistic Mumbai traffic patterns
- Full dashboard functionality

### 3. **Live Maps System**
```bash
python run_live_maps.py
```
- Interactive Mumbai maps
- Real-time traffic visualization
- Location-based analytics

### 4. **Real Data Integration**
```bash
python real_data_scraper.py
```
- Web scraping for traffic data
- Weather impact analysis
- News-based incident detection

## 📊 Sample Output

### Console Output
```
📹 MUMBAI TRAFFIC CAMERA DASHBOARD
==================================================
✅ Live camera feed with vehicle detection
✅ Real-time speed monitoring
✅ Speed violation alerts
✅ Traffic counting and analytics
📊 Web Dashboard: http://localhost:5000

📍 GPS Tracker: Western Express Highway - 45 km/h
📹 Camera_BKC: Detected 12 vehicles
⚡ Radar_WEH: 38 km/h
🚨 VIOLATION: Radar_EEH - 75 km/h
```

### Dashboard Metrics
- **Total Vehicles**: 1,247
- **Average Speed**: 32.5 km/h
- **Traffic Density**: 78%
- **Violations**: 23

## 🔧 Hardware Integration

### **Supported Sensors**
- **GPS Trackers** - Vehicle position tracking
- **Traffic Cameras** - Live video feeds
- **Speed Radars** - Doppler speed detection
- **IoT Sensors** - Traffic density monitoring

### **API Integration**
- **Google Maps API** - Real traffic data
- **Weather APIs** - Environmental impact
- **Government APIs** - Official traffic data
- **News APIs** - Incident detection

## 📱 Mobile Compatibility

The web dashboard is responsive and works on:
- Desktop browsers
- Tablets
- Mobile phones

## 🚨 Alerts & Notifications

- Speed violation alerts
- Traffic congestion warnings
- System error notifications
- Database status monitoring

## 📈 Analytics & Reporting

### **Traffic Patterns**
- Hourly vehicle counts
- Daily traffic trends
- Peak hour identification
- Speed distribution analysis

### **Performance Metrics**
- Average processing time
- Detection accuracy
- System uptime
- Data throughput

## 🔒 Security Features

- Data encryption options
- Access logging
- API key authentication
- Secure data storage

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Ritesh Yadav**
- GitHub: [@rityadani](https://github.com/rityadani)
- LinkedIn: [Ritesh Yadav](https://linkedin.com/in/rityadani)

## 🙏 Acknowledgments

- YOLOv8 by Ultralytics
- OpenCV community
- Dash/Plotly team
- Mumbai Traffic Police (data inspiration)

## 📞 Support

For support, email rityadani@example.com or create an issue on GitHub.

---

⭐ **Star this repository if you found it helpful!**