# Analisis Prioritas Pengerjaan Task (Beads)

Berdasarkan analisis grafik dependensi (*dependency graph*) dari task-task yang ada di sistem pelacakan issue **beads (bd)**, berikut adalah urutan prioritas pengerjaannya.

## Ringkasan Prioritas Utama

> [!IMPORTANT]
> Task **pertama** yang harus dikerjakan secara mutlak adalah **coffee-ds-g49** (**Migrasi Menu Kopi ke Data Store Dinamis (JSON)**). 
> 
> Task ini adalah satu-satunya task yang saat ini berstatus **Ready** (tidak memiliki dependensi/blocker aktif) dan memblokir seluruh alur pengerjaan task lainnya.

---

## Alur Ketergantungan Task (Dependency Graph)

Berikut adalah visualisasi urutan pengerjaan berdasarkan hubungan pemblokiran antar-task:

```mermaid
graph TD
    coffee-ds-g49["1. coffee-ds-g49 (Migrasi Menu Kopi ke JSON) [READY]"] --> coffee-ds-0be["2a. coffee-ds-0be (Pembuatan Backend Web Server)"]
    coffee-ds-g49 --> coffee-ds-9r4["2b. coffee-ds-9r4 (Integrasi Desktop CustomTkinter)"]
    
    coffee-ds-0be --> coffee-ds-07v["3a. coffee-ds-07v (Pembuatan Frontend UI Admin)"]
    coffee-ds-0be --> coffee-ds-1zu["3b. coffee-ds-1zu (REST API Upload & Crop Gambar)"]
    coffee-ds-0be --> coffee-ds-3eu["4a. coffee-ds-3eu (Keamanan Password Admin)"]
    
    coffee-ds-07v --> coffee-ds-3eu
    coffee-ds-07v --> coffee-ds-b87["4b. coffee-ds-b87 (Integrasi Cropper Gambar Frontend)"]
    
    coffee-ds-1zu --> coffee-ds-b87
    
    coffee-ds-9r4 --> coffee-ds-9k6["5. coffee-ds-9k6 (Pengujian End-to-End)"]
    coffee-ds-3eu --> coffee-ds-9k6
    coffee-ds-b87 --> coffee-ds-9k6
    
    style coffee-ds-g49 fill:#1b5e20,stroke:#81c784,stroke-width:2px,color:#fff
```

---

## Urutan Pengerjaan Detail (Fase Demi Fase)

### **Fase 1: Fondasi Data Store (Mulai di Sini)**
*   **[coffee-ds-g49] Migrasi Menu Kopi ke Data Store Dinamis (JSON)**
    *   *Status*: **Ready**
    *   *Kenapa*: Memindahkan data hardcoded ke JSON. Task ini memblokir pengerjaan backend server (`coffee-ds-0be`) dan integrasi desktop (`coffee-ds-9r4`).

### **Fase 2: Integrasi Desktop & Dasar Backend (Paralel)**
Setelah Fase 1 selesai, Anda dapat mengerjakan dua task berikut secara paralel:
*   **[coffee-ds-9r4] Integrasi Aplikasi Desktop CustomTkinter dengan Data Store Dinamis**
*   **[coffee-ds-0be] Pembuatan Backend Web Server untuk Admin Dashboard**
    *   *Kenapa*: Backend ini sangat krusial karena memblokir seluruh fitur dashboard (UI, API upload, dan keamanan).

### **Fase 3: Pengembangan Fitur Dashboard & API (Paralel)**
Setelah backend (`coffee-ds-0be`) selesai, fitur-fitur web admin berikut dapat mulai dikerjakan:
*   **[coffee-ds-07v] Pembuatan Frontend UI untuk Admin Dashboard**
*   **[coffee-ds-1zu] Implementasi REST API Upload & Crop Gambar Menu**

### **Fase 4: Integrasi Lanjutan & Keamanan Dashboard**
Setelah UI Frontend dan API upload dasar selesai:
*   **[coffee-ds-3eu] Implementasi Keamanan Password Bersama pada Admin Dashboard**
    *   *Syarat*: Butuh UI (`coffee-ds-07v`) dan Backend (`coffee-ds-0be`) selesai.
*   **[coffee-ds-b87] Integrasi Komponen Cropper Gambar Interaktif pada Frontend Admin**
    *   *Syarat*: Butuh UI (`coffee-ds-07v`) dan API Upload (`coffee-ds-1zu`) selesai.

### **Fase 5: Pengujian Akhir**
*   **[coffee-ds-9k6] Pengujian End-to-End Dashboard Admin dan Aplikasi Desktop**
    *   *Syarat*: Seluruh sistem (Desktop, Keamanan Admin, Cropper Gambar) harus sudah terintegrasi penuh.
