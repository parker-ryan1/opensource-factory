"""Runs the sorting cell. python sorter/cell.py --arm COM4 --belt COM5 --camera 0      (needs: pip install pyserial opencv-python)
The same Controller runs in the simulation (sorter/sim.py). It has not run on real hardware."""
import math,sys,os,time,json,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from cell_layout import *
SURE=.80; VOTES=3; CYCLE=17.; LOAD_MAX=60.; REST_TO=2.; STALE=1.0
def wrap(a,p=180.): return (a+p/2)%p-p/2
def tool_target(px,py,jaw):
    """arm command (x,y,roll) that puts the finger pads' centre on px,py with the jaws opening along direction `jaw` (deg). The pads sit PAD_OFF off the tool axis."""
    best=None
    for flip in(0,180):
        x,y=px,py
        for _ in range(6): a=math.degrees(math.atan2(y,x)); roll=wrap(a+90-jaw+flip,360); o=math.radians(a-roll); x,y=px-PAD_OFF*math.cos(o),py-PAD_OFF*math.sin(o)
        if abs(roll)<=118 and(best is None or abs(roll)<abs(best[2])): best=(x,y,roll)
    return best
class Track:
    n=0
    def __init__(s,b,x): Track.n+=1; s.id=Track.n; s.b=b; s.x=x; s.v=[]; s.a=[]; s.pos=[]; s.kind=None; s.state='seen'; s.near=True
    def add(s,b,x,d,full):
        s.near=True; s.pos.append((b,x)); s.b,s.x=np.mean(s.pos[-6:],0) if full else(b,x)
        if full: s.v.append(d['p']); s.a.append(d['ang'])
    def decide(s):
        if len(s.v)<VOTES: s.kind='reject'; s.why='not seen well enough'; return
        p=np.mean(s.v,0); k=int(p.argmax()); s.kind=CLASSES[k] if p[k]>=SURE else 'reject'; s.why=f'{CLASSES[k]} {p[k]:.2f}'; s.k=k; s.ang=.5*math.degrees(math.atan2(np.mean(np.sin(2*np.array(s.a))),np.mean(np.cos(2*np.array(s.a)))))
