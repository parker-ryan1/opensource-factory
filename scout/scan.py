"""Stock count: reads the bin labels on each shelf and compares them with the factory controller's list.
python scout/scan.py folder_of_pictures                   pictures named S2_A.jpg (shelf 2, side A), taken by the mast's lowest camera from the next square of the grid
python scout/scan.py drive COM5                           drives the robot along the aisles, takes the pictures itself, then compares   (needs: pip install pyserial opencv-python)
It only reports. Correct the list yourself on the controller's page. Stick each label in the middle of its bin's front."""
import glob,os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../control',H+'/../binlift']
from PIL import Image; from labels import find; from layout import LEVELS,COLS,PARK,BIN_X
FACE_X=BIN_X-PARK+60; CAM_Z=330.; CAM_OUT=74.; GRID=700.; FOV=1.12                             # bin fronts are this far from a shelf's middle; lowest camera: height, distance from the mast's middle, picture width divided by distance
DIST=GRID-FACE_X-CAM_OUT
def where(v,x,y,W,H_,dx=0.):
    """(level, column) of a label seen at pixel x,y"""
    k=DIST*FOV/W; u=(x-W/2)*k+dx; z=CAM_Z-(y-H_/2)*k; l=min((0,1),key=lambda i:abs(LEVELS[i]+25-z)); c=min((0,1,2),key=lambda i:abs(COLS[i]-u)); return (l,c) if abs(LEVELS[l]+25-z)<45 and abs(COLS[c]-u)<50 else None
def read(I,sh,side):
    out={}; W,H_=I.size
    for v,x,y,w in find(I):
        p=where(v,x,y,W,H_)
        if p: out[f'S{sh}/{side}/{p[0]}/{p[1]}']=v
    return out
def compare(db,seen,sides):
    """what is different from the list, for the shelf sides that were photographed"""
    R=[]; at={b['place']:b['id'] for b in db.q("SELECT id,place FROM bin")}; home={b:p for p,b in at.items()}; at_seen={v:p for p,v in seen.items()}
    for p,v in seen.items():
        if v not in home: R.append(f'bin {v} is in {p} but is not on the list')
        elif home[v]!=p: R.append(f'bin {v} is in {p}, the list says {home[v]}')
    for p,b in at.items():
        if p[:p.find('/')+2] in sides and b not in at_seen: R.append(f'bin {b} should be in {p} but was not seen: it is gone, turned round, or its label is hidden')
    return R
def tour(robot,db,shoot,W=6,H_=4,log=print):
    """visits the square next to each side of every shelf. The mast must already be on the lift. Shelves turn with the robot, so MAP says which way each one's side A faces now"""
    shelves={r['id']:tuple(map(int,r['at'].split(','))) for r in db.q('SELECT * FROM shelf')}; m=robot.map(); busy=set(shelves.values()); P={}; miss=[]
    ok=lambda c:0<=c[0]<W and 0<=c[1]<H_ and c not in busy
    if any(c not in m for c in busy): raise SystemExit('robot and list disagree about where the shelves are')
    for sh,(x,y) in sorted(shelves.items(),key=lambda k:(k[1][1],k[1][0])):
        for side in 'AB':
            d=(m[(x,y)]+(side=='B')*2)%4; c=(x+(1,0,-1,0)[d],y+(0,1,0,-1)[d]); lined=[(c[0]+a,c[1]+b) for a,b in(((0,1),(0,-1)) if d%2==0 else ((1,0),(-1,0)))]          # the cameras look sideways, so arrive driving past the shelf, not at it
            n=next((q for q in lined if ok(q)),None)
            if not ok(c) or not n: miss.append(f'S{sh}/{side}'); continue
            robot.go(*n); robot.go(*c); h=robot.heading()
            if (h-d)%2==0: raise SystemExit('the robot is not standing side-on to the shelf')
            P[(sh,side)]=shoot('left' if (h+1)%4==(d+2)%4 else 'right')
    if miss: log('no free squares to look from, count these by hand: '+', '.join(miss))
    return P
def report(db,P):
    seen={}; [seen.update(read(I,sh,side)) for (sh,side),I in P.items()]; return seen,compare(db,seen,{f'S{sh}/{side}' for sh,side in P})
if __name__=='__main__':
    from store import Store
    a=sys.argv[1:]
    if not a: sys.exit(__doc__)
    db=Store(H+'/../control/factory.db')
    if a[0]=='drive':
        import time,serial,cv2; p=serial.Serial(a[1],115200,timeout=3); cam={'left':cv2.VideoCapture(0),'right':cv2.VideoCapture(1)}             # the lowest camera on each side
        class R:
            def ask(s,c):
                p.write((c+'\n').encode()); l=p.readline().decode(errors='replace').strip()
                while l and not l.startswith(('OK','ERR')): l=p.readline().decode(errors='replace').strip()
                return l
            def heading(s): return int(s.ask('STATUS').split()[4])
            def map(s): r=s.ask('MAP').split(); W=int(r[1]); return {(i%W,i//W):int(c)-1 for i,c in enumerate(r[3]) if c!='0'}
            def go(s,x,y):
                r=s.ask(f'GO {x} {y}')
                if not r.startswith('OK'): sys.exit(f'robot: {r}')
                t=time.time()
                while time.time()-t<180:
                    time.sleep(.5); q=s.ask('STATUS').split()
                    if q[1]=='IDLE':
                        if (int(q[2]),int(q[3]))==(x,y): return
                        sys.exit('the robot stopped early: '+' '.join(q))
                    if q[1]=='FAULT': sys.exit('robot: '+' '.join(q))
                sys.exit('the robot took too long')
        def shoot(side):
            time.sleep(1.); [cam[side].read() for _ in range(4)]; ok,f=cam[side].read(); return Image.fromarray(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)) if ok else sys.exit('a camera does not answer')
        P=tour(R(),db,shoot)
    else: P={(int(os.path.basename(f)[1:].split('_')[0]),os.path.basename(f).split('_')[1][0]):Image.open(f) for f in glob.glob(a[0]+'/S*_[AB].*')}
    seen,bad=report(db,P); print(len(seen),'bins seen on',len(P),'shelf sides'); print('\n'.join(bad) or 'everything matches the list')
