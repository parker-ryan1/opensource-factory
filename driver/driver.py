"""Runs the screwdriving robot. python driver/driver.py COM6 home | run job.csv [first screw in the rack]     (needs: pip install pyserial)
job.csv has one screw a line: x,y,top,length. x and y are on the table (0,0 is its middle), top is how high the screw head's seat is above the table, length is under the head. mm, M3 only.
Screws go in the rack in order, from the front left. The bit reaches y from -120 to 8; seats must be 36.5 to 43 mm above the table for screws up to 12 mm."""
import csv,math,os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim']
from shop import Trouble,Usb
BITY=-112.; TIP=150.; TABLE=92.; RACKTOP=124.; HEX=1.5; PITCH=.5; TOP=20.                    # bit's y; bit tip height at Z=0; the bit sits 1.5 mm above the underside of the head; M3 pitch
SPRING=5.                                                                    # the switch trips when the driver has been pushed up this far
LIGHT,DRIVE,PUMP,VENT=0,1,2,3
RACK=[(x,y) for y in range(-109,1,9) for x in range(89,144,9) if min(math.hypot(x-120,y+100),math.hypot(x-120,y+20))>8.5]
class Driver:
    def __init__(s,m,first=0): s.m=m; s.next=first
    def off(s):
        for o in(DRIVE,PUMP,VENT): s.m.set(o,0)
    def home(s): s.off(); s.m.go('HOME',120)
    def over(s,x,y): s.m.go(f'MOVE Z{TOP}'); s.m.go(f'MOVE X{x:.2f} Y{BITY-y:.2f}')
    def z(s,seat): return seat+HEX-TIP                                         # Z that puts the bit in a head whose underside is at this height
    def held(s): return s.m.inputs()[1]
    def drop(s): s.m.set(PUMP,0); s.m.set(VENT,1); s.m.pause(.3); s.m.set(VENT,0)
    def pick(s):
        m=s.m
        for _ in range(3):
            if s.next>=len(RACK): raise Trouble('the screw rack is empty: refill it')
            x,y=RACK[s.next]; s.next+=1; s.over(x,y); m.set(PUMP,1); m.set(DRIVE,1); m.go(f'MOVE Z{s.z(RACKTOP):.2f} F6'); m.pause(.3); m.set(DRIVE,0); m.go(f'MOVE Z{TOP}')     # turns a little so the bit finds the socket
            if s.held(): return
            m.set(PUMP,0)
        raise Trouble('three screws in a row were not picked up: check the rack, hose and nozzle')
    def check(s,j):
        x,y,top,L=j; a,b=s.z(TABLE+top),s.z(TABLE+top+L+3)
        if not(-150<=x<=150 and -120<=BITY-y<=95): raise Trouble(f'screw at {x},{y} is out of reach')
        if a-SPRING-.6<-26: raise Trouble(f'seat {top} mm above the table is too low: raise the part')
        if b>TOP: raise Trouble(f'seat {top} mm above the table is too high for a {L} mm screw')
    def drive(s,j):
        """turns the screw in, following it down half a millimetre at a time. The motor driver's own current limit sets the torque."""
        x,y,top,L=j; m=s.m; end=s.z(TABLE+top); s.over(x,y); z=end+L+.5; m.go(f'MOVE Z{z:.2f} F10')
        if not s.held(): raise Trouble(f'screw for {x},{y} fell off on the way')
        m.set(DRIVE,1); t=False; wait=0
        while not t and wait<12:                                               # goes down a little faster than the screw, so the springs keep the bit in its head
            i=m.inputs(); t=i[2]
            if t: break
            if z>end-.5 and not i[0]: z=max(z-.5,end-.5); m.go(f'MOVE Z{z:.2f} F1.3'); wait=0 if z>end-.5 else wait
            else: m.pause(.25); wait+=.25
        m.set(DRIVE,0)
        if not t: s.drop(); m.go(f'MOVE Z{TOP}'); return 'never got tight: stripped, no insert, or stuck'
        if not m.inputs()[0]: m.go(f'PROBE Z{end-SPRING-.6:.2f} F2')           # presses on until the spring switch trips: that is always 5 mm above the head, so it shows how high the head is
        high=float(m.do('STATUS').split()[4][1:])+SPRING-end; s.drop(); m.go(f'MOVE Z{TOP}'); return 'ok' if high<.6 else f'stopped {high:.1f} mm high: crossed thread or blocked hole'
    def run(s,job):
        [s.check(j) for j in job]; R=[]; s.m.set(LIGHT,1)
        for j in job:
            s.pick(); r=s.drive(j); R.append(r)
            if r!='ok' and len(R)>1 and R[-2]!='ok': s.off(); raise Trouble(f'two bad screws in a row: {r}')
        s.m.set(LIGHT,0); return R
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)<2: sys.exit(__doc__)
    d=Driver(Usb(a[0]),int(a[3]) if len(a)>3 else 0)
    try:
        if a[1]=='home': d.home()
        else:
            J=[tuple(map(float,r)) for r in csv.reader(open(a[2])) if r and r[0].strip()[0] in '-.0123456789']
            for j,r in zip(J,d.run(J)): print(j,r)
            print('next screw in the rack:',d.next)
    except Trouble as e: sys.exit(f'STOPPED: {e}')
