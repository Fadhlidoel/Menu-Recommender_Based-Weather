import sys
import os

# Adjust path to import from src
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from src.api.geo_api import get_current_location
from src.api.weather_api import get_weather_data
from src.recommender.recommender import get_coffee_recommendations

def main():
    print("=== Testing Geolocation API ===")
    loc = get_current_location()
    print(f"Location resolved: {loc['display_name']}")
    print(f"Latitude: {loc['lat']}, Longitude: {loc['lon']}")
    
    print("\n=== Testing Weather API ===")
    weather = get_weather_data(loc['lat'], loc['lon'])
    if not weather:
        print("Failed to fetch weather data.")
        return
        
    print(f"Temperature: {weather['temperature']}°C")
    print(f"Humidity: {weather['humidity']}%")
    print(f"Weather Condition: {weather['description']} ({weather['icon_key']})")
    
    print("\n=== Testing Coffee Recommender ===")
    recs = get_coffee_recommendations(weather['temperature'], weather['humidity'], weather['icon_key'])
    print(f"Found {len(recs)} recommendations:")
    for idx, rec in enumerate(recs, 1):
        print(f"{idx}. {rec['name']} ({rec['temp_type']})")
        print(f"   Rating: {rec['rating']}/5")
        print(f"   Category: {rec['category']}")
        print(f"   Image: {rec['image']}")
        print(f"   Why: {rec['description']}")

if __name__ == "__main__":
    main()
