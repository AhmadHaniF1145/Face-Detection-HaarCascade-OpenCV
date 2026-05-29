"""
01a-haar_face_detect.py  —  Mode GAMBAR STATIS (untuk Raspberry Pi)
Face Detection menggunakan Haar Cascade Classifier (Viola-Jones)

CARA PAKAI:
  python 01a-haar_face_detect.py --image foto.jpg
  python 01a-haar_face_detect.py --image foto.jpg --scale 1.2 --neighbors 8
  python 01a-haar_face_detect.py --image foto.jpg --no-display   # headless/SSH

OUTPUT otomatis disimpan ke folder 'output/' dengan nama:
  01a_<nama_gambar>_sf<scale>_mn<neighbors>.jpg

TEKAN  Q / ESC  untuk keluar dari window preview.
"""

import cv2
import argparse
import os
import time


# ─────────────────────────────────────────────────
# 1. LOAD CASCADE
#    Memuat file XML hasil training Viola-Jones yang sudah tersedia
#    di paket OpenCV — tidak perlu download manual.
# ─────────────────────────────────────────────────
def load_cascade():
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(cascade_path)
    if face_cascade.empty():
        raise RuntimeError("[ERROR] Gagal memuat Haar Cascade. Cek instalasi OpenCV.")
    return face_cascade


# ─────────────────────────────────────────────────
# 2. DETEKSI + ANOTASI
#    Pipeline: BGR → Gray → equalizeHist → detectMultiScale → draw bbox
# ─────────────────────────────────────────────────
def detect_and_draw(img_bgr, face_cascade, scaleFactor=1.1,
                    minNeighbors=5, minSize=(30, 30)):
    # Konversi ke grayscale: Haar Cascade hanya butuh 1 channel (intensity only).
    # Mengurangi beban komputasi 3x dibanding BGR dan menghilangkan noise warna.
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    # Histogram equalization: meratakan distribusi intensitas piksel.
    # Membuat pola kontras mata-pipi lebih jelas, berguna saat pencahayaan tidak merata.
    gray = cv2.equalizeHist(gray)

    # detectMultiScale: sliding window pada image pyramid multi-skala.
    # - scaleFactor: rasio pengecilan citra tiap level piramida (>1.0)
    # - minNeighbors: min kandidat tetangga agar deteksi dianggap valid
    # - minSize: ukuran bounding box minimum yang diakui sebagai wajah
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=scaleFactor,
        minNeighbors=minNeighbors,
        minSize=minSize,
    )

    # Gambar bounding box hijau untuk setiap wajah yang terdeteksi
    for (x, y, w, h) in faces:
        cv2.rectangle(img_bgr, (x, y), (x + w, y + h), (0, 255, 0), 2)
        # Tambahkan label kecil di atas kotak
        cv2.putText(img_bgr, "Wajah", (x, y - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    return img_bgr, faces


# ─────────────────────────────────────────────────
# 3. AUTO-NAMING OUTPUT
# ─────────────────────────────────────────────────
def build_output_path(image_path, scaleFactor, minNeighbors):
    os.makedirs("output", exist_ok=True)
    base = os.path.splitext(os.path.basename(image_path))[0]
    sf_str = str(scaleFactor).replace(".", "")
    return f"output/01a_{base}_sf{sf_str}_mn{minNeighbors}.jpg"


# ─────────────────────────────────────────────────
# 4. MAIN
# ─────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="01a — Haar Cascade Face Detection (mode gambar statis)"
    )
    parser.add_argument("--image",     type=str,   required=True,  help="Path gambar input")
    parser.add_argument("--scale",     type=float, default=1.1,    help="scaleFactor (default=1.1)")
    parser.add_argument("--neighbors", type=int,   default=5,      help="minNeighbors (default=5)")
    parser.add_argument("--no-display", action="store_true",       help="Headless mode (tanpa window, untuk SSH)")
    args = parser.parse_args()

    # Load
    face_cascade = load_cascade()
    img = cv2.imread(args.image)
    if img is None:
        raise FileNotFoundError(f"[ERROR] Gambar tidak ditemukan: {args.image}")

    h_orig, w_orig = img.shape[:2]
    print(f"\n[INFO] Program : 01a-haar_face_detect.py (mode gambar statis)")
    print(f"[INFO] Gambar  : {args.image} ({w_orig}x{h_orig})")
    print(f"[INFO] Params  : scaleFactor={args.scale}, minNeighbors={args.neighbors}")

    # Deteksi + ukur waktu (50 iterasi → FPS ekuivalen)
    gray = cv2.equalizeHist(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    for _ in range(3):  # warmup
        face_cascade.detectMultiScale(gray, args.scale, args.neighbors, minSize=(30, 30))

    t0 = time.time()
    N = 50
    for _ in range(N):
        faces = face_cascade.detectMultiScale(
            gray, scaleFactor=args.scale,
            minNeighbors=args.neighbors, minSize=(30, 30))
    dt = (time.time() - t0) / N
    fps_equiv = 1.0 / dt if dt > 0 else 0

    # Anotasi
    out = img.copy()
    for (x, y, w, h) in faces:
        cv2.rectangle(out, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(out, "Wajah", (x, y - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

    info_line = f"Faces:{len(faces)} | FPS-equiv:{fps_equiv:.1f} | {dt*1000:.2f}ms/frame"
    cv2.putText(out, info_line, (10, 28),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (20, 200, 20), 2)

    # Simpan output dengan nama otomatis
    out_path = build_output_path(args.image, args.scale, args.neighbors)
    cv2.imwrite(out_path, out)

    print(f"\n[HASIL] Wajah terdeteksi : {len(faces)}")
    print(f"[HASIL] FPS ekuivalen   : {fps_equiv:.1f}  ({dt*1000:.2f} ms/frame)")
    print(f"[HASIL] Disimpan ke     : {out_path}")

    if not args.no_display:
        print("\n[INFO] Tekan Q / ESC untuk keluar dari window.")
        cv2.imshow("01a — Haar Face Detection (Static)", out)
        while True:
            key = cv2.waitKey(0) & 0xFF
            if key in (ord('q'), 27):
                break
        cv2.destroyAllWindows()
    else:
        print("[INFO] Mode headless — window tidak ditampilkan.")

    print("[INFO] Selesai.\n")


if __name__ == "__main__":
    main()
