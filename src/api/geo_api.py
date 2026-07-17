import os
import sys
import subprocess
import json
import requests
from dotenv import load_dotenv

# Load env variables
load_dotenv()

DEFAULT_LAT = float(os.getenv("DEFAULT_LATITUDE", "-6.2088"))
DEFAULT_LON = float(os.getenv("DEFAULT_LONGITUDE", "106.8456"))
DEFAULT_NAME = os.getenv("DEFAULT_LOCATION_NAME", "Jakarta, Indonesia")
GEO_API_URL = os.getenv("IP_GEOLOCATION_API_URL", "http://ip-api.com/json/")

def get_windows_gps():
    """
    Retrieves GPS coordinates using native Windows Geolocation API via PowerShell.
    Returns:
        tuple: (latitude, longitude) or None if fails or denied.
    """
    if sys.platform != "win32":
        return None

    ps_cmd = (
        "Add-Type -AssemblyName System.Device; "
        "$GeoWatcher = New-Object System.Device.Location.GeoCoordinateWatcher; "
        "$GeoWatcher.Start(); "
        "$timeout = 50; "
        "while (($GeoWatcher.Status -ne 'Ready') -and ($GeoWatcher.Permission -ne 'Denied') -and ($timeout -gt 0)) { "
        "   Start-Sleep -Milliseconds 100; "
        "   $timeout--; "
        "}; "
        "$Location = $GeoWatcher.Position.Location; "
        "$result = @{ "
        "   Latitude = $Location.Latitude; "
        "   Longitude = $Location.Longitude; "
        "   Status = $GeoWatcher.Status.ToString(); "
        "   Permission = $GeoWatcher.Permission.ToString() "
        "}; "
        "$result | ConvertTo-Json; "
        "$GeoWatcher.Stop();"
    )
    try:
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = subprocess.SW_HIDE
        
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_cmd],
            capture_output=True,
            text=True,
            startupinfo=startupinfo,
            timeout=10
        )
        if proc.returncode == 0:
            data = json.loads(proc.stdout)
            lat = data.get("Latitude")
            lon = data.get("Longitude")
            # 0.0 is returned if location services are disabled or no lock acquired
            if lat and lon and lat != 0.0 and lon != 0.0:
                return lat, lon
    except Exception as e:
        print(f"Windows GPS API error: {e}")
    return None

def get_current_location():
    """
    Fetches user location using Windows Geolocation API and BigDataCloud.
    Falls back to IP geolocation and default configuration as needed.
    Returns:
        dict: {
            'lat': float,
            'lon': float,
            'city': str,
            'country': str,
            'display_name': str
        }
    """
    # 1. Try Windows Geolocation API (real-time GPS)
    gps_coords = get_windows_gps()
    if gps_coords:
        lat, lon = gps_coords
        try:
            # Query BigDataCloud reverse geocoding (no API key required, highly accurate city/province)
            url = f"https://api.bigdatacloud.net/data/reverse-geocode-client?latitude={lat}&longitude={lon}&localityLanguage=id"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                province = ""
                city = ""
                
                # Extract administrative levels
                admin_list = data.get("localityInfo", {}).get("administrative", [])
                for item in admin_list:
                    level = item.get("adminLevel")
                    name = item.get("name")
                    iso_name = item.get("isoName", name)
                    
                    if level == 4:
                        province = iso_name if iso_name else name
                    elif level == 5:
                        city = name
                
                if not province:
                    province = data.get("principalSubdivision", "")
                if not city:
                    city = data.get("city", "") or data.get("locality", "")
                
                country = data.get("countryName", "Indonesia")
                display_name = f"[{city}, {province}]"
                print(f"GPS Location resolved: {display_name} ({lat}, {lon})")
                
                return {
                    "lat": lat,
                    "lon": lon,
                    "city": city,
                    "country": country,
                    "display_name": display_name
                }
        except Exception as e:
            print(f"GPS Geocoding failed: {e}")
            # Within GPS fallback: output formatted coordinates
            display_name = f"[{lat:.4f}, {lon:.4f}]"
            return {
                "lat": lat,
                "lon": lon,
                "city": f"{lat:.4f}",
                "country": "Indonesia",
                "display_name": display_name
            }
            
    # 2. Fallback to IP-based location
    try:
        response = requests.get(GEO_API_URL, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "success":
                lat = float(data.get("lat"))
                lon = float(data.get("lon"))
                city = data.get("city", "")
                province = data.get("regionName", "")
                country = data.get("country", "")
                display_name = f"[{city}, {province}]" if city and province else f"[{city or province or country}]"
                print(f"IP Location resolved: {display_name} ({lat}, {lon})")
                return {
                    "lat": lat,
                    "lon": lon,
                    "city": city,
                    "country": country,
                    "display_name": display_name
                }
    except Exception as e:
        print(f"IP Geolocation failed: {e}")
        
    # 3. Fallback to default settings
    default_city = DEFAULT_NAME.split(",")[0]
    default_province = DEFAULT_NAME.split(",")[1].strip() if "," in DEFAULT_NAME else "DKI Jakarta"
    display_name = f"[{default_city}, {default_province}]"
    print(f"Falling back to default location: {display_name}")
    return {
        "lat": DEFAULT_LAT,
        "lon": DEFAULT_LON,
        "city": default_city,
        "country": "Indonesia",
        "display_name": display_name
    }

