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
    # Load configuration dynamically at runtime to support dynamic updates
    menu_config = load_menu_config()
    coffees = menu_config.get("coffees", {})
    weather_rules = menu_config.get("weather_rules", {})

    # Helper function to check if a rule matches
    def match_rule(rule):
        conditions = rule.get("conditions", [])
        temp_max = rule.get("temp_max")
        temp_min = rule.get("temp_min")
        humidity_min = rule.get("humidity_min")
        humidity_max = rule.get("humidity_max")
        
        # If the rule is based on hot weather (temp_min is defined)
        if temp_min is not None:
            temp_match = temp >= temp_min
            humidity_match = True
            if humidity_min is not None:
                humidity_match = humidity > humidity_min
            elif humidity_max is not None:
                humidity_match = humidity <= humidity_max
            return temp_match and humidity_match
            
        # If the rule is based on cold/rainy/snowy weather (temp_max is defined) or specific conditions are set
        if temp_max is not None or conditions:
            cond_match = weather_icon in conditions if conditions else False
            temp_match = temp < temp_max if temp_max is not None else False
            
            # If it's a rule like mild_balanced which only has conditions
            if temp_max is None:
                return cond_match
            return cond_match or temp_match
            
        return False

    # Evaluate rules in order defined in config
    for rule_key, rule in weather_rules.items():
        if match_rule(rule):
            recs = rule.get("recommendations", [])
            return [coffees[r] for r in recs if r in coffees]
            
    # Fallback to mild_balanced recommendations
    fallback_rule = weather_rules.get("mild_balanced", {})
    if fallback_rule:
        recs = fallback_rule.get("recommendations", [])
        return [coffees[r] for r in recs if r in coffees]
        
    # Absolute fallback: first 3 coffees
    return list(coffees.values())[:3]

