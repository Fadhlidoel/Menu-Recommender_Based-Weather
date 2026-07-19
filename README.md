# Coffee Recommender Dashboard & Desktop App

Aplikasi rekomendasi kopi cerdas berbasis cuaca real-time yang terdiri dari **Admin Dashboard (Flask Web App)** dan **Aplikasi Desktop Client (CustomTkinter Windows App)**.

Sistem ini merekomendasikan menu kopi yang paling cocok untuk dinikmati pelanggan berdasarkan lokasi saat ini, kondisi cuaca, temperatur, dan kelembapan udara.

---

## Daftar Isi
1. [Bagaimana Program Ini Bekerja (Alur E2E)](#bagaimana-program-ini-bekerja-alur-e2e)
2. [Penjelasan Fitur](#penjelasan-fitur)
3. [Panduan Penggunaan & Instalasi](#panduan-penggunaan--instalasi)
4. [Panduan Kustomisasi Tampilan](#panduan-kustomisasi-tampilan)
5. [Ringkasan Laporan E2E Validation](#ringkasan-laporan-e2e-validation)

---

## Bagaimana Program Ini Bekerja (Alur E2E)

Program ini bekerja melalui integrasi antara Dashboard Admin, database konfigurasi JSON, dan Aplikasi Windows Desktop:

```mermaid
graph TD
    A[Admin Dashboard] -->|Simpan Konfigurasi| B[config/menu_config.json]
    C[Windows Desktop App] -->|Baca Konfigurasi| B
    C -->|Deteksi Lokasi| D[IP Geolocation API]
    C -->|Kueri Cuaca| E[Open-Meteo API]
    C -->|Evaluasi Kondisi| F[Recommender Logic]
    F -->|Cocokkan Menu & Rules| G[Tampilkan Rekomendasi Kopi]
```

1. **Dashboard Admin (Web-Based)**:
   Admin mengelola data menu kopi (nama, deskripsi, gambar, kategori, dll.) dan kriteria rekomendasi berdasarkan cuaca (rules) melalui antarmuka web. Hasil kelola ini disimpan secara langsung ke dalam file konfigurasi terpusat di [config/menu_config.json].
   
2. **Sinkronisasi Konfigurasi**:
   File [config/menu_config.json] menjadi jembatan (source of truth) antara Dashboard Admin dan Aplikasi Desktop Windows.
   
3. **Aplikasi Desktop Client (Windows App)**:
   - **Deteksi Lokasi & Cuaca**: Saat aplikasi dijalankan, aplikasi mendeteksi lokasi koordinat pengguna menggunakan IP Geolocation. Setelah koordinat ditemukan, aplikasi memanggil Open-Meteo API untuk mendapatkan suhu, kelembapan, dan kondisi cuaca real-time.
   - **Evaluasi Logika Rekomendasi**: Logika rekomendasi di [src/recommender/recommender.py] membaca file konfigurasi JSON, kemudian mencocokkan cuaca saat ini dengan aturan cuaca (Weather Rules) untuk menentukan kategori kopi (Hot/Cold) dan merekomendasikan **3 menu kopi** yang paling relevan.
   - **Rendering Display**: Aplikasi memuat detail menu beserta gambarnya (yang sudah di-crop secara otomatis agar pas dengan kartu menu) ke antarmuka CustomTkinter untuk ditampilkan kepada pengguna.

---

## Penjelasan Fitur

### 1. Admin Dashboard (Backend Flask)
* **Otentikasi Keamanan**: Dashboard diproteksi dengan password admin (`1506`) menggunakan session berbasis token.
* **Manajemen Menu Kopi (CRUD)**:
  * Tambah menu baru dengan form interaktif.
  * Upload gambar menu dengan **Auto-Cropping** otomatis ke aspek rasio ideal (433.33:400) menggunakan library Pillow.
  * Edit dan hapus data menu yang sudah ada secara real-time.
* **Manajemen Rule Cuaca (Weather Rules CRUD)**:
  * Atur kondisi cuaca target (Sunny, Cloudy, Rainy, Stormy, Snowy).
  * Atur ambang batas temperatur dan kelembapan udara.
  * Petakan menu kopi rekomendasi untuk setiap kondisi cuaca.

### 2. Aplikasi Desktop Client (Windows CustomTkinter)
* **Deteksi Cuaca Otomatis**: Mendeteksi lokasi pengguna via IP-API secara otomatis dan mengambil prakiraan cuaca dari Open-Meteo API.
* **Rekomendasi Dinamis**: Menghitung dan menyajikan secara dinamis 3 menu kopi terbaik berdasarkan temperatur dan kelembapan saat ini.
* **Kartu Menu Premium**: Kartu menu yang memuat nama kopi, rating bintang, deskripsi, kategori (Hot/Cold), dan gambar menu yang terkomposisi dengan indah.
* **Siklus Auto-Refresh**: Memperbarui informasi cuaca dan rekomendasi menu secara otomatis setiap 60 detik secara non-blocking (latar belakang) agar aplikasi tetap responsif.
* **Manual Refresh dengan Animasi**: Tombol refresh manual dengan ikon yang berputar secara dinamis saat melakukan panggilan API.
* **Tampilan Tanggal & Waktu**: Tampilan jam digital real-time dan tanggal di bagian topbar.

---

## Panduan Penggunaan & Instalasi

### Prasyarat
Pastikan Anda sudah menginstal **Python 3.10+** di sistem Windows Anda.

### Langkah 1: Setup Library & Dependencies
Buka terminal (CMD / PowerShell) di root direktori proyek, lalu jalankan perintah berikut:
```bash
pip install -r requirements.txt
```

### Langkah 2: Setup Aset Awal (Opsional - Jika diperlukan)
Jalankan script setup untuk memastikan folder aset, font (Noto Serif JP), dan ikon cuaca telah terbuat dan diunduh:
```bash
python setup_assets.py
```

### Langkah 3: Menjalankan Admin Dashboard
1. Jalankan server Flask dari terminal:
   ```bash
   python admin/app.py
   ```
2. Buka browser Anda dan akses:
   * Dashboard Admin: `http://127.0.0.1:5001/`
   * Masukkan password admin `1506` untuk masuk.

### Langkah 4: Menjalankan Aplikasi Desktop Client
Anda bisa menjalankan aplikasi menggunakan file batch atau perintah Python:
* **Via Batch File**: Klik ganda pada file [run_app.bat] di root direktori.
* **Via Terminal**: Jalankan perintah berikut:
  ```bash
  python src/main.py
  ```

---

## Panduan Kustomisasi Tampilan

Seluruh visual aplikasi, mulai dari data menu hingga skema warna UI, dapat dikustomisasi dengan mudah:

### 1. Kustomisasi Menu & Rekomendasi (Dinamis)
* **Cara Utama**: Gunakan **Admin Dashboard** (`http://127.0.0.1:5001/`) untuk menambah, mengubah, atau menghapus menu serta memetakan produk berdasarkan cuaca.
* **Cara Manual**: Anda dapat langsung mengedit file konfigurasi JSON di [config/menu_config.json]. Formatnya sangat intuitif:
  ```json
  {
    "coffees": {
      "kopi_espresso": {
        "id": "kopi_espresso",
        "name": "Espresso",
        "category": "Hot",
        "description": "Kopi pekat dengan aroma kuat.",
        "image": "assets/images/espresso.png",
        "rating": 4.8
      }
    },
    "weather_rules": {
      "sunny": {
        "rule_name": "sunny",
        "temp_min": 25.0,
        "temp_max": 45.0,
        "humidity_min": 0.0,
        "humidity_max": 100.0,
        "recommended_coffees": ["iced_americano", "iced_latte", "espresso"]
      }
    }
  }
  ```

### 2. Kustomisasi Skema Warna & Tema UI (Aplikasi Desktop)
Skema warna aplikasi diatur menggunakan konstanta warna hex di dalam file [src/ui/app_ui.py]. Anda bisa mengganti kode warna di baris berikut untuk menyesuaikan estetika visual:
```python
# Konstanta warna utama (src/ui/app_ui.py)
COLOR_WHITE_MILK = "#EFEBE0"  # Latar belakang utama aplikasi
COLOR_CHOCOLATE = "#484149"   # Warna bar bagian atas (Topbar)
COLOR_MILO = "#AD8B80"        # Warna aksen, teks penting, dan tombol
COLOR_COOL_BLUE = "#3F667E"   # Warna aksen cuaca dingin / ikon
```

### 3. Kustomisasi Tipografi & Font
Secara default, aplikasi memuat font bernuansa Jepang premium **Noto Serif JP** yang berada di direktori `assets/fonts/`.
* Jika ingin mengganti font, letakkan file `.ttf` atau `.otf` baru ke dalam folder `assets/fonts/` dan sesuaikan pemanggilan nama file font di dalam fungsi `load_fonts()` di [src/ui/app_ui.py].

### 4. Kustomisasi Resolusi & Ukuran Window
Ukuran jendela aplikasi Windows didefinisikan pada fungsi `__init__` di [src/ui/app_ui.py]:
```python
self.geometry("1440x1024+{x}+{y}")
```
Anda dapat mengubah ukuran jendela (misal ke `1280x720`) dengan mengedit parameter string geometri tersebut.

### 5. Kustomisasi Parameter Sistem (.env)
Buka file [.env] untuk menyesuaikan parameter operasional:
* `DEFAULT_LATITUDE` & `DEFAULT_LONGITUDE`: Koordinat lokasi fallback jika pendeteksian lokasi gagal.
* `DEFAULT_LOCATION_NAME`: Nama kota/lokasi default (contoh: "Jakarta, Indonesia").
* `UPDATE_INTERVAL_SECONDS`: Durasi interval pembaruan cuaca otomatis (default: `60` detik).

---

## Ringkasan Laporan E2E Validation

Kami telah menyusun laporan validasi end-to-end lengkap untuk melacak kinerja komponen dan area yang membutuhkan optimasi.

### Komponen yang Tervalidasi (100% Berfungsi) 
1. **Admin Authentication**: Login menggunakan password `1506` berfungsi dengan aman.
2. **Menu CRUD & Weather Rules CRUD**: API RESTful backend mengelola data JSON secara andal.
3. **Image Auto-Crop**: Algoritma Pillow memotong gambar ke rasio target `433.33:400` dengan sukses tanpa distorsi.
4. **Dynamic Config Loading**: Klien desktop memuat data menu secara dinamis tanpa harus di-hardcode.
5. **Weather & Geolocation Integration**: Integrasi IP-API dan Open-Meteo berjalan lancar dengan sistem penanganan error "Koneksi Bermasalah".
6. **UI Components**: Render interface sesuai desain (layout, greeting dinamis, layout grid 3 kolom).

### Isu/Celah Sistem & Prioritas Perbaikan 
Berdasarkan analisis risiko, berikut adalah beberapa hal yang perlu ditingkatkan di masa depan:
* **Sinkronisasi Real-Time (Prioritas Tinggi/P1)**: Saat ini, perubahan menu oleh admin baru terlihat di aplikasi Windows setelah diklik refresh manual atau restart aplikasi. Solusi jangka pendek: implementasi file polling setiap 5 detik.
* **Conflict Concurrent Edit (Prioritas Medium/P2)**: Tidak ada optimistik locking ketika dua admin mengedit menu yang sama secara bersamaan.
* **Config Change Detection (Prioritas Medium/P2)**: Aplikasi Windows tidak mendeteksi modifikasi manual pada file JSON di luar aplikasi secara instan.
* **Session Timeout & Audit Log (Prioritas Rendah/P4)**: Peningkatan aspek keamanan logging aktivitas admin dan pembatasan durasi sesi admin dashboard.

> [!NOTE]
> Untuk membaca detail teknis, rencana perbaikan (Implementation Roadmap), serta matriks risiko yang mendalam, silakan merujuk langsung ke file **[E2E_VALIDATION_REPORT.md](file:///D:/ME%202026/coffee-ds/E2E_VALIDATION_REPORT.md)**.

---