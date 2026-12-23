"""Tests the bin lift station: its real control code moving pretend bins. python binlift/sim.py [shelves] [first seed]"""
import sys,os,math,random; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim']
from layout import *; from lift import *; from shop import Sim
def rect(x,y,a,hx,hy): c,s=math.cos(a),math.sin(a); return [(x+i*hx*c-j*hy*s,y+i*hx*s+j*hy*c) for i,j in((1,1),(-1,1),(-1,-1),(1,-1))]
def apart(p,q):
    """gap between two rectangles along the best separating direction; below 0 they overlap"""
    b=-1e9
    for P in(p,q):
        for i in range(2):
            ux,uy=P[i+1][0]-P[i][0],P[i+1][1]-P[i][1]; l=math.hypot(ux,uy); a=[(x*ux+y*uy)/l for x,y in p]; c=[(x*ux+y*uy)/l for x,y in q]; b=max(b,min(c)-max(a),min(a)-max(c))
    return b
class Bin:
    def __init__(s,x,y,a,z): s.x,s.y,s.a,s.z=x,y,a,z; s.on='board'
    def r(s): return rect(s.x,s.y,s.a,60,52)
class World:
    def __init__(s,R): s.R=R; s.bins=[]; s.hit=[]; s.shelf=True; s.gap=99; s.z=s.y=s.x=None; s.friction=True; s.new_shelf()
    def new_shelf(s,off=6.4,yaw=3.2):
        R=s.R; s.bins=[b for b in s.bins if b.z>700]; s.dx,s.dy,s.yaw=R.uniform(-off,off)*.7,R.uniform(-off,off)*.7,math.radians(R.uniform(-yaw,yaw))
        for z in LEVELS:
            for y in COLS: s.add(BIN_X+R.uniform(-2,2),y+R.uniform(-2,2),R.uniform(-1.5,1.5),z)
    def add(s,x,y,a,z):
        if z<700: x-=PARK; c,q=math.cos(s.yaw),math.sin(s.yaw); x,y=s.dx+PARK+x*c-y*q,s.dy+x*q+y*c; a=math.radians(a)+s.yaw
        else: a=math.radians(a)
        s.bins.append(Bin(x,y,a,z))
    def near(s,b,Y): return abs(b.y-Y)<52-10
    def touch(s,m):
        X,Y,Z=m.pos('X'),m.pos('Y'),m.pos('Z'); c=[FACE-(max(p[0] for p in b.r())) for b in s.bins if b.on=='board' and s.near(b,Y) and b.z<Z+46 and Z+8<b.z+50]
        if s.shelf:
            for z in LEVELS:                                                      # the face can also meet a shelf board's front edge
                if Z+8<z and Z+46>z-26: t=math.tan(s.yaw); c.append(FACE-(s.dx+PARK+240/math.cos(s.yaw)-Y*t+26*abs(t)))
        return ('X',min(c),1) if c else None
    def inputs(s,m): return [any(b.on=='tray' and b.x>TRAY_X-20 for b in s.bins),s.shelf]
    def say(s,t): s.hit.append(t) if t not in s.hit else None
    def moved(s,m,dt):
        X,Y,Z=m.pos('X'),m.pos('Y'),m.pos('Z'); px,py,pz=(X,Y,Z) if s.x is None else (s.x,s.y,s.z); s.x,s.y,s.z=X,Y,Z; m.slice=40 if X<1 else 10; f=FACE-X; tip=f-10.
        for b in s.bins:
            edge=max(p[0] for p in b.r())
            if b.on=='tray': b.y+=Y-py; b.z=Z if not b.half else max(Z,b.z)
            face=s.near(b,Y) and Z+8<b.z+50 and Z+46>b.z; hook=s.near(b,Y) and Z+40<b.z+49 and Z+55>b.z
            if hook and pz+40>=b.z+49 and tip<edge+.5 and f>edge-.5:                                     # coming down: the hook must land inside the bin, not on its wall
                if tip+3.5>edge-WALL: s.say('hook came down on a bin wall')
            if hook and abs(X-px)<1e-9 and f<edge-WALL-1: s.say('head inside a bin')
            if face and f<edge: b.x-=edge-f                                                                  # pushed
            elif hook and X<px and f-6.5>edge-WALL and tip<edge: b.x+=f-6.5-(edge-WALL)                      # pulled
            if b.on=='board' and b.x-60*1>EDGE-60 and abs(Z-(b.z-STEP))<.6 and b.x>240: b.on='tray'; b.half=True; b.src=b.z
            if b.on=='tray':
                g=53.5; e=b.y-Y; lim=max(.5,g-52*math.cos(b.a)-60*abs(math.sin(b.a)))
                if b.x>TRAY_X-60: b.a*=.9; b.y=Y+max(-1.5,min(1.5,e))
                if abs(e)>9.5: s.say('bin missed the tray mouth')
                b.half=b.x<306
                if b.half and abs(Z-pz)>1e-6 and abs(Z-b.src)>20: s.say('bin hanging off the tray while moving')
                if X>5 and b.x<=240: b.on='board'; b.z=min((*LEVELS,BENCH),key=lambda z:abs(z-Z))
        tray=rect(309,Y,0,63,62); base=(Z-22,Z+16)
        for z in(*LEVELS,BENCH):
            if z>700: g=246-EDGE
            elif s.shelf: g=apart(tray,rect(s.dx+PARK,s.dy,s.yaw,240,240))
            else: continue
            if base[0]<z and z-26<base[1]: s.gap=min(s.gap,g); g<0 and s.say('tray hit a shelf board')
        for b in s.bins:
            if b.on=='board' and base[0]<b.z+50 and base[1]>b.z and apart(tray,b.r())<0 and X<5: s.say('tray hit a parked bin')
        M=[b for b in s.bins if b.on=='tray' or(b.on=='board' and abs(b.y-Y)<45)]
        for b in M:
            for c in s.bins:
                if c is not b and abs(c.z-b.z)<50 and math.hypot(c.x-b.x,c.y-b.y)<170:
                    g=apart(b.r(),c.r()); s.gapb=min(getattr(s,'gapb',99),g)
                    if g<0: s.say('bins touched each other')
        if X>5 and Z<LEVELS[0]+40 and s.shelf and Z+60>LEVELS[1]-26: s.say('hook hit the board above')
