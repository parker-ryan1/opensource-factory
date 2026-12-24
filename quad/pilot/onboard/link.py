"""Runs on the drone's Raspberry Pi. Passes MAVLink between the flight controller's serial port and one ground computer over Wi-Fi.
It accepts packets only from that computer's address. It makes no decisions: if it stops, the flight controller brings the drone home."""
import select, socket, sys


def run(ground, serial_read, serial_write, serial_fd, port=14550, to=14550):
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); u.bind(('', port)); u.setblocking(False)
    while True:
        r, _, _ = select.select([serial_fd, u], [], [], 1)
        if serial_fd in r:
            b = serial_read()
            if b:
                try: u.sendto(b, (ground, to))
                except OSError: pass   # Wi-Fi is down for now
        if u in r:
            try: b, who = u.recvfrom(4096)
            except OSError: continue
            if who[0] == ground: serial_write(b)


if __name__ == '__main__':
    import serial
    s = serial.Serial('/dev/serial0', 460800, timeout=0, write_timeout=.2)
    def write(b):
        try: s.write(b)
        except serial.SerialTimeoutException: pass
    run(sys.argv[1], lambda: s.read(1024), write, s.fileno())
