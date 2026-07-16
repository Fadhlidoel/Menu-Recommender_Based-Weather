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
    # Define coffee database
    coffees = {
        "ginger_coffee": {
            "name": "Kopi Jahe (Ginger Coffee)",
            "description": "Sentuhan jahe hangat dipadu espresso pekat. Sangat cocok menghangatkan tubuh di kala hujan.",
            "temp_type": "hot",
            "image": "coffee_hot.png",
            "rating": 4.5,
            "category": "Spicy"
        },
        "cafe_mocha": {
            "name": "Hot Café Mocha",
            "description": "Perpaduan cokelat premium, espresso, dan susu hangat yang tebal. Teman terbaik saat langit mendung.",
            "temp_type": "hot",
            "image": "coffee_hot.png",
            "rating": 4.7,
            "category": "Creamy"
        },
        "espresso": {
            "name": "Espresso Romano",
            "description": "Espresso pekat dengan sedikit perasan lemon. Memberikan kehangatan dan energi instan.",
            "temp_type": "hot",
            "image": "coffee_hot.png",
            "rating": 4.6,
            "category": "Bold"
        },
        "flat_white": {
            "name": "Flat White",
            "description": "Tekstur susu yang sangat halus dengan rasa espresso yang kuat. Cocok untuk cuaca sejuk santai.",
            "temp_type": "warm",
            "image": "iced_latte.png",
            "rating": 4.8,
            "category": "Foamy"
        },
        "vietnamese_drip": {
            "name": "Kopi Susu Vietnam",
            "description": "Kopi robusta pekat dengan susu kental manis hangat. Memberi energi seimbang di hari berawan.",
            "temp_type": "warm",
            "image": "iced_latte.png",
            "rating": 4.5,
            "category": "Sweet"
        },
        "spanish_latte": {
            "name": "Spanish Latte",
            "description": "Espresso dengan susu hangat dan sedikit susu kental manis. Manis lembut, cocok menemani sore syahdu.",
            "temp_type": "warm",
            "image": "iced_latte.png",
            "rating": 4.6,
            "category": "Creamy"
        },
        "iced_americano": {
            "name": "Iced Americano",
            "description": "Double shot espresso dengan air dingin dan es batu. Sangat menyegarkan dan menghidrasi tubuh yang gerah.",
            "temp_type": "cold",
            "image": "iced_americano.png",
            "rating": 4.8,
            "category": "Bold"
        },
        "cold_brew": {
            "name": "Nitro Cold Brew",
            "description": "Kopi seduh dingin dengan tekstur selembut sutra. Rendah asam dan ekstra menyegarkan untuk hari yang terik.",
            "temp_type": "cold",
            "image": "coffee_cold.png",
            "rating": 4.9,
            "category": "Fresh"
        },
        "coconut_iced_coffee": {
            "name": "Coconut Iced Coffee",
            "description": "Espresso disajikan dengan air kelapa segar dan es. Menghilangkan dahaga secara instan di cuaca lembap.",
            "temp_type": "cold",
            "image": "coffee_cold.png",
            "rating": 4.7,
            "category": "Fresh"
        },
        "affogato": {
            "name": "Affogato Al Caffe",
            "description": "Satu skup es krim vanilla tenggelam dalam espresso panas. Manis, dingin, dan kental untuk hari yang panas kering.",
            "temp_type": "cold",
            "image": "coffee_cold.png",
            "rating": 4.9,
            "category": "Sweet"
        },
        "iced_caramel_macchiato": {
            "name": "Iced Caramel Macchiato",
            "description": "Susu dingin, sirup vanilla, espresso, dan saus caramel. Manis dan menyegarkan di bawah terik matahari.",
            "temp_type": "cold",
            "image": "iced_macchiato.png",
            "rating": 4.7,
            "category": "Sweet"
        },
        "cappuccino": {
            "name": "Cappuccino Hangat",
            "description": "Espresso dengan foam susu tebal dan taburan bubuk cokelat. Pas untuk pagi hari yang sejuk.",
            "temp_type": "hot",
            "image": "coffee_hot.png",
            "rating": 4.8,
            "category": "Foamy"
        }
    }

    # Classification logic
    # 1. Rainy / Stormy / Chilly days
    if weather_icon in ["rainy", "stormy"] or temp < 22:
        return [
            coffees["ginger_coffee"],
            coffees["cafe_mocha"],
            coffees["espresso"]
        ]
    
    # 2. Snowy or very cold days
    elif weather_icon == "snowy" or temp < 15:
        return [
            coffees["espresso"],
            coffees["ginger_coffee"],
            coffees["cappuccino"]
        ]
        
    # 3. Hot and Humid
    elif temp >= 28 and humidity > 70:
        return [
            coffees["iced_americano"],
            coffees["cold_brew"],
            coffees["coconut_iced_coffee"]
        ]
        
    # 4. Hot and Dry
    elif temp >= 28 and humidity <= 70:
        return [
            coffees["affogato"],
            coffees["iced_caramel_macchiato"],
            coffees["cold_brew"]
        ]
        
    # 5. Mild / Balanced (Comfortable / Cloudy)
    else:
        # Default mild weather
        return [
            coffees["flat_white"],
            coffees["vietnamese_drip"],
            coffees["spanish_latte"]
        ]
