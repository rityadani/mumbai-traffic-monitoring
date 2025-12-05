#!/usr/bin/env python3
"""
Simple Advanced Traffic Monitor - No OCR required
"""

import sys
import os
sys.path.append('src')

def main():
    print("🚦 Simple Advanced Traffic Monitor")
    print("Features: Speed Detection, Database, Dashboard")
    print()
    
    try:
        # Create directories
        os.makedirs('data', exist_ok=True)
        os.makedirs('database', exist_ok=True)
        
        # Import with OCR disabled
        from src.advanced_main import AdvancedTrafficMonitor
        
        # Disable license plate detection
        monitor = AdvancedTrafficMonitor()
        monitor.plate_detector.ocr_enabled = False
        
        print("✅ Starting without license plate recognition")
        monitor.run()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("💡 Try: python test_demo.py")

if __name__ == "__main__":
    main()