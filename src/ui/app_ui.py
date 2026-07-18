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
        
        # Center or position window at top of screen to prevent taskbar clipping
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - 1440) // 2
        y = max(0, (screen_height - 1024) // 2 - 30)
        self.geometry(f"1440x1024+{x}+{y}")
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
        loc_icon_path = os.path.join("assets", "icons", "Location-icon.png")
        if os.path.exists(loc_icon_path):
            img_pil = load_image(loc_icon_path)
            ctk_icon = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=img_pil.size)
            self.loc_icon_label = ctk.CTkLabel(self.topbar, image=ctk_icon, text="")
            self.loc_icon_label.place(x=20, y=36)
        
        # Location Text
        self.loc_label = ctk.CTkLabel(
            self.topbar,
            text="Mendeteksi lokasi...",
            text_color=COLOR_WHITE_MILK,
            font=(self.font_family, 20, "normal"),
            anchor="w"
        )
        self.loc_label.place(x=48, y=36)
        
        # Times & Date container (on the right)
        self.date_label = ctk.CTkLabel(
            self.topbar,
            text="Mendeteksi tanggal...",
            text_color=COLOR_WHITE_MILK,
            font=(self.font_family, 20, "normal"),
            anchor="e",
            height=20
        )
        self.date_label.place(x=1344, y=20, anchor="ne")
        
        self.time_label = ctk.CTkLabel(
            self.topbar,
            text="00:00:00",
            text_color=COLOR_WHITE_MILK,
            font=(self.font_family, 20, "normal"),
            anchor="e",
            height=20
        )
        self.time_label.place(x=1344, y=51, anchor="ne")
        
        # Refresh Button (Milk White Frame, height 58, width 56, corner_radius=0)
        refresh_icon_path = os.path.join("assets", "icons", "refresh-icon.png")
        refresh_image = None
        if os.path.exists(refresh_icon_path):
            img_pil = load_image(refresh_icon_path)
            refresh_image = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=img_pil.size)
            
        self.refresh_btn = ctk.CTkButton(
            self.topbar,
            width=56,
            height=58,
            text="",
            image=refresh_image,
            fg_color=COLOR_WHITE_MILK,
            hover_color=COLOR_MILO,
            corner_radius=0,
            command=self.on_refresh_click
        )
        self.refresh_btn.place(x=1364, y=20)
        
    def setup_main_area(self):
        # 1. Dynamic Greeting Headline
        self.greeting_label = ctk.CTkLabel(
            self,
            text="Hey There",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 80, "bold"),
            anchor="center"
        )
        self.greeting_label.place(relx=0.5, y=155, anchor="center")
        
        # 2. Weather Boxes (Temperature and Humidity side by side)
        # Left Box: Temperature (transparent, 1px border, 10px padding bounds)
        self.temp_box = ctk.CTkFrame(
            self,
            width=690,
            height=124,
            fg_color="transparent",
            border_width=1,
            border_color=COLOR_MILO,
            corner_radius=0
        )
        self.temp_box.place(x=20, y=215)
        
        self.temp_icon_label = ctk.CTkLabel(self.temp_box, text="", width=35, height=35)
        self.temp_icon_label.place(x=10, y=71)
        
        self.temp_title_label = ctk.CTkLabel(
            self.temp_box,
            text="Temperature",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 31, "bold"),
            anchor="w"
        )
        self.temp_title_label.place(x=10, y=10)
        
        self.temp_status_label = ctk.CTkLabel(
            self.temp_box,
            text="Mengambil data...",
            text_color=COLOR_COOL_BLUE,
            font=(self.font_family, 19, "bold"),
            anchor="w"
        )
        self.temp_status_label.place(x=55, y=75.5)
        
        self.temp_val_label = ctk.CTkLabel(
            self.temp_box,
            text="--.-°C",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 60, "bold"),
            anchor="w"
        )
        self.temp_val_label.place(x=680, y=36, anchor="ne")
        
        self.temp_unit_label = ctk.CTkLabel(
            self.temp_box,
            text="Celsius",
            text_color=COLOR_COOL_BLUE,
            font=(self.font_family, 19, "bold"),
            anchor="w"
        )
        self.temp_unit_label.place(x=680, y=10, anchor="ne")
        
        # Right Box: Humidity (transparent, 1px border, 10px padding bounds)
        self.humid_box = ctk.CTkFrame(
            self,
            width=690,
            height=124,
            fg_color="transparent",
            border_width=1,
            border_color=COLOR_MILO,
            corner_radius=0
        )
        self.humid_box.place(x=730, y=215)
        
        # Load Humid icon (with size 26x32 next to status text)
        humid_icon_path = os.path.join("assets", "icons", "Humic-icon.png")
        if os.path.exists(humid_icon_path):
            img_pil = load_image(humid_icon_path)
            ctk_icon = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=img_pil.size)
            self.humid_icon_label = ctk.CTkLabel(self.humid_box, image=ctk_icon, text="", width=35, height=35)
            self.humid_icon_label.place(x=10, y=71)
        else:
            self.humid_icon_label = ctk.CTkLabel(self.humid_box, text="", width=35, height=35)
            self.humid_icon_label.place(x=10, y=71)
            
        self.humid_title_label = ctk.CTkLabel(
            self.humid_box,
            text="Humidity",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 31, "bold"),
            anchor="w"
        )
        self.humid_title_label.place(x=10, y=10)
        
        self.humid_status_label = ctk.CTkLabel(
            self.humid_box,
            text="Mengambil data...",
            text_color=COLOR_COOL_BLUE,
            font=(self.font_family, 19, "bold"),
            anchor="w"
        )
        self.humid_status_label.place(x=55, y=75.5)
        
        self.humid_val_label = ctk.CTkLabel(
            self.humid_box,
            text="--%",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 60, "bold"),
            anchor="w"
        )
        self.humid_val_label.place(x=680, y=36, anchor="ne")
        
        self.humid_unit_label = ctk.CTkLabel(
            self.humid_box,
            text="Percent",
            text_color=COLOR_COOL_BLUE,
            font=(self.font_family, 19, "bold"),
            anchor="w"
        )
        self.humid_unit_label.place(x=680, y=10, anchor="ne")
        
        # 3. Recommendations Title (hidden as requested)
        self.recommend_title = ctk.CTkLabel(
            self,
            text="",
            text_color=COLOR_CHOCOLATE,
            font=(self.font_family, 20, "bold"),
            anchor="w"
        )
        
        # 4. Recommendation Cards placeholders (horizontal layout, transparent, 1px border, 0 corner radius)
        self.card_x = [20, 493, 967]
        self.card_widgets = []
        
        for i in range(3):
            card = ctk.CTkFrame(
                self,
                width=453,
                height=610,
                fg_color="transparent",
                border_width=1,
                border_color=COLOR_MILO,
                corner_radius=0
            )
            card.place(x=self.card_x[i], y=355)
            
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
        self.footer_label.place(x=20, y=975)
        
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
        refresh_icon_path = os.path.join("assets", "icons", "refresh-icon.png")
        if not os.path.exists(refresh_icon_path):
            return
        
        try:
            pil_img = load_image(refresh_icon_path)
            
            def rotate_step(angle):
                if angle <= 360:
                    rotated_pil = pil_img.rotate(-angle, resample=Image.BICUBIC)
                    ctk_img = ctk.CTkImage(light_image=rotated_pil, dark_image=rotated_pil, size=pil_img.size)
                    self.refresh_btn.configure(image=ctk_img)
                    self.after(15, lambda: rotate_step(angle + 20))
                else:
                    final_ctk = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=pil_img.size)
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
            "sunny": "Sunny-icon.png",
            "cloudy": "Cloudy-icon.png",
            "rainy": "Rainy-icon.png",
            "stormy": "Rainy-icon.png",
            "snowy": "Cloudy-icon.png"
        }
        icon_file = figma_icon_map.get(w_icon_key, "Cloudy-icon.png")
        icon_path = os.path.join("assets", "icons", icon_file)
        
        if os.path.exists(icon_path):
            img_pil = load_image(icon_path)
            # Use original size of PNG to keep it proportional
            ctk_icon = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=img_pil.size)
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
        # Dynamic tags mapping in Title Case
        coffee_tags = {
            "Kopi Jahe (Ginger Coffee)": ["Focus", "Fresh", "Sweet"],
            "Hot Café Mocha": ["Sweet", "Creamy", "Foamy"],
            "Espresso Romano": ["Bold", "Focus"],
            "Flat White": ["Focus", "Fresh", "Sweet"],
            "Kopi Susu Vietnam": ["Sweet", "Foamy"],
            "Spanish Latte": ["Focus", "Fresh", "Sweet"],
            "Iced Americano": ["Focus", "Fresh"],
            "Nitro Cold Brew": ["Focus", "Fresh"],
            "Coconut Iced Coffee": ["Fresh", "Sweet"],
            "Affogato Al Caffe": ["Sweet", "Foamy"],
            "Iced Caramel Macchiato": ["Sweet", "Foamy"],
            "Cappuccino Hangat": ["Sweet", "Foamy"]
        }

        for i in range(3):
            card_frame, _, _, _ = self.card_widgets[i]
            for child in card_frame.winfo_children():
                child.destroy()
                
            if i < len(recs):
                data = recs[i]
                
                # Title
                title_lbl = ctk.CTkLabel(
                    card_frame,
                    text=data["name"],
                    text_color="#484149",
                    font=(self.font_family, 31, "bold"),
                    anchor="w",
                    width=433,
                    height=41
                )
                title_lbl.place(x=10, y=10)
                
                # Image (aspect ratio cropped to 433:400)
                img_path = os.path.join("assets", "images", data["image"])
                if os.path.exists(img_path):
                    img_pil = load_image(img_path)
                    img_pil = crop_to_aspect_ratio(img_pil, 433.33 / 400.0)
                    ctk_img = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(433, 400))
                    img_lbl = ctk.CTkLabel(card_frame, image=ctk_img, text="")
                    img_lbl.place(x=10, y=71)
                else:
                    img_lbl = None
                
                # Rating Badge (Point)
                rating_text = f"{data['rating']}/5"
                rating_badge = ctk.CTkFrame(
                    card_frame,
                    fg_color=COLOR_COOL_BLUE,
                    corner_radius=0
                )
                rating_badge.place(x=10, y=491)
                
                rating_lbl = ctk.CTkLabel(
                    rating_badge,
                    text=rating_text,
                    text_color=COLOR_WHITE_MILK,
                    font=(self.font_family, 19, "bold"),
                    height=39,
                    padx=25
                )
                rating_lbl.pack(fill="both", expand=True)
                
                # Relation (Category tags row)
                tags_frame = ctk.CTkFrame(card_frame, height=35, width=433, fg_color="transparent", corner_radius=0)
                tags_frame.place(x=10, y=550)
                
                # Determine tags dynamically
                coffee_name = data.get("name", "")
                cat_str = data.get("category", "")
                if isinstance(cat_str, list):
                    cats = [c.strip().capitalize() for c in cat_str if c.strip()]
                elif isinstance(cat_str, str):
                    cats = [c.strip().capitalize() for c in cat_str.split(",") if c.strip()]
                else:
                    cats = []
                temp_type = data.get("temp_type", "hot")
                
                tags = coffee_tags.get(coffee_name)
                if not tags:
                    tags = list(cats)
                    if cats:
                        primary_cat = cats[0]
                        if primary_cat == "Spicy":
                            tags.extend(["Focus", "Fresh"])
                        elif primary_cat == "Creamy":
                            if temp_type == "hot":
                                tags.extend(["Sweet", "Foamy"])
                            else:
                                tags.extend(["Focus", "Fresh"])
                        elif primary_cat == "Bold":
                            tags.append("Focus")
                        elif primary_cat == "Foamy":
                            if temp_type == "hot":
                                tags.append("Sweet")
                            else:
                                tags.extend(["Focus", "Fresh"])
                        elif primary_cat == "Sweet":
                            tags.append("Foamy")
                        elif primary_cat == "Fresh":
                            if "Nitro" in coffee_name or "Americano" in coffee_name:
                                tags.insert(0, "Focus")
                            else:
                                tags.append("Sweet")
                        else:
                            tags.append("Sweet" if "Susu" in coffee_name or "Macchiato" in coffee_name else "Balance")
                
                # Clean up: unique tags, limited to max 3
                seen = set()
                tags = [x for x in tags if not (x in seen or seen.add(x))][:3]
                
                for tag in tags:
                    tag_pill = ctk.CTkButton(
                        tags_frame,
                        text=tag,
                        state="disabled",
                        text_color_disabled=COLOR_MILO,
                        font=(self.font_family, 19, "normal"),
                        height=35,
                        fg_color="transparent",
                        border_width=1,
                        border_color=COLOR_MILO,
                        corner_radius=0,
                        hover=False,
                        width=0
                    )
                    tag_pill.pack(side="left", padx=(0, 15))
                    if tag_pill._text_label is not None:
                        tag_pill._text_label.configure(padx=15)
                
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
