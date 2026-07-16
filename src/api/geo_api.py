import os
import requests
from dotenv import load_dotenv

# Load env variables
load_dotenv()

DEFAULT_LAT = float(os.getenv("DEFAULT_LATITUDE", "-6.2088"))
DEFAULT_LON = float(os.getenv("DEFAULT_LONGITUDE", "106.8456"))
DEFAULT_NAME = os.getenv("DEFAULT_LOCATION_NAME", "Jakarta, Indonesia")
GEO_API_URL = os.getenv("IP_GEOLOCATION_API_URL", "http://ip-api.com/json/")

def get_current_location():
    """
    Fetches user location using IP geolocation.
    Returns:
        dict: {
            'lat': float,
            'lon': float,
            'city': str,
            'country': str,
            'display_name': str
        }
    """
    try:
        # Request with a timeout to avoid hanging the UI
        response = requests.get(GEO_API_URL, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "success":
                lat = float(data.get("lat"))
                lon = float(data.get("lon"))
                city = data.get("city", "")
                country = data.get("country", "")
                display_name = f"{city}, {country}" if city and country else city or country
                return {
                    "lat": lat,
                    "lon": lon,
                    "city": city,
                    "country": country,
                    "display_name": display_name
                }
    except Exception as e:
        print(f"IP Geolocation failed: {e}. Falling back to default settings.")
        
    return {
        "lat": DEFAULT_LAT,
        "lon": DEFAULT_LON,
        "city": DEFAULT_NAME.split(",")[0],
        "country": DEFAULT_NAME.split(",")[1].strip() if "," in DEFAULT_NAME else "",
        "display_name": DEFAULT_NAME
    }
