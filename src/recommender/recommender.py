import json
import os

def load_menu_config():
    """Load coffee menu configuration from JSON file."""
    config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "config", "menu_config.json")
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)

MENU_CONFIG = load_menu_config()
COFFEES = MENU_CONFIG["coffees"]


def get_coffee_recommendations(temp, humidity, weather_icon):
    """
    Selects 3 coffee recommendations based on temperature, humidity, and weather type.
    
    Args:
        temp (float): Temperature in Celsius
        humidity (int): Humidity percentage (0-100)
        weather_icon (str): 'sunny', 'cloudy', 'rainy', 'stormy', 'snowy'
        
    Returns:
        list: A list of 3 dictionaries containing name, description, temp_type, and image.
    """
    # Classification logic
    # 1. Rainy / Stormy / Chilly days
    if weather_icon in ["rainy", "stormy"] or temp < 22:
        return [
            COFFEES["ginger_coffee"],
            COFFEES["cafe_mocha"],
            COFFEES["espresso"]
        ]
    
    # 2. Snowy or very cold days
    elif weather_icon == "snowy" or temp < 15:
        return [
            COFFEES["espresso"],
            COFFEES["ginger_coffee"],
            COFFEES["cappuccino"]
        ]
        
    # 3. Hot and Humid
    elif temp >= 28 and humidity > 70:
        return [
            COFFEES["iced_americano"],
            COFFEES["cold_brew"],
            COFFEES["coconut_iced_coffee"]
        ]
        
    # 4. Hot and Dry
    elif temp >= 28 and humidity <= 70:
        return [
            COFFEES["affogato"],
            COFFEES["iced_caramel_macchiato"],
            COFFEES["cold_brew"]
        ]
        
    # 5. Mild / Balanced (Comfortable / Cloudy)
    else:
        # Default mild weather
        return [
            COFFEES["flat_white"],
            COFFEES["vietnamese_drip"],
            COFFEES["spanish_latte"]
        ]