class Controller:
    """arm, belt: objects with send(text) and lines(); camera: read() -> None or (time, picture or None if nothing changed); eye(picture) -> detections"""
    def __init__(s,arm,belt,camera,eye,log=None):
        s.arm,s.belt,s.cam,s.eye=arm,belt,camera,eye; s.T=[]; s.pos=0.; s.hist=[]; s.q=[]; s.waiting=None; s.armpos='park'; s.load=0.; s.mode='START'; s.target=None; s.beltcmd=None; s.stopped=True; s.t=0; s.tstat=-9; s.tcam=0; s.count={k:0 for k in CLASSES}; s.count['too close']=0; s.logf=log; s.rest=False; s.tarm=-9; s.since=0; s.quiet=0; s.quiet_arm=0; s.hold=False
    def note(s,*a):
        if s.logf is not None: s.logf.append((round(s.t,2),' '.join(map(str,a))))
    def halt(s,why): 
        if s.mode!='HALT': s.mode='HALT'; s.note('HALT',why); s.belt.send('STOP'); s.arm.send('STOP'); s.q=[]; s.waiting=None
    def do(s,*c): s.q+=list(c)
    # --- messages -------------------------------------------------------
    def listen(s):
        for l in s.belt.lines():
            if l.startswith('OK POS'): s.pos=float(l.split()[2]); s.hist.append((s.t,s.pos)); s.hist=s.hist[-60:]; s.quiet=s.t
            elif l=='DONE': s.stopped=True
            elif l.startswith(('FAULT','WARN')) or l.startswith('ERR'): s.halt('belt: '+l)
        for l in s.arm.lines():
            if l.startswith(('FAULT','E-STOP')): s.halt('arm: '+l)
            elif 'load time' in l: s.load=float(l.split('load time')[1].split('/')[0]); s.quiet_arm=s.t
            elif l=='DONE' and s.waiting: s.waiting=None
            elif l=='HOMED': s.waiting=None
            elif l=='OK' and s.waiting and s.waiting.startswith('PAYLOAD'): s.waiting=None
            elif l.startswith('ERR') and s.waiting: s.halt(f'arm refused "{s.waiting}": {l}')
    def posat(s,t):
        if not s.hist: return s.pos
        a=np.array(s.hist); return float(np.interp(t,a[:,0],a[:,1]))
    # --- seeing ---------------------------------------------------------
    def look(s):
        f=s.cam.read()
        if f is None: return
        t,img=f; s.tcam=s.t
        if img is None: return
        p=s.posat(t)
        for d in s.eye(img):
            b=CAM_Y+d['y']-p; x=BELT_X+d['x']; full=abs(d['y'])<=54
            m=min((q for q in s.T if q.kind is None),key=lambda q:abs(q.b-b)+abs(q.x-x),default=None)
            if m is None or abs(m.b-b)>16 or abs(m.x-x)>14:
                if d['y']>20: m=None
                if any(abs(q.b-b)<16 and abs(q.x-x)<14 for q in s.T): continue
                m=Track(b,x); s.T.append(m)
            m.add(b,x,d,full)
    def jaws(s,t):
        """jaw direction with free room for both fingers, or None"""
        w=GRIP_W[t.k]; g=min(OPEN,w/2+8); c=[t.ang+90] if t.kind=='bracket' else [i*15. for i in range(12)]; best=None
        for j in c:
            u=(math.cos(math.radians(j)),math.sin(math.radians(j))); ok=True
            for q in s.T:
                if q is t or q.state=='gone': continue
                dx,dy=q.x-t.x,q.b-t.b; a,l=abs(dx*u[0]+dy*u[1]),abs(-dx*u[1]+dy*u[0]); ex,ey=max(a-(g+11),0),max(l-21,0)
                if math.hypot(ex,ey)<27: ok=False
            if not ok: continue
            c_=tool_target(t.x,PICK_Y,j)
            if c_ and(best is None or abs(c_[2])<abs(best[0][2])): best=(c_,g)
        return best
    # --- deciding -------------------------------------------------------
    def step(s,t):
        s.t=t; s.listen()
        if t-s.tstat>=.05: s.tstat=t; s.belt.send('STATUS')
        if t-s.tarm>=.5: s.tarm=t; s.arm.send('STATUS')
        if s.mode=='HALT': return
        if s.mode=='START': s.mode='RUN'; s.do('HOME','PAYLOAD 0.1')
        s.look()
        if s.beltcmd and t-s.tcam>STALE: s.halt('camera stopped sending pictures'); return
        if t-s.quiet>STALE and t>2: s.halt('belt controller does not answer'); return
        if t-s.quiet_arm>3*STALE and t>4: s.halt('arm controller does not answer'); return
        for q in s.T:
            y=q.b+s.pos
            if q.kind is None and y>CAM_Y+62:
                q.decide(); s.note('part',q.id,q.kind,q.why)
                if q.kind=='reject': s.count['reject']+=1
            if y>300: q.state='gone'
        s.T=[q for q in s.T if q.state!='gone' and not(q.kind is None and q.b+s.pos>CAM_Y+80)]
        s.pump()
        if s.target is None:
            c=[q for q in s.T if q.kind in CLASSES[:3] and q.state=='seen' and q.b+s.pos<PICK_Y+1]
            if c:
                q=max(c,key=lambda q:q.b)
                q.state='target'; s.target=q; s.stopped=False; s.belt.send(f'GOTO {PICK_Y-q.b:.2f}'); s.beltcmd='GOTO'
            elif s.beltcmd!='RUN' and not s.hold: s.belt.send('RUN 80'); s.beltcmd='RUN'; s.trun=t
            elif s.beltcmd=='RUN' and t-s.trun>.8: s.belt.send('RUN 80'); s.trun=t
        idle=not s.q and s.waiting is None
        if idle and s.armpos!='park' and s.load+CYCLE>LOAD_MAX: s.do('PARK'); s.armpos='park'; s.rest=True; s.note('arm rests, load time',s.load)
        elif idle and s.rest and s.load<=REST_TO: s.rest=False
        elif idle and not s.rest and s.target is None and s.armpos!='park' and t-s.since>6: s.do('PARK'); s.armpos='park'
        elif idle and not s.rest and s.target is not None and s.stopped and s.mode=='RUN': s.pick()
    def pick(s):
        q=s.target; j=s.jaws(q)
        if j is None: s.count['too close']+=1; s.note('part',q.id,'has no room for the fingers, goes to the end bin'); q.state='skip'; s.target=None; return
        (x,y,r),g=j; w=GRIP_W[q.k]; bx,by=bin_xy(q.k); s.hold=True; q.state='picked'; s.armpos='out'
        s.do(f'GRIP {g:.1f}',f'XYZ {x:.1f} {y:.1f} {TRAVEL_Z:.0f} -90 {r:.1f}',f'XYZ {x:.1f} {y:.1f} {PICK_Z:.1f} -90 {r:.1f}',f'GRIP {max(0,(w-1)/2-1):.1f}',f'XYZ {x:.1f} {y:.1f} {TRAVEL_Z:.0f} -90 {r:.1f}','_LIFTED',f'XYZ {bx:.1f} {by:.1f} {DROP_Z:.0f} -90 0',f'GRIP {g:.1f}','_DROPPED')
    def pump(s):
        while s.q and s.waiting is None:
            c=s.q.pop(0)
            if c=='_LIFTED': s.hold=False; s.T.remove(s.target); s.last=s.target; s.target=None; s.beltcmd=None; continue
            if c=='_DROPPED': s.count[s.last.kind]+=1; s.since=s.t; continue
            s.waiting=c; s.arm.send(c)
