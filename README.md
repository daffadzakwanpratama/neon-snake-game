# 🐍 Neon Snake - Premium Desktop Game

Game **Ular (Snake Game)** modern dengan visual premium bertema **Neon Dark Mode**, pergerakan super lancar **60 FPS**, efek guncangan layar (*screen shake*), sistem partikel (*particle system*), serta kontrol presisi tinggi bebas dari bug *self-collision*.

---

## ✨ Fitur Utama

- **Lancar & Bebas Lag (60 FPS)**: Menggunakan optimasi rendering frame rate Pygame yang terpisah dari gameplay ticks.
- **Efek Partikel Spektakuler**: Efek partikel neon ketika memakan makanan biasa, makanan emas (*Golden Food*), atau saat *Game Over*.
- **Screen Shake (Guncangan Layar)**: Menambah sensasi taktil saat ular memakan makanan atau menabrak dinding.
- **Kontrol Bebas Bug**: Fitur *Input Queue* mencegah kegagalan kontrol ketika tombol ditekan berturut-turut dengan sangat cepat.
- **Sistem Tingkat Kesulitan**: Pilihan tingkat kesulitan (Easy, Normal, Hard) yang menyesuaikan kecepatan ular dan kelipatan skor.
- **High Score Terintegrasi**: Menyimpan skor tertinggi secara otomatis ke dalam file `highscores.json`.

---

## 🚀 Cara Menjalankan Game

### 1. Prasyarat
Pastikan Anda sudah menginstal **Python (versi 3.8 ke atas)** di komputer Anda.

### 2. Menginstal Dependensi
Buka terminal/Command Prompt di folder `snake-game` ini, lalu jalankan perintah berikut untuk menginstal **Pygame**:
```bash
pip install -r requirements.txt
```

### 3. Memulai Game
Jalankan file `game.py` dengan perintah berikut:
```bash
python game.py
```

---

## 🎮 Kontrol Permainan

- **Arah Gerak**: Gunakan tombol panah keyboard (**Tombol Panah Atas / Bawah / Kiri / Kanan**) untuk mengontrol ular.
- **Jeda (Pause)**: Tekan tombol **ESC** atau **P** saat bermain untuk menjeda. Tekan tombol yang sama atau **SPACE** untuk melanjutkan kembali.
- **Navigasi Menu**: Gunakan tombol **Tombol Panah Atas / Bawah** untuk memilih tingkat kesulitan, lalu tekan **ENTER** atau **SPACE** untuk memilih/memulai.
- **Navigasi Game Over**: Tekan **ENTER** atau **SPACE** untuk bermain kembali, atau tekan tombol **M** untuk kembali ke Menu Utama.

---

## 🛠️ Detail Teknis & Optimasi

- **Logika Tick Independen**: Frame rate visual berjalan konstan di 60 FPS untuk partikel, pulsing glow, dan screen shake. Logika pergerakan ular (grid update) berjalan secara independen (8 TPS untuk Easy, 12 TPS untuk Normal, 18 TPS untuk Hard). Hal ini menjamin performa tanpa stuttering.
- **Format Penyimpanan JSON**: Skor tertinggi disimpan dalam bentuk berstruktur JSON pada direktori game sehingga aman dari kehilangan data saat aplikasi ditutup.

---

## 🤖 Pembangunan Berbasis AI (AI-Assisted Development)

Proyek mini ini dibangun **100% menggunakan teknologi AI (Artificial Intelligence)** melalui asisten pemrograman cerdas **Antigravity (Google DeepMind)** berdasarkan konsep arahan, desain antarmuka, dan instruksi fitur dari pemilik repositori. 

Penggunaan AI dalam proyek ini mencakup:
- **Konsep Arsitektur Game**: Penerapan pola jam terpisah untuk memisahkan *rendering graphics frame rate* (60 FPS) dengan *gameplay tick rate* (gerakan ular) guna menjamin performa ultra-lancar bebas lag.
- **Penyelesaian Bug Kontrol**: Pembuatan sistem *Input Queue* logis untuk mengatasi masalah umum *self-collision* pada game ular tradisional.
- **Penyusunan Kode & Estetika**: Penulisan seluruh skrip Python, logika partikel, rumus guncangan layar, serta dokumentasi ini secara instan dan siap pakai.

Ini adalah contoh nyata bagaimana kolaborasi erat antara **Manusia (sebagai Konseptor/Prompt Engineer)** dan **AI (sebagai Co-pilot Pemrograman)** dapat mempercepat pembuatan perangkat lunak berkualitas tinggi!

