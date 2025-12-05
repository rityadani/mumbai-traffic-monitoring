#!/usr/bin/env python3
"""
API Setup Helper - Get real traffic data APIs
"""

def setup_google_maps_api():
    print("🗺️  GOOGLE MAPS API SETUP")
    print("=" * 40)
    print("1. Go to: https://console.cloud.google.com/")
    print("2. Create new project or select existing")
    print("3. Enable these APIs:")
    print("   • Directions API")
    print("   • Maps JavaScript API") 
    print("   • Places API")
    print("4. Go to 'Credentials' → 'Create Credentials' → 'API Key'")
    print("5. Copy your API key")
    print()

def setup_mapbox_api():
    print("🌍 MAPBOX API SETUP")
    print("=" * 40)
    print("1. Go to: https://www.mapbox.com/")
    print("2. Sign up for free account")
    print("3. Go to 'Account' → 'Access Tokens'")
    print("4. Copy your default public token")
    print("5. For traffic data, you may need paid plan")
    print()

def setup_tomtom_api():
    print("🚗 TOMTOM TRAFFIC API SETUP")
    print("=" * 40)
    print("1. Go to: https://developer.tomtom.com/")
    print("2. Sign up for developer account")
    print("3. Create new app")
    print("4. Get API key from dashboard")
    print("5. Free tier: 2,500 requests/day")
    print()

def test_api_connection():
    print("🧪 TESTING API CONNECTIONS")
    print("=" * 40)
    
    # Test Google Maps
    try:
        import requests
        
        # Test with a simple request (will fail without key, but shows connection)
        url = "https://maps.googleapis.com/maps/api/directions/json"
        params = {
            'origin': '19.0760,72.8777',  # Mumbai
            'destination': '19.0596,72.8656',  # BKC
            'key': 'test'
        }
        
        response = requests.get(url, params=params, timeout=5)
        
        if response.status_code == 403:
            print("✅ Google Maps API endpoint reachable (need valid key)")
        else:
            print("❌ Google Maps API connection issue")
            
    except Exception as e:
        print(f"❌ Network error: {e}")
    
    print()

def create_config_file():
    """Create API configuration file"""
    config_content = '''# API Configuration for Real Mumbai Traffic Data
# Replace with your actual API keys

GOOGLE_MAPS_API_KEY = "YOUR_GOOGLE_API_KEY_HERE"
MAPBOX_ACCESS_TOKEN = "YOUR_MAPBOX_TOKEN_HERE" 
TOMTOM_API_KEY = "YOUR_TOMTOM_API_KEY_HERE"

# Mumbai Traffic Police API (if available)
MUMBAI_TRAFFIC_API = "http://traffic.mumbaipolice.gov.in/api/"

# Rate limiting (requests per minute)
GOOGLE_RATE_LIMIT = 50
MAPBOX_RATE_LIMIT = 60
TOMTOM_RATE_LIMIT = 40
'''
    
    with open('config/api_keys.py', 'w') as f:
        f.write(config_content)
    
    print("📝 Created config/api_keys.py")
    print("Edit this file with your actual API keys!")

def main():
    print("🔑 REAL TRAFFIC DATA API SETUP")
    print("=" * 50)
    print("This will help you get REAL Mumbai traffic data")
    print()
    
    setup_google_maps_api()
    setup_mapbox_api() 
    setup_tomtom_api()
    test_api_connection()
    
    # Create config directory
    import os
    os.makedirs('config', exist_ok=True)
    create_config_file()
    
    print("🎯 NEXT STEPS:")
    print("1. Get API keys from above services")
    print("2. Edit config/api_keys.py with your keys")
    print("3. Run: python real_mumbai_traffic.py")
    print()
    print("💰 COST ESTIMATE:")
    print("• Google Maps: $5-20/month for moderate usage")
    print("• Mapbox: Free tier available, then $0.50/1000 requests")
    print("• TomTom: Free 2,500 requests/day")

if __name__ == "__main__":
    main()