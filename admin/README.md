# Admin Dashboard

Direktori ini berisi backend Flask dan frontend web untuk dashboard admin.

## Fitur Utama
1. **CRUD Menu Kopi**: Tambah, ubah, hapus menu (id, nama, deskripsi, suhu, gambar, rating, kategori).
2. **Upload Gambar**: Upload gambar menu dan otomatis crop rasio agar sesuai kebutuhan aplikasi.
3. **Konfigurasi Rule Cuaca**: Kelola kondisi cuaca, temperatur, kelembapan, dan daftar rekomendasi menu.
4. **Password Validation**: Akses dashboard dikunci password admin (`1506`) sebelum data dapat dikelola.
5. **UI Minimalist**: Tampilan sederhana, warna tidak terlalu terang, proporsi teks/tombol nyaman dibaca.

## Struktur
- `app.py`: Backend API + route halaman dashboard.
- `templates/index.html`: Halaman dashboard admin.
- `static/styles.css`: Styling UI dashboard.
- `static/app.js`: Integrasi frontend dengan API backend.

## Cara Menjalankan
1. Dari root project, install dependency:
   ```bash
   pip install -r requirements.txt
   ```
2. Jalankan server admin:
   ```bash
   python admin/app.py
   ```
3. Buka browser:
   - Dashboard admin: `http://127.0.0.1:5001/`
   - Health check API: `http://127.0.0.1:5001/api/health`

## Cara Melihat Dashboard Admin
1. Buka `http://127.0.0.1:5001/`.
2. Masukkan password admin `1506`, lalu klik **Verifikasi**.
3. Setelah status **Akses terverifikasi**, gunakan:
   - Form **Kelola Menu Kopi** untuk CRUD menu dan upload gambar.
   - Form **Konfigurasi Cuaca** untuk menambah/mengubah rule rekomendasi cuaca.
