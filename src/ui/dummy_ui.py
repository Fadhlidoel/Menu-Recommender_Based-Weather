import os
import sys
import ctypes
import datetime
import io
import fitz  # PyMuPDF for SVG support
import customtkinter as ctk
from PIL import Image

# Adjust path to import from src
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

def load_image(file_path):
    """Loads an image. If it is an SVG file, rasterizes it using PyMuPDF (fitz) at high resolution."""
    if file_path.lower().endswith('.svg'):
        doc = fitz.open(file_path)
        page = doc.load_page(0)
        # Render at 4x zoom for crispness
        zoom = 4
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat)
        img_data = pix.tobytes("png")
        return Image.open(io.BytesIO(img_data))
    else:
        return Image.open(file_path)

def crop_to_aspect_ratio(image, aspect_ratio=0.8):
    """
    Crops a PIL Image to a target aspect ratio (width / height) centered.
    This prevents the image from being stretched or distorted when resized.
    """
    img_w, img_h = image.size
    target_aspect = aspect_ratio
    current_aspect = img_w / img_h
    
    if current_aspect > target_aspect:
        # Image is wider than target aspect (e.g. 4:3)
        new_w = int(img_h * target_aspect)
        left = (img_w - new_w) // 2
        right = left + new_w
        return image.crop((left, 0, right, img_h))
    else:
        # Image is taller than target aspect (e.g. 1:1)
        new_h = int(img_w / target_aspect)
        top = (img_h - new_h) // 2
        bottom = top + new_h
        return image.crop((0, top, img_w, bottom))

# Constants for design
COLOR_WHITE_MILK = "#EFEBE0"
COLOR_CHOCOLATE = "#484149"
COLOR_MILO = "#AD8B80"
COLOR_COOL_BLUE = "#3F667E"

def load_fonts():
    """
    Registers custom fonts in assets/fonts to Windows GDI.
    Returns the font family name to use.
    """
    font_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "fonts"))
    regular_font = os.path.join(font_dir, "NotoSerifJP-Regular.otf")
    bold_font = os.path.join(font_dir, "NotoSerifJP-Bold.otf")
    
    if os.path.exists(regular_font) and os.path.exists(bold_font):
        FR_PRIVATE = 0x10
        # Register both fonts so they are available in this process
        res1 = ctypes.windll.gdi32.AddFontResourceExW(regular_font, FR_PRIVATE, 0)
        res2 = ctypes.windll.gdi32.AddFontResourceExW(bold_font, FR_PRIVATE, 0)
        if res1 and res2:
            print("Fonts 'Noto Serif JP' loaded successfully via GDI.")
            return "Noto Serif JP"
        else:
            print("Failed to register font files via GDI. Falling back to system Serif.")
    else:
        print("Custom font files not found, falling back to system Serif.")
    return "Serif"

class CoffeeRecommenderDummyApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Load fonts
        self.font_family = load_fonts()
        
        # Window configuration (7-inch landscape approximate: 800x480)
        self.title("Coffee Recommender (Dummy UI)")
        self.geometry("800x480")
        self.resizable(False, False)
        
        # Set theme and background
        ctk.set_appearance_mode("light")
        self.configure(fg_color=COLOR_WHITE_MILK)
        
        # Main split container
        # Left Panel (Sidebar for weather, time, location)
        self.left_panel = ctk.CTkFrame(
            self, 
            width=320, 
            height=480, 
            fg_color=COLOR_CHOCOLATE, 
            corner_radius=0
        )
        self.left_panel.place(x=0, y=0)
        
        # Right Panel (Recommendations)
        self.right_panel = ctk.CTkFrame(
            self, 
            width=480, 
            height=480, 
            fg_color=COLOR_WHITE_MILK, 
            corner_radius=0
        )
        self.right_panel.place(x=320, y=0)
        
        # Setup Widgets
        self.setup_left_panel()
        self.setup_right_panel()
        self.update_time()
        
    def setup_left_panel(self):
        # 1. App Title
        self.app_title = ctk.CTkLabel(
            self.left_panel,
            text="Coffee Recommender",
            text_color=COLOR_WHITE_MILK,
            font=(self.font_family, 22, "bold")
        )
        self.app_title.place(x=20, y=25)
        
        # 2. Location
        self.loc_label = ctk.CTkLabel(
            self.left_panel,
            text="📍 Bogor, Indonesia",
            text_color=COLOR_MILO,
            font=(self.font_family, 14, "normal")
        )
        self.loc_label.place(x=20, y=60)
        
        # 3. Weather Details Box (CTkFrame)
        self.weather_box = ctk.CTkFrame(
            self.left_panel,
            width=280,
            height=140,
            fg_color="#534B54", # Slightly lighter chocolate for panel depth
            corner_radius=10,
            border_width=1,
            border_color=COLOR_MILO
        )
        self.weather_box.place(x=20, y=95)
        
        # Weather Icon
        icon_path = os.path.join("assets", "icons", "Sunny-icon.svg")
        if os.path.exists(icon_path):
            img_pil = load_image(icon_path)
            ctk_icon = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(70, 70))
            self.weather_icon_label = ctk.CTkLabel(self.weather_box, image=ctk_icon, text="")
            self.weather_icon_label.place(x=15, y=35)
            
        # Weather Temperature
        self.temp_label = ctk.CTkLabel(
            self.weather_box,
            text="27.1°C",
            text_color=COLOR_WHITE_MILK,
            font=(self.font_family, 26, "bold")
        )
        self.temp_label.place(x=100, y=25)
        
        # Weather description & humidity
        self.weather_desc_label = ctk.CTkLabel(
            self.weather_box,
            text="Cerah (Sunny)\nKelembapan: 70%",
            text_color=COLOR_WHITE_MILK,
            font=(self.font_family, 12),
            justify="left",
            anchor="w"
        )
        self.weather_desc_label.place(x=100, y=65)
        
        # 4. Clock and Date Frame
        self.clock_box = ctk.CTkFrame(
            self.left_panel,
            width=280,
            height=90,
            fg_color="transparent",
            corner_radius=0
        )
        self.clock_box.place(x=20, y=255)
        
        self.time_label = ctk.CTkLabel(
            self.clock_box,
            text="07:55:40",
            text_color=COLOR_WHITE_MILK,
            font=(self.font_family, 32, "bold")
        )
        self.time_label.pack(anchor="w")
        
        self.date_label = ctk.CTkLabel(
            self.clock_box,
            text="Kamis, 16 Juli 2026",
            text_color=COLOR_MILO,
            font=(self.font_family, 14, "normal")
        )
        self.date_label.pack(anchor="w", pady=(2, 0))
        
        # 5. Refresh Button
        self.refresh_btn = ctk.CTkButton(
            self.left_panel,
            width=280,
            height=40,
            text="Perbarui Data (Refresh)",
            font=(self.font_family, 13, "bold"),
            fg_color=COLOR_COOL_BLUE,
            hover_color="#2B4E63",
            text_color=COLOR_WHITE_MILK,
            corner_radius=8,
            command=self.manual_refresh
        )
        self.refresh_btn.place(x=20, y=365)
        
        # Footer text (Update info)
        self.footer_label = ctk.CTkLabel(
            self.left_panel,
            text="Diperbarui otomatis setiap 60s",
            text_color="#8F8591",
            font=(self.font_family, 10, "italic")
        )
        self.footer_label.place(x=20, y=415)

    def setup_right_panel(self):
        # 1. Panel Title
        self.recommend_title = ctk.CTkLabel(
            self.right_panel,
            text="Rekomendasi Kopi Hari Ini",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 20, "bold")
        )
        self.recommend_title.place(x=20, y=25)
        
        # Subtitle
        self.recommend_subtitle = ctk.CTkLabel(
            self.right_panel,
            text="Dipilih secara pintar berdasarkan cuaca & kelembapan saat ini",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 11, "italic")
        )
        self.recommend_subtitle.place(x=20, y=55)
        
        # 2. Recommended Menu Cards Container
        # We will create 3 cards vertically.
        # Height of panel: 480. Cards start at y=85.
        # Spacing: standard 20px padding or detail 10px padding.
        # Let's place cards at y=85, y=210, y=335. Height of each card = 115px.
        card_y = [85, 210, 335]
        
        # Dummy recommendation data
        dummy_recs = [
            {
                "name": "Flat White",
                "description": "Tekstur susu yang sangat halus dengan rasa espresso yang kuat. Cocok untuk cuaca sejuk santai.",
                "image": "coffee_warm.png"
            },
            {
                "name": "Kopi Susu Vietnam",
                "description": "Kopi robusta pekat dengan susu kental manis hangat. Memberi energi seimbang di hari berawan.",
                "image": "coffee_warm.png"
            },
            {
                "name": "Spanish Latte",
                "description": "Espresso dengan susu hangat dan sedikit susu kental manis. Manis lembut, cocok menemani sore syahdu.",
                "image": "coffee_warm.png"
            }
        ]
        
        self.cards = []
        for i in range(3):
            data = dummy_recs[i]
            
            # Card frame
            card = ctk.CTkFrame(
                self.right_panel,
                width=440,
                height=115,
                fg_color=COLOR_WHITE_MILK,
                border_width=2,
                border_color=COLOR_MILO,
                corner_radius=10
            )
            card.place(x=20, y=card_y[i])
            
            # Coffee image
            img_path = os.path.join("assets", "images", data["image"])
            if os.path.exists(img_path):
                img_pil = load_image(img_path)
                img_pil = crop_to_aspect_ratio(img_pil, 0.8) # 4:5 ratio
                ctk_img = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(84, 105))
                img_label = ctk.CTkLabel(card, image=ctk_img, text="")
                img_label.place(x=5, y=5)
                
            # Coffee Title
            title_lbl = ctk.CTkLabel(
                card,
                text=data["name"],
                text_color=COLOR_CHOCOLATE,
                font=(self.font_family, 14, "bold"),
                anchor="w"
            )
            title_lbl.place(x=99, y=5)
            
            # Coffee Description (using wrapping)
            desc_lbl = ctk.CTkLabel(
                card,
                text=data["description"],
                text_color=COLOR_CHOCOLATE,
                font=(self.font_family, 11),
                justify="left",
                anchor="w",
                wraplength=336 # Crucial for wrap-around and 5px right padding
            )
            desc_lbl.place(x=99, y=32)
            
            self.cards.append(card)

    def update_time(self):
        # Update clock every 1 second
        now = datetime.datetime.now()
        
        # Format day name in Indonesian
        days = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        months = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
        
        day_name = days[now.weekday()]
        month_name = months[now.month - 1]
        
        self.time_label.configure(text=now.strftime("%H:%M:%S"))
        self.date_label.configure(text=f"{day_name}, {now.day} {month_name} {now.year}")
        
        self.after(1000, self.update_time)
        
    def manual_refresh(self):
        print("Manual refresh clicked (Dummy mode).")

if __name__ == "__main__":
    app = CoffeeRecommenderDummyApp()
    app.mainloop()
