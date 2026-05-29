#!/bin/bash
# ============================================================
#  LIST COMMAND LENGKAP — Haar Cascade di Raspberry Pi
#  IP Raspi: 192.168.110.50  |  User: ahmadhanif
#  IP Laptop: cari dengan ipconfig | findstr IPv4
# ============================================================


# ════════════════════════════════════════════════════════════
#  BAGIAN 1: SETUP AWAL
#  Jalankan SEKALI dari PowerShell laptop
# ════════════════════════════════════════════════════════════

# --- 1A. Buat folder di Raspberry Pi ---
ssh ahmadhanif@192.168.110.50 "mkdir -p /home/ahmadhanif/02-Face-Detection/output"

# --- 1B. Kirim semua file program ke Raspberry Pi ---
#     (jalankan dari folder tempat file programnya ada)
cd "C:\Users\Ahmad Hanif A.K\Documents\Raspberry-Pi-Computer-Vision\02-Face-Detection"

scp 01a-haar_face_detect.py         ahmadhanif@192.168.110.50:/home/ahmadhanif/02-Face-Detection/
scp 01b-haar_face_detect-with-resolution.py  ahmadhanif@192.168.110.50:/home/ahmadhanif/02-Face-Detection/
scp foto.jpg                         ahmadhanif@192.168.110.50:/home/ahmadhanif/02-Face-Detection/

# --- 1C. Kirim file streaming server (tetap di laptop, tapi simpan juga di sana jaga-jaga) ---
scp stream_laptop_cam.py             ahmadhanif@192.168.110.50:/home/ahmadhanif/02-Face-Detection/

# --- 1D. Install library di Raspberry Pi ---
ssh ahmadhanif@192.168.110.50 "pip install opencv-python numpy --break-system-packages"
# Kalau pip error, pakai ini:
ssh ahmadhanif@192.168.110.50 "sudo apt install python3-opencv -y"

# --- 1E. Verifikasi file sudah ada di RPi ---
ssh ahmadhanif@192.168.110.50 "ls -lh /home/ahmadhanif/02-Face-Detection/"


# ════════════════════════════════════════════════════════════
#  BAGIAN 2: MASUK KE RASPBERRY PI
#  Semua command di bawah dijalankan DI DALAM SSH / terminal RPi
# ════════════════════════════════════════════════════════════

# --- Masuk ke RPi via SSH ---
ssh ahmadhanif@192.168.110.50

# --- Masuk ke folder project (WAJIB dilakukan dulu sebelum jalankan program) ---
cd /home/ahmadhanif/02-Face-Detection

# Verifikasi sudah di folder yang benar
ls -lh


# ════════════════════════════════════════════════════════════
#  BAGIAN 3: PROGRAM 01a — SCAN GAMBAR STATIS
#  Jalankan di terminal Raspberry Pi (setelah cd ke folder)
# ════════════════════════════════════════════════════════════

# === Scan A: Default (scaleFactor=1.1, minNeighbors=5) ===
python 01a-haar_face_detect.py --image foto.jpg --no-display

# === Scan B: scaleFactor lebih besar (lebih cepat, rekall turun) ===
python 01a-haar_face_detect.py --image foto.jpg --scale 1.2 --no-display

# === Scan C: minNeighbors ketat (eliminasi false positive) ===
python 01a-haar_face_detect.py --image foto.jpg --neighbors 8 --no-display

# === Scan D: scaleFactor kecil (rekall tinggi, lebih lambat) ===
python 01a-haar_face_detect.py --image foto.jpg --scale 1.05 --no-display

# --- Lihat semua hasil output ---
ls -lh output/

# --- Lihat file hasil di RPi Connect (double-click dari file manager) ---
# Atau copy ke laptop:
# (jalankan di PowerShell laptop, bukan di SSH)
# scp -r ahmadhanif@192.168.110.50:/home/ahmadhanif/02-Face-Detection/output ./output_dari_raspi


