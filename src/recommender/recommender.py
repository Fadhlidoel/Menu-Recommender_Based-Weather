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
        
        # 1. Condition check
        cond_match = weather_icon in conditions if conditions else False
        
        # 2. Temp range check
        temp_match = True
        if temp_min is not None:
            temp_match = temp_match and (temp >= temp_min)
        if temp_max is not None:
            temp_match = temp_match and (temp <= temp_max)
            
        # 3. Humidity range check
        humidity_match = True
        if humidity_min is not None:
            humidity_match = humidity_match and (humidity >= humidity_min)
        if humidity_max is not None:
            humidity_match = humidity_match and (humidity <= humidity_max)
            
        # If the rule has no temperature/humidity constraints
        if temp_min is None and temp_max is None and humidity_min is None and humidity_max is None:
            return cond_match
            
        # If conditions are defined along with bounds, match if conditions match OR bounds match
        if conditions:
            return cond_match or (temp_match and humidity_match)
        else:
            return temp_match and humidity_match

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

