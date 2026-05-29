"""
01b-haar_face_detect-with-resolution.py  —  Mode WEBCAM REAL-TIME
Face Detection dengan kontrol resolusi — Haar Cascade Classifier (Viola-Jones)

Bisa dipakai dua mode kamera:
  A) Kamera lokal (laptop/USB):    --cam 1
  B) Stream dari laptop (via URL): --cam http://192.168.110.10:8080/stream

CARA PAKAI:
  # Kamera lokal
  python 01b-haar_face_detect-with-resolution.py --res 360p --cam 1

  # Kamera laptop via stream ke Raspberry Pi
  python 01b-haar_face_detect-with-resolution.py --res 360p --cam http://192.168.110.10:8080/stream

SHORTCUT KEYBOARD:
  S        -> Screenshot -> output/01b_<res>_sf<sf>_mn<mn>_<nomor>.jpg
  Q / ESC  -> Keluar program

RESOLUSI: 120p, 240p, 360p, 480p, 720p, 1080p
"""

import cv2
import argparse
import os
import time

RESOLUSI = {
    "120p":  (160, 120),
    "240p":  (320, 240),
    "360p":  (480, 360),
    "480p":  (640, 480),
    "720p":  (1280, 720),
    "1080p": (1920, 1080),
}


def load_cascade():
    path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    cascade = cv2.CascadeClassifier(path)
    if cascade.empty():
        raise RuntimeError("[ERROR] Gagal memuat Haar Cascade.")
    return cascade


def detect_and_draw(frame, cascade, scaleFactor, minNeighbors):
    # BGR ke grayscale: Haar Cascade hanya butuh 1 channel intensity.
    # Mengurangi komputasi 3x dibanding BGR.
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # equalizeHist: normalisasi kontras agar pola mata-pipi konsisten
    # terdeteksi meskipun pencahayaan tidak merata.
    gray = cv2.equalizeHist(gray)

    # detectMultiScale: sliding window pada image pyramid multi-skala.
    # scaleFactor  = rasio pengecilan tiap level piramida (> 1.0)
    # minNeighbors = threshold validasi kandidat tetangga
    # minSize      = ukuran minimum bounding box yang diterima
    faces = cascade.detectMultiScale(
        gray,
        scaleFactor=scaleFactor,
        minNeighbors=minNeighbors,
        minSize=(30, 30),
    )

    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, "Wajah", (x, y - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1)

    return frame, faces


def build_save_path(res_label, scaleFactor, minNeighbors, counter):
    os.makedirs("output", exist_ok=True)
    sf_str = str(scaleFactor).replace(".", "")
    return f"output/01b_{res_label}_sf{sf_str}_mn{minNeighbors}_{counter:03d}.jpg"


def open_camera(cam_arg):
    if cam_arg.startswith("http"):
        print(f"[INFO] Mode stream URL: {cam_arg}")
        cap = cv2.VideoCapture(cam_arg)
        is_url = True
    else:
        idx = int(cam_arg)
        print(f"[INFO] Mode kamera lokal, index {idx}")
        cap = cv2.VideoCapture(idx)
        is_url = False

    if not cap.isOpened():
        raise RuntimeError(f"[ERROR] Tidak bisa membuka kamera: {cam_arg}")

    return cap, is_url


