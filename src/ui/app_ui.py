import os
import sys
import ctypes
import datetime
import threading
import customtkinter as ctk
from PIL import Image
from dotenv import load_dotenv

# Import backend modules
from src.api.geo_api import get_current_location
from src.api.weather_api import get_weather_data
from src.recommender.recommender import get_coffee_recommendations

# Load env variables
load_dotenv()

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

class CoffeeRecommenderApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Load fonts
        self.font_family = load_fonts()
        
        # Window configuration (7-inch landscape approximate: 800x480)
        self.title("Coffee Recommender")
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
        
        # Initial loading states and widgets setup
        self.setup_left_panel()
        self.setup_right_panel()
        
        # Real-time clock loop
        self.update_time()
        
        # Initial API Data Fetch (Non-blocking)
        self.refresh_data_async()
        
        # Start Auto-refresh loop (every 60 seconds)
        self.schedule_auto_refresh()
        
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
            text="📍 Mendeteksi lokasi...",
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
        
        # Weather Icon Label
        self.weather_icon_label = ctk.CTkLabel(self.weather_box, text="")
        self.weather_icon_label.place(x=15, y=35)
            
        # Weather Temperature Label
        self.temp_label = ctk.CTkLabel(
            self.weather_box,
            text="--.-°C",
            text_color=COLOR_WHITE_MILK,
            font=(self.font_family, 26, "bold")
        )
        self.temp_label.place(x=100, y=25)
        
        # Weather description & humidity
        self.weather_desc_label = ctk.CTkLabel(
            self.weather_box,
            text="Mengambil data...\nKelembapan: --%",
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
            text="00:00:00",
            text_color=COLOR_WHITE_MILK,
            font=(self.font_family, 32, "bold")
        )
        self.time_label.pack(anchor="w")
        
        self.date_label = ctk.CTkLabel(
            self.clock_box,
            text="Mendeteksi tanggal...",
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
            command=self.refresh_data_async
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
        
        # Placeholder lists for recommendation cards
        self.card_y = [85, 210, 335]
        self.card_widgets = []
        
        # Initialize cards with loading state
        for i in range(3):
            card = ctk.CTkFrame(
                self.right_panel,
                width=440,
                height=115,
                fg_color=COLOR_WHITE_MILK,
                border_width=2,
                border_color=COLOR_MILO,
                corner_radius=10
            )
            card.place(x=20, y=self.card_y[i])
            
            # Loading text label
            lbl = ctk.CTkLabel(
                card, 
                text="Memuat rekomendasi...", 
                text_color=COLOR_CHOCOLATE,
                font=(self.font_family, 12, "italic")
            )
            lbl.place(x=20, y=45)
            
            self.card_widgets.append((card, None, None, None)) # (frame, img_lbl, title_lbl, desc_lbl)

    def update_time(self):
        # Update clock every 1 second
        now = datetime.datetime.now()
        
        days = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        months = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
        
        day_name = days[now.weekday()]
        month_name = months[now.month - 1]
        
        self.time_label.configure(text=now.strftime("%H:%M:%S"))
        self.date_label.configure(text=f"{day_name}, {now.day} {month_name} {now.year}")
        
        self.after(1000, self.update_time)

    def refresh_data_async(self):
        """
        Starts a background thread to fetch location and weather.
        """
        self.refresh_btn.configure(state="disabled", text="Memperbarui...")
        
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
                self.after(0, lambda: self.refresh_btn.configure(state="normal", text="Perbarui Data (Refresh)"))
                
        threading.Thread(target=worker, daemon=True).start()

    def update_ui_data(self, loc, weather, recs):
        """
        Updates all UI elements with actual data (runs on main thread).
        """
        # 1. Update Location Label
        self.loc_label.configure(text=f"📍 {loc['display_name']}")
        
        # 2. Update Weather Box
        self.temp_label.configure(text=f"{weather['temperature']}°C")
        self.weather_desc_label.configure(
            text=f"{weather['description']}\nKelembapan: {weather['humidity']}%"
        )
        
        # Update Weather Icon
        icon_path = os.path.join("assets", "icons", f"{weather['icon_key']}.png")
        if os.path.exists(icon_path):
            img_pil = Image.open(icon_path)
            ctk_icon = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(70, 70))
            self.weather_icon_label.configure(image=ctk_icon)
            
        # 3. Update Coffee Cards
        for i in range(3):
            # Clear old card children
            card_frame, _, _, _ = self.card_widgets[i]
            for child in card_frame.winfo_children():
                child.destroy()
                
            if i < len(recs):
                data = recs[i]
                
                # Image
                img_path = os.path.join("assets", "images", data["image"])
                if os.path.exists(img_path):
                    img_pil = Image.open(img_path)
                    ctk_img = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(80, 80))
                    img_lbl = ctk.CTkLabel(card_frame, image=ctk_img, text="")
                    img_lbl.place(x=15, y=17)
                
                # Title
                title_lbl = ctk.CTkLabel(
                    card_frame,
                    text=data["name"],
                    text_color=COLOR_CHOCOLATE,
                    font=(self.font_family, 14, "bold"),
                    anchor="w"
                )
                title_lbl.place(x=110, y=15)
                
                # Description
                desc_lbl = ctk.CTkLabel(
                    card_frame,
                    text=data["description"],
                    text_color=COLOR_CHOCOLATE,
                    font=(self.font_family, 11),
                    justify="left",
                    anchor="w",
                    wraplength=310
                )
                desc_lbl.place(x=110, y=42)
                
                # Keep references to prevent GC
                self.card_widgets[i] = (card_frame, img_lbl if os.path.exists(img_path) else None, title_lbl, desc_lbl)
                
        # 4. Update Footer timestamp
        now = datetime.datetime.now().strftime("%H:%M:%S")
        self.footer_label.configure(text=f"Diperbarui otomatis setiap 60s (Terakhir: {now})")
        print(f"UI successfully updated with weather & recommendations at {now}.")

    def show_error(self, message):
        """
        Shows a non-crashing error in the weather card.
        """
        self.loc_label.configure(text="📍 Koneksi bermasalah")
        self.weather_desc_label.configure(text=f"Error: {message}\nSilakan coba lagi.")
        self.temp_label.configure(text="--.-°C")
        
        # Clear icon
        self.weather_icon_label.configure(image="")
        
        # Update footer status
        self.footer_label.configure(text="Gagal memperbarui. Klik Refresh untuk mencoba.")

    def schedule_auto_refresh(self):
        """
        Schedules a refresh every 60 seconds.
        """
        # 60000 ms = 60 seconds
        self.after(60000, self.auto_refresh)

    def auto_refresh(self):
        """
        Fires automatic refresh, then schedules the next one.
        """
        print("Executing automatic 60-second data refresh...")
        self.refresh_data_async()
        self.schedule_auto_refresh()

if __name__ == "__main__":
    app = CoffeeRecommenderApp()
    app.mainloop()