# ════════════════════════════════════════════════════════════
#  BAGIAN 4: PROGRAM 01b — REALTIME KAMERA LAPTOP via STREAM
#
#  LANGKAH PERSIAPAN (lakukan sebelum command di bawah):
#  1. Cari IP laptop: PowerShell → ipconfig | findstr IPv4
#     Contoh hasilnya: 192.168.110.10
#  2. Buka terminal BARU di laptop (jangan tutup SSH ke RPi)
#  3. Jalankan streaming server di laptop:
#     cd "C:\Users\Ahmad Hanif A.K\Documents\Raspberry-Pi-Computer-Vision\02-Face-Detection"
#     python stream_laptop_cam.py --cam 1 --port 8080
#  4. Tunggu muncul "[SERVER] Laptop camera stream AKTIF"
#  5. Test di browser laptop: http://localhost:8080/ (harus muncul gambar kamera)
#  6. Baru jalankan command di bawah di terminal RPi (SSH)
# ════════════════════════════════════════════════════════════

# GANTI 192.168.110.10 dengan IP laptop kamu yang sebenarnya!

# === Eksperimen 1: 240p via stream ===
python 01b-haar_face_detect-with-resolution.py --res 240p --scale 1.1 --neighbors 5 --cam http://192.168.110.10:8080/stream

# === Eksperimen 2: 360p via stream (resolusi naik) ===
python 01b-haar_face_detect-with-resolution.py --res 360p --scale 1.1 --neighbors 5 --cam http://192.168.110.10:8080/stream

# === Eksperimen 3: 360p scaleFactor=1.2 (lebih cepat, rekall turun) ===
python 01b-haar_face_detect-with-resolution.py --res 360p --scale 1.2 --neighbors 5 --cam http://192.168.110.10:8080/stream

# === Eksperimen 4: 360p minNeighbors=8 (lebih ketat, FP turun) ===
python 01b-haar_face_detect-with-resolution.py --res 360p --scale 1.1 --neighbors 8 --cam http://192.168.110.10:8080/stream

# === Eksperimen 5: 720p via stream (resolusi tinggi, FPS turun) ===
python 01b-haar_face_detect-with-resolution.py --res 720p --scale 1.1 --neighbors 5 --cam http://192.168.110.10:8080/stream

# === Eksperimen 6: 480p via stream (resolusi menengah) ===
python 01b-haar_face_detect-with-resolution.py --res 480p --scale 1.1 --neighbors 5 --cam http://192.168.110.10:8080/stream

# Tekan S untuk screenshot saat program jalan
# Tekan Q untuk keluar


# ════════════════════════════════════════════════════════════
#  BAGIAN 5: LIHAT HASIL SCREENSHOT
# ════════════════════════════════════════════════════════════

# Cek semua file yang tersimpan
ls -lh output/

# Contoh nama file output:
# output/01a_foto_sf11_mn5.jpg           <- hasil scan gambar statis
# output/01a_foto_sf12_mn5.jpg           <- scan dengan scale 1.2
# output/01b_360p_sf11_mn5_001.jpg       <- screenshot webcam 360p
# output/01b_720p_sf11_mn5_001.jpg       <- screenshot webcam 720p

# Copy semua hasil dari RPi ke laptop (jalankan di PowerShell laptop):
# scp -r ahmadhanif@192.168.110.50:/home/ahmadhanif/02-Face-Detection/output ./output_raspi


# ════════════════════════════════════════════════════════════
#  REFERENSI CEPAT — COMMAND SATU BARIS
# ════════════════════════════════════════════════════════════

# Masuk RPi + langsung ke folder:
# ssh ahmadhanif@192.168.110.50 && cd /home/ahmadhanif/02-Face-Detection

# Jalankan 01a (scan foto langsung dari SSH tanpa masuk shell):
# ssh ahmadhanif@192.168.110.50 "cd /home/ahmadhanif/02-Face-Detection && python 01a-haar_face_detect.py --image foto.jpg --no-display"

# Jalankan streaming server laptop (satu command):
# cd "C:\Users\Ahmad Hanif A.K\Documents\Raspberry-Pi-Computer-Vision\02-Face-Detection" && python stream_laptop_cam.py --cam 1
