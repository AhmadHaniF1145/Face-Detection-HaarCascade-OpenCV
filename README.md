# Face Detection using Haar Cascade Classifier (Viola-Jones)

[![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.10-green?logo=opencv)](https://opencv.org/)
[![Raspberry Pi](https://img.shields.io/badge/Raspberry%20Pi-4B-red?logo=raspberry-pi)](https://www.raspberrypi.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

This repository implements **real-time Face Detection** on **Raspberry Pi 4B** using the classical **Haar Cascade Classifier (Viola-Jones, 2001)** algorithm via OpenCV. The project benchmarks detection accuracy and performance (FPS) across multiple input resolutions and hyperparameter combinations (`scaleFactor`, `minNeighbors`).

## 🚀 Technical Highlights
* **Classical CV Pipeline**: BGR → Grayscale → Histogram Equalization → `detectMultiScale` → Bounding Box Annotation.
* **Hyperparameter Sweep**: Systematic evaluation of `scaleFactor` (1.05, 1.1, 1.2) and `minNeighbors` (5, 8) to study precision-recall trade-off.
* **Resolution Benchmark**: FPS-equivalent measurement across **240p, 360p, 480p, 720p** for embedded performance profiling.
* **Headless-Ready**: `--no-display` flag for SSH/remote operation on Raspberry Pi without GUI.
* **Network Streaming**: Companion `stream_laptop_cam.py` enables MJPEG streaming from laptop webcam to Raspberry Pi for distributed testing.

## 📁 Project Structure
```
02-Face-Detection-HaarCascade/
├── src/
│   ├── 01a-haar_face_detect.py                  # Mode statis (single image + FPS benchmark)
│   ├── 01b-haar_face_detect-with-resolution.py  # Mode streaming multi-resolusi
│   └── stream_laptop_cam.py                     # MJPEG server (laptop → RPi)
├── data/
│   └── foto.jpg                                 # Sample test image
├── output/                                      # Hasil deteksi (sample terpilih)
├── docs/
│   ├── Laporan_Face_Detection.pdf               # Laporan teknis lengkap
│   ├── PPT_Face_Detection.pptx                  # Slide presentasi
│   └── COMMANDS_RASPI.sh                        # Cheat sheet command Raspberry Pi
├── requirements.txt
└── README.md
```

## ⚙️ Installation
```bash
# Clone repo
git clone https://github.com/AhmadHaniF1145/Face-Detection-HaarCascade-OpenCV.git
cd Face-Detection-HaarCascade-OpenCV

# Install dependencies
pip install -r requirements.txt
```

## ▶️ Usage

### Mode 1 — Static Image Detection (Benchmark)
```bash
# Default params (scaleFactor=1.1, minNeighbors=5)
python src/01a-haar_face_detect.py --image data/foto.jpg

# Custom hyperparameters
python src/01a-haar_face_detect.py --image data/foto.jpg --scale 1.2 --neighbors 8

# Headless mode (Raspberry Pi via SSH)
python src/01a-haar_face_detect.py --image data/foto.jpg --no-display
```

### Mode 2 — Live Stream Multi-Resolution
```bash
# Local USB camera (320p)
python src/01b-haar_face_detect-with-resolution.py --res 320p --cam 0

# Network stream dari laptop
python src/01b-haar_face_detect-with-resolution.py --res 720p --cam http://192.168.x.x:8080/stream
```

### Mode 3 — Laptop Camera Server (run di laptop)
```bash
python src/stream_laptop_cam.py
# Stream tersedia di http://<IP-laptop>:8080/stream
```

## 📊 Experimental Results

### Hyperparameter Sweep (Static Image, `foto.jpg`)
| `scaleFactor` | `minNeighbors` | Output File | Karakteristik |
|:---:|:---:|:---|:---|
| 1.05 | 5  | `01a_foto_sf105_mn5.jpg` | Akurat, lambat (piramida halus) |
| **1.10** | **5**  | `01a_foto_sf11_mn5.jpg`  | **Default - balance terbaik** |
| 1.10 | 8  | `01a_foto_sf11_mn8.jpg`  | Lebih selektif, kurangi false positive |
| 1.20 | 5  | `01a_foto_sf12_mn5.jpg`  | Cepat, mungkin miss face kecil |

### Resolution Benchmark (Stream `sf=1.1`, `mn=5`)
| Resolusi | Output File | Catatan FPS RPi 4B |
|:---:|:---|:---|
| 240p  | `01b_240p_sf11_mn5_001.jpg` | Tertinggi, akurasi turun |
| 360p  | `01b_360p_sf11_mn5_001.jpg` | Sweet spot embedded |
| 480p  | `01b_480p_sf11_mn5_001.jpg` | Balanced |
| 720p  | `01b_720p_sf11_mn5_001.jpg` | Akurat, FPS rendah |

## 🎨 Visual Results

### 🖼️ Static Image Detection — Default Parameters
**Input**
![Input Image](data/foto.jpg)

**Output (`sf=1.1`, `mn=5`)**
![Static Default](output/01a_foto_sf11_mn5.jpg)

---

### 🔬 Hyperparameter Comparison
| `sf=1.05, mn=5` | `sf=1.1, mn=8` | `sf=1.2, mn=5` |
|:---:|:---:|:---:|
| ![sf105](output/01a_foto_sf105_mn5.jpg) | ![sf11mn8](output/01a_foto_sf11_mn8.jpg) | ![sf12](output/01a_foto_sf12_mn5.jpg) |

---

### 📐 Multi-Resolution Live Stream
| 240p | 360p |
|:---:|:---:|
| ![240p](output/01b_240p_sf11_mn5_001.jpg) | ![360p](output/01b_360p_sf11_mn5_001.jpg) |

| 480p | 720p |
|:---:|:---:|
| ![480p](output/01b_480p_sf11_mn5_001.jpg) | ![720p](output/01b_720p_sf11_mn5_001.jpg) |

## 🎥 Video Demonstration
Click thumbnail untuk technical walkthrough dan live demo di Raspberry Pi:

[![Watch the video](https://img.youtube.com/vi/8dCNzLwF9zs/maxresdefault.jpg)](https://youtu.be/8dCNzLwF9zs)

## 📄 Project Documentation
* 📑 **[Technical Report (PDF)](docs/Laporan_Face_Detection.pdf)** — Metodologi, dasar teori Viola-Jones, dan analisis hasil eksperimen.
* 📊 **[Presentation Slides (PPTX)](docs/PPT_Face_Detection.pptx)** — Visual summary pipeline & benchmark.
* 🐚 **[Raspberry Pi Cheat Sheet](docs/COMMANDS_RASPI.sh)** — Shell commands untuk deployment.

## 🔧 Hardware & Stack
| Component | Spec |
|:---|:---|
| **SBC** | Raspberry Pi 4B (4GB RAM) |
| **OS** | Raspberry Pi OS Bookworm (64-bit) |
| **Python** | 3.11+ |
| **OpenCV** | 4.10 (pre-bundled `haarcascade_frontalface_default.xml`) |
| **Camera** | USB Webcam / IP Stream (MJPEG) |

## 📚 Reference
> Viola, P., & Jones, M. (2001). *Rapid Object Detection using a Boosted Cascade of Simple Features*. CVPR 2001.

---
**Author**: Ahmad Hanif Abiyyu Khrisna
**Institution**: Electronic Engineering Polytechnic Institute of Surabaya (PENS)
**Course**: Pengolahan Citra Digital — Week 10