# ---- real hardware ---------------------------------------------------------
class Port:
    def __init__(s,n): import serial; s.p=serial.Serial(n,115200,timeout=0); s.b=b''; time.sleep(2)
    def send(s,c): s.p.write((c+'\n').encode())
    def lines(s): s.b+=s.p.read(4096); *l,s.b=s.b.split(b'\n'); return [x.decode(errors='replace').strip() for x in l if x.strip()]
class Camera:
    """camera.json holds the pixel positions of four marks on the belt, at -60,-60  60,-60  60,60  -60,60 mm from the point below the lens (x away from the arm, y with the belt)"""
    def __init__(s,n):
        import cv2; s.cv=cv2; s.c=cv2.VideoCapture(n); s.c.set(3,1920); s.c.set(4,1080); s.M=cv2.getPerspectiveTransform(np.float32(json.load(open(H+'/camera.json'))),np.float32([[20,20],[140,20],[140,140],[20,140]]))
    def read(s): t=time.monotonic()-s.t0; ok,f=s.c.read(); return (t,s.cv.warpPerspective(s.cv.cvtColor(f,s.cv.COLOR_BGR2GRAY),s.M,(160,160),flags=s.cv.INTER_AREA)) if ok else None
if __name__=='__main__':
    import argparse; p=argparse.ArgumentParser(); p.add_argument('--arm',required=True); p.add_argument('--belt',required=True); p.add_argument('--camera',type=int,default=0); a=p.parse_args(); from vision import Eye
    A,B,Cm=Port(a.arm),Port(a.belt),Camera(a.camera); input('Arm in its park cradle, area clear? Press the RESET button on the arm, then Enter here. Ctrl+C stops the cell. '); L=[]; Cm.t0=t0=time.monotonic(); k=Controller(A,B,Cm,Eye(),L)
    try:
        while True:
            k.step(time.monotonic()-t0)
            while L: print(*L.pop(0))
            time.sleep(.005)
    finally: B.send('STOP'); A.send('STOP'); print(k.count)
