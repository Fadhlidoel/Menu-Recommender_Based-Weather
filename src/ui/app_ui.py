import os
import sys
import ctypes
import datetime
import threading
import io
import fitz  # PyMuPDF for SVG support
import customtkinter as ctk
from PIL import Image
from dotenv import load_dotenv

# Import backend modules
from src.api.geo_api import get_current_location
from src.api.weather_api import get_weather_data
from src.recommender.recommender import get_coffee_recommendations

# Load env variables
load_dotenv()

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
    regular_font = os.path.join(font_dir, "NotoSerifJP-Regular.ttf")
    bold_font = os.path.join(font_dir, "NotoSerifJP-Bold.ttf")
    
    # Check if ttf files exist, otherwise check otf files
    if not os.path.exists(regular_font):
        regular_font = os.path.join(font_dir, "NotoSerifJP-Regular.otf")
    if not os.path.exists(bold_font):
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
        print(f"Custom font files not found at {font_dir}, falling back to system Serif.")
    return "Serif"

class CoffeeRecommenderApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Load fonts
        self.font_family = load_fonts()
        
        # Window configuration (Figma landscape: 1440x1024)
        self.title("Coffee Recommender Dashboard")
        self.geometry("1440x1024")
        self.resizable(False, False)
        
        # Set theme and background
        ctk.set_appearance_mode("light")
        self.configure(fg_color=COLOR_WHITE_MILK)
        
        # Setup Topbar and Main layouts
        self.setup_topbar()
        self.setup_main_area()
        
        # Real-time clock loop
        self.update_time()
        
        # Initial API Data Fetch (Non-blocking)
        self.refresh_data_async()
        
        # Start Auto-refresh loop (every 60 seconds)
        self.schedule_auto_refresh()
        
    def setup_topbar(self):
        # 1. Topbar Frame (Chocolate Background, height 98)
        self.topbar = ctk.CTkFrame(
            self,
            width=1440,
            height=98,
            fg_color=COLOR_CHOCOLATE,
            corner_radius=0
        )
        self.topbar.place(x=0, y=0)
        
        # Location Icon
        loc_icon_path = os.path.join("assets", "icons", "Location-icon.svg")
        if os.path.exists(loc_icon_path):
            img_pil = load_image(loc_icon_path)
            ctk_icon = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(18, 25))
            self.loc_icon_label = ctk.CTkLabel(self.topbar, image=ctk_icon, text="")
            self.loc_icon_label.place(x=20, y=36)
        
        # Location Text
        self.loc_label = ctk.CTkLabel(
            self.topbar,
            text="Mendeteksi lokasi...",
            text_color=COLOR_WHITE_MILK,
            font=(self.font_family, 16, "normal"),
            anchor="w"
        )
        self.loc_label.place(x=48, y=36)
        
        # Times & Date container (on the right)
        self.date_label = ctk.CTkLabel(
            self.topbar,
            text="Mendeteksi tanggal...",
            text_color=COLOR_WHITE_MILK,
            font=(self.font_family, 14, "normal"),
            anchor="e",
            height=20
        )
        self.date_label.place(x=1342, y=24, anchor="ne")
        
        self.time_label = ctk.CTkLabel(
            self.topbar,
            text="00:00:00",
            text_color=COLOR_WHITE_MILK,
            font=(self.font_family, 14, "bold"),
            anchor="e",
            height=20
        )
        self.time_label.place(x=1342, y=49, anchor="ne")
        
        # Refresh Button (Milk White Frame, height 58, width 58, corner_radius=0)
        refresh_icon_path = os.path.join("assets", "icons", "refresh-icon.svg")
        refresh_image = None
        if os.path.exists(refresh_icon_path):
            img_pil = load_image(refresh_icon_path)
            refresh_image = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(24, 28))
            
        self.refresh_btn = ctk.CTkButton(
            self.topbar,
            width=58,
            height=58,
            text="",
            image=refresh_image,
            fg_color=COLOR_WHITE_MILK,
            hover_color=COLOR_MILO,
            corner_radius=0,
            command=self.on_refresh_click
        )
        self.refresh_btn.place(x=1362, y=20)
        
    def setup_main_area(self):
        # 1. Dynamic Greeting Headline
        self.greeting_label = ctk.CTkLabel(
            self,
            text="Hey There",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 48, "bold"),
            anchor="w"
        )
        self.greeting_label.place(x=40, y=120)
        
        # 2. Weather Boxes (Temperature and Humidity side by side)
        # Left Box: Temperature (transparent, 1px border, 10px padding bounds)
        self.temp_box = ctk.CTkFrame(
            self,
            width=660,
            height=124,
            fg_color="transparent",
            border_width=1,
            border_color=COLOR_MILO,
            corner_radius=0
        )
        self.temp_box.place(x=40, y=230)
        
        self.temp_icon_label = ctk.CTkLabel(self.temp_box, text="")
        self.temp_icon_label.place(x=10, y=60)
        
        self.temp_title_label = ctk.CTkLabel(
            self.temp_box,
            text="Temperature",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 22, "bold"),
            anchor="w"
        )
        self.temp_title_label.place(x=10, y=10)
        
        self.temp_status_label = ctk.CTkLabel(
            self.temp_box,
            text="Mengambil data...",
            text_color=COLOR_COOL_BLUE,
            font=(self.font_family, 16, "bold"),
            anchor="w"
        )
        self.temp_status_label.place(x=44, y=57)
        
        self.temp_val_label = ctk.CTkLabel(
            self.temp_box,
            text="--.-°C",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 42, "bold"),
            anchor="w"
        )
        self.temp_val_label.place(x=650, y=45, anchor="ne")
        
        self.temp_unit_label = ctk.CTkLabel(
            self.temp_box,
            text="Celsius",
            text_color=COLOR_COOL_BLUE,
            font=(self.font_family, 16, "bold"),
            anchor="w"
        )
        self.temp_unit_label.place(x=650, y=15, anchor="ne")
        
        # Right Box: Humidity (transparent, 1px border, 10px padding bounds)
        self.humid_box = ctk.CTkFrame(
            self,
            width=660,
            height=124,
            fg_color="transparent",
            border_width=1,
            border_color=COLOR_MILO,
            corner_radius=0
        )
        self.humid_box.place(x=740, y=230)
        
        # Load Humid icon (with size 24x24 next to status text)
        humid_icon_path = os.path.join("assets", "icons", "Humid-icon.svg")
        if os.path.exists(humid_icon_path):
            img_pil = load_image(humid_icon_path)
            ctk_icon = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(24, 24))
            self.humid_icon_label = ctk.CTkLabel(self.humid_box, image=ctk_icon, text="")
            self.humid_icon_label.place(x=10, y=60)
        else:
            self.humid_icon_label = ctk.CTkLabel(self.humid_box, text="")
            self.humid_icon_label.place(x=10, y=60)
            
        self.humid_title_label = ctk.CTkLabel(
            self.humid_box,
            text="Humidity",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 22, "bold"),
            anchor="w"
        )
        self.humid_title_label.place(x=10, y=10)
        
        self.humid_status_label = ctk.CTkLabel(
            self.humid_box,
            text="Mengambil data...",
            text_color=COLOR_COOL_BLUE,
            font=(self.font_family, 16, "bold"),
            anchor="w"
        )
        self.humid_status_label.place(x=44, y=57)
        
        self.humid_val_label = ctk.CTkLabel(
            self.humid_box,
            text="--%",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 42, "bold"),
            anchor="w"
        )
        self.humid_val_label.place(x=650, y=45, anchor="ne")
        
        self.humid_unit_label = ctk.CTkLabel(
            self.humid_box,
            text="Percent",
            text_color=COLOR_COOL_BLUE,
            font=(self.font_family, 16, "bold"),
            anchor="w"
        )
        self.humid_unit_label.place(x=650, y=15, anchor="ne")
        
        # 3. Recommendations Title (hidden as requested)
        self.recommend_title = ctk.CTkLabel(
            self,
            text="",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 20, "bold"),
            anchor="w"
        )
        
        # 4. Recommendation Cards placeholders (horizontal layout, transparent, 1px border, 0 corner radius)
        self.card_x = [40, 506, 972]
        self.card_widgets = []
        
        for i in range(3):
            card = ctk.CTkFrame(
                self,
                width=426,
                height=560,
                fg_color="transparent",
                border_width=1,
                border_color=COLOR_MILO,
                corner_radius=0
            )
            card.place(x=self.card_x[i], y=420)
            
            # Loading label
            lbl = ctk.CTkLabel(
                card,
                text="Memuat rekomendasi...",
                text_color=COLOR_CHOCOLATE,
                font=(self.font_family, 14, "italic")
            )
            lbl.place(relx=0.5, rely=0.5, anchor="center")
            
            self.card_widgets.append((card, None, None, None)) # (frame, img_lbl, title_lbl, desc_lbl)
            
        # Footer label
        self.footer_label = ctk.CTkLabel(
            self,
            text="Diperbarui otomatis setiap 60s",
            text_color="#8F8591",
            font=(self.font_family, 10, "italic"),
            anchor="w"
        )
        self.footer_label.place(x=40, y=990)
        
    def update_time(self):
        # Update clock & date & dynamic greeting
        now = datetime.datetime.now()
        
        # Date & time formatting
        days = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        months_std = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
        
        day_name = days[now.weekday()]
        month_name = months_std[now.month - 1]
        
        self.time_label.configure(text=now.strftime("%I:%M %p")) # e.g. 06:00 PM
        self.date_label.configure(text=f"{day_name}, {now.day} {month_name} {now.year}")
        
        # Greeting check:
        # jika dibawah jam 12 siang maka "Good Morning" (0 <= hour < 12)
        # jika diatas jam 12 siang dan dibawah jam 6 sore "Good Afternoon" (12 <= hour < 18)
        # jika diatas jam 6 sore hingga jam 12 malam maka "Good Evening" (18 <= hour < 24)
        hour = now.hour
        if hour < 12:
            greeting = "Good Morning"
        elif 12 <= hour < 18:
            greeting = "Good Afternoon"
        else:
            greeting = "Good Evening"
            
        self.greeting_label.configure(text=greeting)
        
        self.after(1000, self.update_time)

    def on_refresh_click(self):
        self.animate_refresh_rotation()
        self.refresh_data_async()

    def animate_refresh_rotation(self):
        refresh_icon_path = os.path.join("assets", "icons", "refresh-icon.svg")
        if not os.path.exists(refresh_icon_path):
            return
        
        try:
            pil_img = load_image(refresh_icon_path)
            
            def rotate_step(angle):
                if angle <= 360:
                    rotated_pil = pil_img.rotate(-angle, resample=Image.BICUBIC)
                    ctk_img = ctk.CTkImage(light_image=rotated_pil, dark_image=rotated_pil, size=(24, 28))
                    self.refresh_btn.configure(image=ctk_img)
                    self.after(15, lambda: rotate_step(angle + 20))
                else:
                    final_ctk = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(24, 28))
                    self.refresh_btn.configure(image=final_ctk)
                    
            rotate_step(0)
        except Exception as e:
            print(f"Error during refresh animation: {e}")
        
    def refresh_data_async(self):
        """
        Starts a background thread to fetch location and weather.
        """
        self.refresh_btn.configure(state="disabled")
        
        def worker():
            try:
                # 1. Fetch Location
                loc = get_current_location()
                # 2. Fetch Weather
                weather = get_weather_data(loc['lat'], loc['lon'])
                
                if weather:
                    # 3. Get Recommendations
                    recs = get_coffee_recommendations(weather['temperature'], weather['humidity'], weather['icon_key'])
                    
                    # Update GUI on main thread
                    self.after(0, lambda: self.update_ui_data(loc, weather, recs))
                else:
                    self.after(0, lambda: self.show_error("Koneksi cuaca gagal."))
            except Exception as e:
                print(f"Background thread error: {e}")
                self.after(0, lambda: self.show_error("Terjadi kesalahan sistem."))
            finally:
                self.after(0, lambda: self.refresh_btn.configure(state="normal"))
                
        threading.Thread(target=worker, daemon=True).start()
        
    def update_ui_data(self, loc, weather, recs):
        """
        Updates all UI elements with actual data (runs on main thread).
        """
        # 1. Update Location Label
        self.loc_label.configure(text=f"{loc['display_name']}")
        
        # 2. Update Temperature Box
        self.temp_val_label.configure(text=f"{weather['temperature']}°C")
        self.temp_status_label.configure(text=weather['description'])
        
        # Load converted weather status icon from Figma mapping
        w_icon_key = weather['icon_key']
        # Map key to design system PNG
        figma_icon_map = {
            "sunny": "Sunny-icon.svg",
            "cloudy": "Cloudy-icon.svg",
            "rainy": "Rainy-icon.svg",
            "stormy": "Rainy-icon.svg",
            "snowy": "Cloudy-icon.svg"
        }
        icon_file = figma_icon_map.get(w_icon_key, "Cloudy-icon.svg")
        icon_path = os.path.join("assets", "icons", icon_file)
        
        if os.path.exists(icon_path):
            img_pil = load_image(icon_path)
            # Size adjusted to match equal height below the title
            ctk_icon = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(24, 24))
            self.temp_icon_label.configure(image=ctk_icon)
        
        # 3. Update Humidity Box
        self.humid_val_label.configure(text=f"{weather['humidity']}%")
        
        # Humidity status descriptor
        h_val = weather['humidity']
        if h_val < 40:
            h_desc = "Dry"
        elif 40 <= h_val <= 70:
            h_desc = "Normal"
        else:
            h_desc = "Very Humid"
        self.humid_status_label.configure(text=h_desc)
        
        # 4. Update Coffee Cards (3 horizontal cards)
        for i in range(3):
            card_frame, _, _, _ = self.card_widgets[i]
            for child in card_frame.winfo_children():
                child.destroy()
                
            if i < len(recs):
                data = recs[i]
                
                # Title (Larger by 4px, aligned with image)
                title_lbl = ctk.CTkLabel(
                    card_frame,
                    text=data["name"],
                    text_color=COLOR_CHOCOLATE,
                    font=(self.font_family, 24, "bold"),
                    anchor="w"
                )
                title_lbl.place(x=5, y=5)
                
                # Image (Portrait ratio 4:5, size 416x520, centered x=5)
                img_path = os.path.join("assets", "images", data["image"])
                if os.path.exists(img_path):
                    img_pil = load_image(img_path)
                    img_pil = crop_to_aspect_ratio(img_pil, 0.8) # 4:5 ratio
                    ctk_img = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(416, 520))
                    img_lbl = ctk.CTkLabel(card_frame, image=ctk_img, text="")
                    img_lbl.place(x=5, y=30)
                else:
                    img_lbl = None
                
                # Rating Badge (Sharp corners, overlaying image at bottom-left)
                rating_badge = ctk.CTkFrame(
                    card_frame,
                    width=90,
                    height=32,
                    fg_color=COLOR_COOL_BLUE,
                    corner_radius=0
                )
                rating_badge.place(x=15, y=505)
                
                rating_lbl = ctk.CTkLabel(
                    rating_badge,
                    text=f"⭐ {data['rating']}/5",
                    text_color=COLOR_WHITE_MILK,
                    font=(self.font_family, 12, "bold")
                )
                rating_lbl.place(relx=0.5, rely=0.5, anchor="center")
                
                # Category tags row (Width 300, overlaying next to rating badge)
                tags_frame = ctk.CTkFrame(card_frame, height=32, width=300, fg_color="transparent")
                tags_frame.place(x=115, y=505)
                
                # Draw category pill (Sharp corners, 1px border, solid white milk background for overlay readability)
                tag_pill = ctk.CTkFrame(
                    tags_frame,
                    height=28,
                    fg_color=COLOR_WHITE_MILK,
                    border_width=1,
                    border_color=COLOR_MILO,
                    corner_radius=0
                )
                tag_pill.pack(side="left", padx=(0, 20)) # Gap between categories set to 20px
                
                tag_lbl = ctk.CTkLabel(
                    tag_pill,
                    text=data["category"].upper(),
                    text_color=COLOR_MILO,
                    font=(self.font_family, 11, "bold"),
                    padx=10
                )
                tag_lbl.pack(fill="both", expand=True)
                
                # If there are additional tags we can add them here based on category
                extra_tags = []
                if data["category"] in ["Sweet", "Creamy"]:
                    extra_tags.append("FOAMY" if data["temp_type"] == "hot" else "FRESH")
                elif data["category"] == "Bold":
                    extra_tags.append("FOCUS")
                else:
                    extra_tags.append("SWEET" if "Susu" in data["name"] or "Macchiato" in data["name"] else "BALANCE")
                    
                for extra in extra_tags:
                    tag_pill2 = ctk.CTkFrame(
                        tags_frame,
                        height=28,
                        fg_color=COLOR_WHITE_MILK,
                        border_width=1,
                        border_color=COLOR_MILO,
                        corner_radius=0
                    )
                    tag_pill2.pack(side="left", padx=(0, 20)) # Gap between categories set to 20px
                    
                    tag_lbl2 = ctk.CTkLabel(
                        tag_pill2,
                        text=extra,
                        text_color=COLOR_MILO,
                        font=(self.font_family, 11, "bold"),
                        padx=10
                    )
                    tag_lbl2.pack(fill="both", expand=True)
                
                # Keep references (description hidden/removed as requested)
                self.card_widgets[i] = (card_frame, img_lbl, title_lbl, None)
                
        # Update Footer Timestamp
        now = datetime.datetime.now().strftime("%I:%M:%S %p")
        self.footer_label.configure(text=f"Diperbarui otomatis setiap 60s (Terakhir: {now})")
        print(f"UI successfully updated with weather & recommendations at {now}.")
        
    def show_error(self, message):
        """
        Shows a non-crashing error in weather boxes.
        """
        self.loc_label.configure(text="📍 Koneksi Bermasalah")
        self.temp_status_label.configure(text="Error")
        self.temp_val_label.configure(text="--.-°C")
        self.humid_status_label.configure(text="Error")
        self.humid_val_label.configure(text="--%")
        
        # Clear icon
        self.temp_icon_label.configure(image="")
        self.footer_label.configure(text="Gagal memperbarui. Klik refresh di pojok kanan atas.")
        
    def schedule_auto_refresh(self):
        # 60 seconds
        self.after(60000, self.auto_refresh)
        
    def auto_refresh(self):
        print("Executing automatic 60-second data refresh...")
        self.refresh_data_async()
        self.schedule_auto_refresh()

if __name__ == "__main__":
    app = CoffeeRecommenderApp()
    app.mainloop()
