import os
import requests
from dotenv import load_dotenv

load_dotenv()

OPEN_METEO_API_URL = os.getenv("OPEN_METEO_API_URL", "https://api.open-meteo.com/v1/forecast")

# Mapping Open-Meteo WMO weather codes to Indonesian description and icon name
WMO_CODE_MAP = {
    0: ("Cerah", "sunny"),
    1: ("Cerah Berawan", "sunny"),
    2: ("Berawan", "cloudy"),
    3: ("Mendung", "cloudy"),
    45: ("Berkabut", "cloudy"),
    48: ("Kabut Beku", "cloudy"),
    51: ("Gerimis Ringan", "rainy"),
    53: ("Gerimis Sedang", "rainy"),
    55: ("Gerimis Lebat", "rainy"),
    56: ("Gerimis Beku Ringan", "rainy"),
    57: ("Gerimis Beku Lebat", "rainy"),
    61: ("Hujan Ringan", "rainy"),
    63: ("Hujan Sedang", "rainy"),
    65: ("Hujan Lebat", "rainy"),
    66: ("Hujan Beku Ringan", "rainy"),
    67: ("Hujan Beku Lebat", "rainy"),
    71: ("Salju Ringan", "snowy"),
    73: ("Salju Sedang", "snowy"),
    75: ("Salju Lebat", "snowy"),
    77: ("Butiran Salju", "snowy"),
    80: ("Hujan Showers Ringan", "rainy"),
    81: ("Hujan Showers Sedang", "rainy"),
    82: ("Hujan Showers Lebat", "rainy"),
    85: ("Salju Showers Ringan", "snowy"),
    86: ("Salju Showers Lebat", "snowy"),
    95: ("Badai Petir", "stormy"),
    96: ("Badai Petir dengan Es Ringan", "stormy"),
    99: ("Badai Petir dengan Es Lebat", "stormy"),
}

def get_weather_data(lat, lon):
    """
    Fetches current weather data from Open-Meteo.
    Args:
        lat (float): Latitude
        lon (float): Longitude
    Returns:
        dict: Weather details or None if failed
    """
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,weather_code",
        "timezone": "auto"
    }
    
    try:
        response = requests.get(OPEN_METEO_API_URL, params=params, timeout=5)
        if response.status_code == 200:
            data = response.json()
            current = data.get("current", {})
            
            temp = current.get("temperature_2m")
            humidity = current.get("relative_humidity_2m")
            code = current.get("weather_code", 0)
            
            # Map code
            desc, icon_key = WMO_CODE_MAP.get(code, ("Berawan", "cloudy"))
            
            return {
                "temperature": temp,
                "humidity": humidity,
                "weather_code": code,
                "description": desc,
                "icon_key": icon_key
            }
    except Exception as e:
        print(f"Weather API request failed: {e}")
        
    return None