def main():
    parser = argparse.ArgumentParser(
        description="01b -- Haar Cascade Face Detection (webcam + resolusi)"
    )
    parser.add_argument("--res",       type=str,   default="480p",
                        help="Resolusi target: 120p/240p/360p/480p/720p/1080p")
    parser.add_argument("--scale",     type=float, default=1.1,
                        help="scaleFactor (default=1.1)")
    parser.add_argument("--neighbors", type=int,   default=5,
                        help="minNeighbors (default=5)")
    parser.add_argument("--cam",       type=str,   default="0",
                        help="Index kamera (0/1) ATAU URL stream (http://...)")
    args = parser.parse_args()

    if args.res not in RESOLUSI:
        print(f"[ERROR] Resolusi tidak dikenali. Pilih: {list(RESOLUSI.keys())}")
        return

    target_w, target_h = RESOLUSI[args.res]
    cascade = load_cascade()
    cap, is_url = open_camera(args.cam)

    if not is_url:
        # Kamera lokal: request resolusi ke hardware driver.
        # CAP_PROP_FRAME_WIDTH/HEIGHT hanya "request" -- driver bisa abaikan
        # jika resolusi tidak didukung hardware.
        cap.set(cv2.CAP_PROP_FRAME_WIDTH,  target_w)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, target_h)
        actual_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        resize_needed = False
    else:
        # Stream URL: resolusi tidak bisa dikontrol dari sisi penerima.
        # Frame akan di-resize manual ke resolusi target di sini.
        actual_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        resize_needed = True

    print(f"\n[INFO] Program  : 01b (webcam/stream + resolusi)")
    print(f"[INFO] Resolusi : target {target_w}x{target_h}", end="")
    if is_url:
        print(f" (frame akan di-resize dari stream {actual_w}x{actual_h})")
    else:
        print(f" | aktual {actual_w}x{actual_h}")
    print(f"[INFO] Params   : scaleFactor={args.scale}, minNeighbors={args.neighbors}")
    print(f"[INFO] Kamera   : {args.cam}")
    print(f"\n[KEY]  S        = Screenshot ke output/")
    print(f"[KEY]  Q / ESC  = Keluar\n")

    frame_count  = 0
    shot_counter = 0
    t0           = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            if is_url:
                print("[WARN] Stream terputus, retry...")
                time.sleep(0.5)
                continue
            print("[WARN] Gagal baca frame.")
            break

        frame_count += 1

        # Untuk stream URL: resize manual ke resolusi target
        # Ini yang memungkinkan simulasi "resolusi berbeda" dari kamera yang sama
        if resize_needed:
            frame = cv2.resize(frame, (target_w, target_h))

        frame, faces = detect_and_draw(frame, cascade, args.scale, args.neighbors)

        elapsed = time.time() - t0
        fps = frame_count / elapsed if elapsed > 0 else 0

        # Overlay baris 1: resolusi + params
        cv2.putText(frame,
                    f"Res:{target_w}x{target_h}  sf={args.scale}  mn={args.neighbors}",
                    (10, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 0), 1)
        # Overlay baris 2: hasil deteksi + FPS
        cv2.putText(frame,
                    f"Faces:{len(faces)}  |  FPS:{fps:.1f}",
                    (10, 46), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (20, 200, 20), 2)
        # Overlay bawah: shortcut hint
        cv2.putText(frame,
                    "S=Screenshot  Q=Keluar",
                    (10, target_h - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)

        if is_url:
            cv2.putText(frame, "SRC: Laptop Stream", (target_w - 200, 22),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 255), 1)

        cv2.imshow(f"01b [{args.res}] {'[STREAM]' if is_url else '[LOCAL]'}", frame)

        key = cv2.waitKey(1) & 0xFF

        if key in (ord('s'), ord('S')):
            shot_counter += 1
            save_path = build_save_path(args.res, args.scale, args.neighbors, shot_counter)
            cv2.imwrite(save_path, frame)
            print(f"[SS] #{shot_counter} -> {save_path}  (Faces={len(faces)}, FPS={fps:.1f})")

        elif key in (ord('q'), ord('Q'), 27):
            break

    cap.release()
    cv2.destroyAllWindows()

    total = time.time() - t0
    print(f"\n[RINGKASAN] {target_w}x{target_h} | sf={args.scale} mn={args.neighbors}")
    print(f"[RINGKASAN] Frame:{frame_count} | Durasi:{total:.1f}s | FPS:{frame_count/total:.1f}")
    print(f"[RINGKASAN] Screenshots: {shot_counter} file di output/")
    print("[INFO] Selesai.\n")


if __name__ == "__main__":
    main()
