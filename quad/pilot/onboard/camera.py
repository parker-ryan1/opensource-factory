"""Runs on the drone's Raspberry Pi. Gives the newest picture to one ground computer: http://DRONE:8080/photo.jpg"""
import io, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from picamera2 import Picamera2

GROUND = sys.argv[1]; cam = Picamera2(); cam.configure(cam.create_still_configuration(main={'size': (1024, 768)}, buffer_count=2)); cam.start(); time.sleep(1)
try: cam.set_controls({'AfMode': 0, 'LensPosition': 0.0})   # focus far away, if this camera can focus
except Exception: pass
lock = threading.Lock()


class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.client_address[0] != GROUND or self.path != '/photo.jpg': return self.send_error(403)
        b = io.BytesIO()
        with lock: cam.capture_file(b, format='jpeg')
        b = b.getvalue(); self.send_response(200); self.send_header('Content-Type', 'image/jpeg'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

    def log_message(self, *a): pass


ThreadingHTTPServer(('', 8080), Page).serve_forever()