def shift(n,seed):
    R=random.Random(seed); w=World(R); m=Sim('binlift',w,[R.uniform(0,150),R.uniform(-125,125),R.uniform(520,700)]); l=Lift(m); w.bins=[]; l.home(); times=[]; moves=0; worst=0; err=''
    try:
        for k in range(n):
            w.new_shelf(); l.survey(); order=[(z,c) for z in(0,1) for c in range(3)]; R.shuffle(order)
            for z,c in order[:3]:
                for a,b in(((z,c),('bench',1)),(('bench',1),(z,c))):
                    t=m.t; assert l.take(*a),'did not find the bin'; l.put(*b); times.append(m.t-t); moves+=1
                    q=min(w.bins,key=lambda q:abs(q.z-l.z(b[0]))*9+abs(q.y-COLS[b[1]])+abs(q.x-BIN_X)); X,Y=(BIN_X,COLS[b[1]]) if b[0]=='bench' else (lambda c,e:(PARK+w.dx+(BIN_X-PARK)*c-COLS[b[1]]*e,w.dy+(BIN_X-PARK)*e+COLS[b[1]]*c))(math.cos(w.yaw),math.sin(w.yaw)); worst=max(worst,abs(q.y-Y),abs(q.x-X))
            l.rest(); assert len(w.bins)==6 and all(b.on=='board' for b in w.bins),'a bin went missing'
    except(Trouble,AssertionError) as e: err=str(e)
    return moves,times,worst,w.gap,w.gapb,w.hit,err
def faults():
    R=random.Random(1); P=[]
    def new(): w=World(R); m=Sim('binlift',w,[60,10,600]); l=Lift(m); l.home(); l.survey(); return w,m,l
    def bad(n,f):
        try: f(); P.append((n,False))
        except Trouble as e: P.append((n,str(e)))
    w,m,l=new(); w.shelf=False; m.run(.1); bad('no shelf parked',lambda:l.take(0,1)); w.shelf=True; w.bins=[b for b in w.bins if not(b.z==LEVELS[1] and abs(b.y)<50)]; P.append(('empty place is reported, not faulted',l.take(1,1) is False))
    def at(n,when,do,go):
        w,m,l=new(); f=[0]
        def h(q):
            if not f[0] and when(q,l): f[0]=1; do(q,w)
        m.hook=h; bad(n,lambda:go(l)); z=list(m.r); m.hook=None; m.run(1); P.append((n+': stays still afterwards',max(abs(a-b) for a,b in zip(z,m.r))<.01)); return w,m,l
    w,m,l=at('E-stop while lifting',lambda q,l:l.holding and q.pos('Z')>500,lambda q,w:setattr(q,'power',False),lambda l:(l.take(1,1),l.put('bench',1))); m.power=True; m.run(.1); m.do('RESET'); l.home(); l.rest(); l.put('bench',1); P.append(('carries on after reset and homing, bin still on the tray',not l.holding and not w.hit))
    at('guard opened while reaching',lambda q,l:q.pos('X')>100,lambda q,w:setattr(q,'door',False),lambda l:l.take(0,0)); at('lift screw jammed',lambda q,l:q.pos('Z')<450,lambda q,w:setattr(q,'jam',4),lambda l:l.take(0,2))
    def snag(q,w): w.bins=[b for b in w.bins if b.on!='tray' and not b.x>200]
    at('bin falls or slips off the hook',lambda q,l:any(b.x>200 for b in q.w.bins),snag,lambda l:l.take(1,0)); w,m,l=new(); l.take(1,0); bad('told to take a second bin',lambda:l.take(1,1)); w,m,l=new(); bad('told to put nothing',lambda:l.put('bench',1)); return P
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    n,s0=(list(map(int,sys.argv[1:]))+[40,1][len(sys.argv)-1:])[:2]; build=__import__('shop').build('binlift'); k=max(1,n//4)
    with ProcessPoolExecutor(10) as e: f=e.submit(faults); R=list(e.map(shift,[4]*k,range(s0,s0+k))); F=f.result()
    t=[x for r in R for x in r[1]]; hits=[h for r in R for h in r[5]]; er=[r[6] for r in R if r[6]]
    print(f"{k*4} shelves, {sum(r[0] for r in R)} bin moves, {sum(t)/max(1,len(t)):.0f} s each, worst placing error {max(r[2] for r in R):.1f} mm, tightest gap: shelf {min(r[3] for r in R):.1f} mm, other bins {min(r[4] for r in R):.1f} mm"); print('collisions:',sorted(set(hits)) or 'none','| failed runs:',len(er),sorted(set(er))[:4])
    for a,b in F: print('ok  ' if b else 'FAIL',a,'' if b is True else f'-> {b}')
    sys.exit(bool(hits or er or not all(b for _,b in F)))
