"""Talks MAVLink to an ArduPilot Copter 4.7 drone. It never arms the motors and never takes control from the pilot:
it can only steer while the pilot's switch is in AI (Guided) mode."""
import hashlib, math, threading, time
from pymavlink import mavutil
from pymavlink.dialects.v20 import ardupilotmega as M

GUIDED, RTL, LAND = 4, 6, 9
NAMES = {0: 'Stabilize', 2: 'Altitude hold', 3: 'Auto', 4: 'AI', 5: 'Loiter', 6: 'Coming home', 9: 'Landing', 16: 'Position hold', 17: 'Brake', 21: 'Smart return'}
MY_ID = 250   # MAV_GCS_SYSID in copter.param: only this program's heartbeat counts as "the AI is alive"


class PilotHasControl(Exception):
    pass


class Drone:
    def __init__(self, url, key_file='', clock=1.0):
        self.link = mavutil.mavlink_connection(url, source_system=MY_ID, source_component=M.MAV_COMP_ID_ONBOARD_COMPUTER, dialect='ardupilotmega')
        if key_file: self.link.setup_signing(hashlib.sha256(open(key_file, 'rb').read().strip()).digest(), sign_outgoing=True)
        self.s = dict(mode=-1, armed=False, north=0., east=0., height=0., heading=0., speed=0., battery=-1, volts=0., sats=0, fix=0, landed=1)
        self.home = None; self.heard = 0.; self.fresh = 0.; self.fed = 0.; self.said = []; self.clock = clock; self.sysid = 0; self.boot = 0.
        self.lock = threading.Lock(); self.go = True
        for f in (self.listen, self.beat): threading.Thread(target=f, daemon=True).start()

    # --- the watchdog: heartbeats go out only while the flight program keeps calling feed().
    # If this program hangs, the link drops or the computer dies, the drone hears nothing for 5 s and comes home by itself.
    def feed(self): self.fed = time.time()

    def beat(self):
        while self.go:
            if time.time() - self.fed < 2 / self.clock:
                with self.lock: self.link.mav.heartbeat_send(M.MAV_TYPE_GCS, M.MAV_AUTOPILOT_INVALID, 0, 0, M.MAV_STATE_ACTIVE)
            time.sleep(.5 / self.clock)

    def listen(self):
        asked = 0.
        while self.go:
            try: m = self.link.recv_match(blocking=True, timeout=.5)
            except Exception: time.sleep(.2); continue
            if m and m.get_srcComponent() == 1 and m.get_type() != 'BAD_DATA': self.take(m)
            if self.sysid and time.time() - asked > 3:   # ask again now and then, in case the drone restarted
                asked = time.time()
                for i, hz in ((M.MAVLINK_MSG_ID_GLOBAL_POSITION_INT, 5), (M.MAVLINK_MSG_ID_SYS_STATUS, 1), (M.MAVLINK_MSG_ID_GPS_RAW_INT, 1), (M.MAVLINK_MSG_ID_EXTENDED_SYS_STATE, 2)):
                    self.command(M.MAV_CMD_SET_MESSAGE_INTERVAL, i, 1e6 / hz)
                self.command(M.MAV_CMD_REQUEST_MESSAGE, M.MAVLINK_MSG_ID_HOME_POSITION)

    def take(self, m):
        t = m.get_type(); s = self.s
        if t == 'HEARTBEAT':
            self.sysid = m.get_srcSystem(); self.heard = time.time(); s['mode'] = m.custom_mode; s['armed'] = bool(m.base_mode & 128)
        elif t == 'HOME_POSITION': self.home = (m.latitude / 1e7, m.longitude / 1e7)
        elif t == 'GLOBAL_POSITION_INT':
            self.boot = m.time_boot_ms / 1e3
            s['height'] = m.relative_alt / 1e3; s['heading'] = m.hdg / 100 % 360; s['speed'] = math.hypot(m.vx, m.vy, m.vz) / 100
            if self.home:
                s['north'] = (m.lat / 1e7 - self.home[0]) * 111319.5; s['east'] = (m.lon / 1e7 - self.home[1]) * 111319.5 * math.cos(math.radians(self.home[0])); self.fresh = time.time()
        elif t == 'SYS_STATUS': s['battery'] = m.battery_remaining; s['volts'] = m.voltage_battery / 1e3
        elif t == 'GPS_RAW_INT': s['sats'] = m.satellites_visible; s['fix'] = m.fix_type
        elif t == 'EXTENDED_SYS_STATE': s['landed'] = m.landed_state
        elif t == 'STATUSTEXT': self.said = (self.said + [m.text])[-30:]

    def command(self, cmd, *p):
        with self.lock: self.link.mav.command_long_send(self.sysid, 1, cmd, 0, *(list(p) + [0] * (7 - len(p))))

    # --- state
    @property
    def linked(self): return time.time() - self.heard < 3 and time.time() - self.fresh < 3
    @property
    def in_ai_mode(self): return self.linked and self.s['mode'] == GUIDED
    @property
    def here(self): return self.s['north'], self.s['east'], self.s['height']
    @property
    def mode_name(self): return NAMES.get(self.s['mode'], 'mode %s' % self.s['mode'])

    def mine(self):
        if not self.in_ai_mode: raise PilotHasControl('the drone is not in AI mode')

    # --- the only things this program can ever ask the drone to do
    def take_off(self, height):
        self.mine(); self.command(M.MAV_CMD_NAV_TAKEOFF, 0, 0, 0, 0, 0, 0, height)

    def go_to(self, north, east, height, heading=None):
        self.mine(); lat = self.home[0] + north / 111319.5; lon = self.home[1] + east / 111319.5 / math.cos(math.radians(self.home[0]))
        mask = 0b110111111000 if heading is None else 0b100111111000   # position, and heading if given; rates and forces are ignored
        with self.lock:
            self.link.mav.set_position_target_global_int_send(0, self.sysid, 1, M.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT, mask, int(lat * 1e7), int(lon * 1e7), height, 0, 0, 0, 0, 0, 0,
                math.radians(heading or 0), 0)

    def set_mode(self, mode):
        self.mine(); self.command(M.MAV_CMD_DO_SET_MODE, M.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED, mode)

    def come_home(self): self.set_mode(RTL)
    def land(self): self.set_mode(LAND)
    def close(self): self.go = False; time.sleep(.1); self.link.close()
