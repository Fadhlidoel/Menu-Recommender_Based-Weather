import os
import urllib.request
from PIL import Image, ImageDraw, ImageFont

def create_folders():
    folders = [
        "assets/fonts",
        "assets/images",
        "assets/icons",
        "src/api",
        "src/recommender",
        "src/ui"
    ]
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f"Created folder: {folder}")

def download_fonts():
    font_urls = {
        "NotoSerifJP-Regular.otf": "https://cdn.jsdelivr.net/gh/notofonts/noto-cjk@main/Serif/SubsetOTF/JP/NotoSerifJP-Regular.otf",
        "NotoSerifJP-Bold.otf": "https://cdn.jsdelivr.net/gh/notofonts/noto-cjk@main/Serif/SubsetOTF/JP/NotoSerifJP-Bold.otf"
    }
    
    for filename, url in font_urls.items():
        dest = os.path.join("assets/fonts", filename)
        if os.path.exists(dest):
            print(f"Font already exists: {dest}")
            continue
        try:
            print(f"Downloading {filename}...")
            # Set a standard User-Agent so we don't get blocked
            req = urllib.request.Request(
                url, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            )
            with urllib.request.urlopen(req) as response, open(dest, 'wb') as out_file:
                out_file.write(response.read())
            print(f"Successfully downloaded to {dest}")
        except Exception as e:
            print(f"Failed to download {filename} from {url}: {e}")

def generate_weather_icons():
    # We will generate simple, sleek, minimalist weather icons (PNG with transparency)
    # Icon size: 128x128
    icons = {
        "sunny": ((239, 235, 224), "sunny"), # white milk
        "cloudy": ((173, 139, 128), "cloudy"), # milo
        "rainy": ((63, 102, 126), "rainy"), # cool blue
        "stormy": ((72, 65, 73), "stormy"), # chocolate
        "snowy": ((239, 235, 224), "snowy")
    }
    
    for name, (color, type_) in icons.items():
        dest = os.path.join("assets/icons", f"{name}.png")
        if os.path.exists(dest):
            print(f"Icon already exists: {dest}")
            continue
        
        img = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        # Color palettes
        cream = (239, 235, 224, 255)
        chocolate = (72, 65, 73, 255)
        milo = (173, 139, 128, 255)
        blue = (63, 102, 126, 255)
        
        if type_ == "sunny":
            # Draw a beautiful sun
            draw.ellipse([32, 32, 96, 96], fill=milo)
            for i in range(8):
                # We can draw rays, but to keep it clean and minimal let's draw a nice sun with an inner ring
                draw.ellipse([44, 44, 84, 84], fill=cream)
        elif type_ == "cloudy":
            # Draw a cloud shape using overlapping circles
            draw.ellipse([25, 45, 65, 85], fill=milo)
            draw.ellipse([45, 30, 95, 80], fill=milo)
            draw.ellipse([75, 45, 105, 75], fill=milo)
            draw.rectangle([45, 55, 90, 85], fill=milo)
        elif type_ == "rainy":
            # Draw cloud + raindrops
            draw.ellipse([30, 35, 65, 70], fill=blue)
            draw.ellipse([50, 25, 90, 65], fill=blue)
            draw.ellipse([75, 40, 100, 65], fill=blue)
            draw.rectangle([48, 48, 85, 68], fill=blue)
            # Rain drops
            draw.line([45, 80, 40, 95], fill=blue, width=4)
            draw.line([65, 80, 60, 95], fill=blue, width=4)
            draw.line([85, 80, 80, 95], fill=blue, width=4)
        elif type_ == "stormy":
            # Stormy: cloud + lightning bolt
            draw.ellipse([30, 35, 65, 70], fill=chocolate)
            draw.ellipse([50, 25, 90, 65], fill=chocolate)
            draw.ellipse([75, 40, 100, 65], fill=chocolate)
            draw.rectangle([48, 48, 85, 68], fill=chocolate)
            # Lightning (simplified path)
            draw.polygon([(64, 70), (54, 90), (62, 90), (58, 105), (74, 85), (66, 85)], fill=blue)
        elif type_ == "snowy":
            # Cloud + snow dots
            draw.ellipse([30, 35, 65, 70], fill=cream)
            draw.ellipse([50, 25, 90, 65], fill=cream)
            draw.ellipse([75, 40, 100, 65], fill=cream)
            draw.rectangle([48, 48, 85, 68], fill=cream)
            # Snow dots
            draw.ellipse([43, 83, 49, 89], fill=cream)
            draw.ellipse([62, 85, 68, 91], fill=cream)
            draw.ellipse([81, 83, 87, 89], fill=cream)
            
        img.save(dest)
        print(f"Generated icon: {dest}")

def generate_coffee_placeholders():
    # Generate 3 beautiful coffee cup placeholder images (150x150)
    # They will represent hot/iced drinks with nice minimalist design
    images = {
        "coffee_hot.png": ((72, 65, 73), "hot"),
        "coffee_cold.png": ((63, 102, 126), "cold"),
        "coffee_warm.png": ((173, 139, 128), "warm")
    }
    
    for filename, (color, temp_type) in images.items():
        dest = os.path.join("assets/images", filename)
        if os.path.exists(dest):
            print(f"Image already exists: {dest}")
            continue
            
        img = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        
        cream = (239, 235, 224, 255)
        chocolate = (72, 65, 73, 255)
        milo = (173, 139, 128, 255)
        blue = (63, 102, 126, 255)
        
        # Base coffee cup outline
        # Cup body
        draw.polygon([(40, 50), (110, 50), (100, 110), (50, 110)], fill=color)
        # Cup handle
        draw.arc([90, 60, 125, 95], -90, 90, fill=color, width=8)
        # Coffee surface/rim
        draw.ellipse([40, 45, 110, 55], fill=cream, outline=color, width=2)
        
        if temp_type == "hot":
            # Hot steam lines
            draw.arc([55, 20, 65, 40], -90, 90, fill=milo, width=3)
            draw.arc([70, 15, 80, 35], 90, 270, fill=milo, width=3)
            draw.arc([85, 20, 95, 40], -90, 90, fill=milo, width=3)
        elif temp_type == "cold":
            # Ice cubes sticking out / condensation
            draw.rectangle([60, 38, 75, 48], fill=cream, outline=blue, width=2)
            draw.rectangle([78, 40, 90, 50], fill=cream, outline=blue, width=2)
            # A straw
            draw.line([50, 20, 75, 52], fill=milo, width=6)
        elif temp_type == "warm":
            # Warm steam line
            draw.arc([70, 20, 80, 40], 90, 270, fill=milo, width=3)
            
        img.save(dest)
        print(f"Generated image: {dest}")

if __name__ == "__main__":
    create_folders()
    download_fonts()
    generate_weather_icons()
    generate_coffee_placeholders()
    print("Asset setup complete!")
