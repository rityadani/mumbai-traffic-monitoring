#!/usr/bin/env python3
"""
Demo script for Smart Traffic Monitoring System
Provides a simple way to test the system with sample data
"""

import sys
import os
sys.path.append('src')

from src.main import SmartTrafficMonitor

def main():
    print("=" * 50)
    print("Smart Traffic Monitoring System - Demo")
    print("=" * 50)
    print()
    print("This demo will start the traffic monitoring system.")
    print("Make sure you have a camera connected or specify a video file in config.yaml")
    print()
    print("Controls:")
    print("- Press 'q' to quit")
    print("- Press 's' to save analytics data")
    print("- Press 'r' to generate reports")
    print()
    
    try:
        # Create data directory if it doesn't exist
        os.makedirs('data', exist_ok=True)
        
        # Initialize and run the monitor
        monitor = SmartTrafficMonitor()
        monitor.run()
        
    except Exception as e:
        print(f"Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure your camera is connected")
        print("2. Install required packages: pip install -r requirements.txt")
        print("3. Check config/config.yaml for correct video source")

if __name__ == "__main__":
    main()