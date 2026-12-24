"""Makes a secret key and stores it in the drone, so it obeys only this computer. Plug the flight controller in by USB, propellers OFF:
  python quad/pilot/make_key.py COM5        (Linux: /dev/ttyACM0)
Then put the key file's name in config.json as "key_file". Keep the file private: it is ignored by git."""
import hashlib, os, secrets, sys, time
from pymavlink import mavutil


def store(link, key):
    link.mav.setup_signing_send(link.target_system, 1, list(hashlib.sha256(key).digest()), int((time.time() - 1420070400) * 1e5))


if __name__ == '__main__':
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'drone.key')
    if os.path.exists(f): raise SystemExit('drone.key already exists. Delete it first if you want a new one')
    k = secrets.token_hex(32).encode(); m = mavutil.mavlink_connection(sys.argv[1], baud=115200, source_system=250); m.wait_heartbeat(timeout=15) or sys.exit('No drone on that port')
    for _ in range(3): store(m, k); time.sleep(.3)
    open(f, 'wb').write(k); print('Saved', f, '\nNow check it: the control panel must connect with the key, and must NOT connect without it.')
