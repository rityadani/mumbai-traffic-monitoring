# 🚦 Advanced Smart Traffic Monitoring System

A comprehensive AI-powered traffic monitoring system with advanced features including speed detection, license plate recognition, web dashboard, and database analytics.

## 🔥 Advanced Features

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

### 🚦 **Adaptive Traffic Light Control**
- Dynamic timing based on traffic density
- Smart green light extension for heavy traffic
- Manual override capabilities
- State transition logging

### 📊 **Web Dashboard**
- Real-time traffic statistics
- Interactive charts and graphs
- Speed violation reports
- Hourly traffic patterns
- Live system monitoring

### 🗄️ **Database Integration**
- SQLite database for data storage
- Vehicle tracking history
- Speed violation records
- Traffic pattern analysis
- Automatic data cleanup

## 🚀 Quick Start

### 1. **Install Advanced Dependencies**
```bash
pip install -r requirements_advanced.txt
```

### 2. **Run Advanced System**
```bash
python run_advanced.py
```

### 3. **Access Web Dashboard**
Open browser: `http://localhost:8050`

## 📋 System Requirements

- **Python 3.8+**
- **Camera/Webcam** (or video file)
- **4GB RAM** (8GB recommended)
- **GPU** (optional, for better performance)

## ⚙️ Configuration

Edit `config/advanced_config.yaml`:

```yaml
speed_detection:
  enabled: true
  speed_limit: 60  # km/h
  pixels_per_meter: 50  # Calibration

license_plate:
  enabled: true
  ocr_confidence: 0.5

web_dashboard:
  enabled: true
  port: 8050
  auto_refresh: 5  # seconds

database:
  enabled: true
  auto_cleanup_days: 30
```

## 🎮 Controls

| Key | Action |
|-----|--------|
| `q` | Quit system |
| `s` | Save analytics data |
| `r` | Generate reports |
| `c` | Cleanup old database records |

## 📊 Dashboard Features

### **Real-time Metrics**
- Total vehicles detected
- Average speed
- Current violations
- Traffic density

### **Interactive Charts**
- Hourly traffic volume
- Speed distribution
- Violation trends
- Peak hour analysis

### **Data Tables**
- Recent speed violations
- License plate records
- System events log

## 🗂️ Project Structure

```
smart_traffic monitoring.py/
├── src/
│   ├── advanced_main.py           # Main advanced application
│   ├── vehicle_detector.py        # AI vehicle detection
│   ├── speed_detector.py          # Speed calculation & violations
│   ├── license_plate_detector.py  # OCR license plate recognition
│   ├── traffic_counter.py         # Vehicle counting
│   ├── traffic_light_controller.py # Adaptive traffic lights
│   └── analytics.py               # Data analysis
├── web/
│   └── dashboard.py               # Web dashboard interface
├── database/
│   └── traffic_db.py              # Database operations
├── config/
│   └── advanced_config.yaml       # Advanced configuration
├── data/                          # Generated data files
├── models/                        # AI model storage
└── requirements_advanced.txt      # Advanced dependencies
```

## 📈 Analytics & Reporting

### **Speed Analytics**
- Average speed by hour
- Speed violation patterns
- Peak violation times
- Speed distribution analysis

### **Traffic Patterns**
- Hourly vehicle counts
- Daily traffic trends
- Peak hour identification
- Traffic density analysis

### **Violation Reports**
- Speed violation summary
- License plate tracking
- Violation location mapping
- Time-based violation analysis

## 🔧 Advanced Configuration

### **Speed Detection Calibration**
```yaml
speed_detection:
  pixels_per_meter: 50    # Adjust based on camera distance
  speed_limit: 60         # Set local speed limit
  violation_threshold: 65 # Speed for violations
```

### **License Plate Settings**
```yaml
license_plate:
  enabled: true
  ocr_confidence: 0.5     # OCR accuracy threshold
  plate_validation: true  # Validate plate formats
```

### **Performance Optimization**
```yaml
performance:
  max_fps: 30            # Limit processing FPS
  frame_skip: 1          # Skip frames for performance
  gpu_acceleration: true # Use GPU if available
```

## 🚨 Alerts & Notifications

- Speed violation alerts
- Traffic congestion warnings
- System error notifications
- Database status monitoring

## 🔒 Security Features

- Data encryption options
- Access logging
- API key authentication
- Secure data storage

## 🌐 API Endpoints

The system provides REST API endpoints:

- `GET /api/stats` - Current traffic statistics
- `GET /api/violations` - Recent violations
- `GET /api/vehicles` - Vehicle data
- `GET /api/traffic-patterns` - Traffic analysis

## 📱 Mobile Compatibility

The web dashboard is responsive and works on:
- Desktop browsers
- Tablets
- Mobile phones

## 🔄 Data Management

### **Automatic Cleanup**
- Configurable data retention
- Automatic old data removal
- Database optimization
- Backup creation

### **Export Options**
- CSV data export
- JSON API responses
- Chart image export
- Report generation

## 🎯 Use Cases

- **Traffic Management Centers**
- **Smart City Projects**
- **Highway Monitoring**
- **Parking Lot Management**
- **Speed Enforcement**
- **Traffic Research**

## 🚀 Future Enhancements

- Multi-camera support
- Cloud integration
- Mobile app
- AI-powered predictions
- Integration with city systems
- Real-time alerts via SMS/Email

## 📞 Support

For issues or questions:
1. Check configuration files
2. Verify camera connection
3. Review system logs
4. Check database connectivity

---

**Start with the advanced system to experience the full power of AI-driven traffic monitoring!**