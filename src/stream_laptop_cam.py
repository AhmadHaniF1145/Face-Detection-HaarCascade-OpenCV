"""
stream_laptop_cam.py  —  JALANKAN DI LAPTOP (Windows)
Mengubah webcam laptop menjadi MJPEG streaming server.
Raspberry Pi bisa akses stream ini via URL.

CARA PAKAI:
  python stream_laptop_cam.py
  python stream_laptop_cam.py --cam 1 --port 8080 --quality 80

Setelah jalan, akses dari Raspberry Pi:
  http://<IP_LAPTOP>:<PORT>/stream

Cari IP laptop kamu:
  PowerShell: ipconfig | findstr IPv4
  Cari yang WiFi / Ethernet (192.168.xxx.xxx)

TEKAN  Ctrl+C  untuk berhenti.
"""

import cv2
import argparse
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer


# ─── Shared frame antara capture thread dan HTTP server ───
frame_lock    = threading.Lock()
latest_frame  = None
stream_active = True


# ─────────────────────────────────────────────────
# CAPTURE THREAD — baca frame dari kamera terus-menerus
# ─────────────────────────────────────────────────
def capture_loop(cam_index, quality):
    global latest_frame, stream_active

    cap = cv2.VideoCapture(cam_index)
    if not cap.isOpened():
        print(f"[ERROR] Kamera index {cam_index} tidak bisa dibuka.")
        print("[TIPS]  Coba ganti --cam 0 atau --cam 1")
        stream_active = False
        return

    actual_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    actual_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print(f"[INFO] Kamera index {cam_index} terbuka — resolusi {actual_w}x{actual_h}")

    encode_params = [cv2.IMWRITE_JPEG_QUALITY, quality]

    while stream_active:
        ret, frame = cap.read()
        if not ret:
            time.sleep(0.01)
            continue
        # Encode ke JPEG
        _, jpg = cv2.imencode('.jpg', frame, encode_params)
        with frame_lock:
            latest_frame = jpg.tobytes()

    cap.release()
    print("[INFO] Kamera dilepas.")


# ─────────────────────────────────────────────────
# HTTP HANDLER — kirim MJPEG stream ke klien (Raspberry Pi)
# ─────────────────────────────────────────────────
class MJPEGHandler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        # Suppress request spam di console
        pass

    def do_GET(self):
        global latest_frame

        if self.path == '/stream':
            self.send_response(200)
            self.send_header('Content-Type',
                             'multipart/x-mixed-replace; boundary=frame')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Pragma', 'no-cache')
            self.end_headers()

            print(f"[CLIENT] Raspi {self.client_address[0]} terhubung ke /stream")
            try:
                while stream_active:
                    with frame_lock:
                        frame = latest_frame
                    if frame is None:
                        time.sleep(0.01)
                        continue
                    # Format boundary yang kompatibel dengan OpenCV FFMPEG
                    msg = (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n'
                           b'Content-Length: ' + str(len(frame)).encode() + b'\r\n'
                           b'\r\n' + frame + b'\r\n')
                    self.wfile.write(msg)
                    time.sleep(0.033)  # ~30 fps
            except (BrokenPipeError, ConnectionResetError):
                print(f"[CLIENT] Raspi {self.client_address[0]} terputus.")

        elif self.path == '/':
            # Status page — buka di browser untuk cek server aktif
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            html = b"""<html><body>
            <h2>Laptop Camera Stream Server</h2>
            <p>Stream aktif di: <a href="/stream">/stream</a></p>
            <img src="/stream" width="480"/>
            </body></html>"""
            self.wfile.write(html)
        else:
            self.send_response(404)
            self.end_headers()


# ─────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="stream_laptop_cam — MJPEG streaming server dari webcam laptop"
    )
    parser.add_argument("--cam",     type=int, default=1,    help="Index kamera laptop (default=1)")
    parser.add_argument("--port",    type=int, default=8080, help="Port HTTP server (default=8080)")
    parser.add_argument("--quality", type=int, default=80,   help="JPEG quality 1-100 (default=80)")
    args = parser.parse_args()

    global stream_active

    # Mulai capture thread
    cap_thread = threading.Thread(
        target=capture_loop, args=(args.cam, args.quality), daemon=True)
    cap_thread.start()

    # Tunggu frame pertama tersedia
    print("[INFO] Menunggu frame dari kamera...")
    timeout = 5
    t0 = time.time()
    while latest_frame is None and time.time() - t0 < timeout:
        time.sleep(0.1)
    if latest_frame is None:
        print("[ERROR] Kamera tidak merespons dalam 5 detik. Keluar.")
        stream_active = False
        return

    # Mulai HTTP server
    server = HTTPServer(('0.0.0.0', args.port), MJPEGHandler)
    print(f"\n[SERVER] Laptop camera stream AKTIF")
    print(f"[SERVER] Buka di browser untuk test: http://localhost:{args.port}/")
    print(f"[SERVER] URL untuk Raspberry Pi:")
    print(f"         http://<IP_LAPTOP>:{args.port}/stream")
    print(f"\n[TIPS] Cari IP laptop: PowerShell → ipconfig | findstr IPv4")
    print(f"[INFO] Tekan Ctrl+C untuk berhenti\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] Server dihentikan.")
        stream_active = False
        server.server_close()


if __name__ == "__main__":
    main()