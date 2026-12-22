"""Work points of the three robot cells (m, robot base at 0,0,0; +X towards the belt), reach check, and cycle time from the joint moves."""
import json,sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from ar4 import *
T={'motor':.13,'tube':.13,'battery':.145,'soft':.158,'elec':.142,'conn':.142,'vac':.072,'screw':.18,'cam':.11}   # flange to work point, incl. 20 mm coupler
APP=.06; LIFT=np.radians([0,-10,0,60,0]); HOME=np.radians([0,0,0,0,60,0])
def low(a,b,tool,c,margin=.020):
    """does the hand pass within margin (plus the carried part) of the belt or work when moving in a straight joint line?"""
    from collide import BELT,CARRY
    A,B=fk(a,tool)[0],fk(b,tool)[0]
    if np.hypot(*(A-B)[:2])<.004: return False
    for f in np.linspace(0,1,60):
        e=fk(a+(b-a)*f,tool)[0]
        for (x0,x1),(y0,y1),z in BELT[c]:
            if x0-.03<e[0]<x1+.03 and y0-.03<e[1]<y1+.03 and e[2]-CARRY-z<margin: return True
    return False
rack=lambda i:(-.05+.0*i,-.40+.0*i)
def cell(name,ops):
    """ops: (tool, [(x,y,z,yaw_deg,dwell_s,label)...])"""
    q=HOME; t=0; tr=[(0.,q.tolist(),'home')]; bad=[]; n=0; racks={}
    def go(p,yaw,tool,lab,dw):
        nonlocal q,t,n
        for z,d in((p[2]+APP,0),(p[2],dw),(p[2]+APP,0)):
            x=None
            for yy in(yaw,): x=ik(np.array([p[0],p[1],z]),radians(yy),tool,q)
            n+=1
            if x is None: bad.append((lab,p,z)); continue
            if low(q,x,tool,name[:2]):                                 # would sweep too low over the belt: lift, swing, then lower
                for via in(np.r_[q[0],LIFT],np.r_[x[0],LIFT]): t+=max(move(q,via),.25); q=via; tr.append((round(t,2),via.tolist(),'lift over belt'))
            t+=max(move(q,x),.25); q=x; tr.append((round(t,2),x.tolist(),lab))
            if d: t+=d; tr.append((round(t,2),x.tolist(),lab))
    for k,(tl,pts) in enumerate(ops):
        racks.setdefault(tl,len(racks)); r=racks[tl]; ang=radians(-100-28*r) if r%2==0 else radians(100+28*r); rp=(.36*cos(ang),.36*sin(ang),.16)
        go(rp,degrees(ang),.02,f'fetch {tl} hand',3.0)
        for x,y,z,yaw,d,l in pts: go((x,y,z),yaw,T[tl],l,d)
        go(rp,degrees(ang),.02,f'return {tl} hand',3.0)
    t+=move(q,HOME); tr.append((round(t,2),HOME.tolist(),'home')); print(f"{name:12} {n} poses, unreachable {len(bad)}, cycle {t:.0f} s ({t/60:.1f} min)",bad[:4],flush=True); return dict(name=name,cycle=t,track=tr,bad=len(bad))
PX,PZ=.35,.10       # pallet centre on the belt side, height of the shell floor above the robot's table
FEED=(.20,-.30,.10) # M3 screw presenter
def screws(pts,z,drive=4.0):
    o=[]
    for x,y in pts: o+=[(*FEED,0,.6,'pick screw'),(x,y,z,0,drive,'drive screw')]
    return o
S2=[(PX+a,b) for a in(-.01525,.01525) for b in(-.01525,.01525)]
c45=.70710678; A4=[(1,1),(-1,1),(-1,-1),(1,-1)]
top=[(PX+c45*(sx*.050)-l*sy*c45*1,c45*(sy*.050)+l*sx*c45) for sx,sy in A4 for l in(-.0125,.0125)]+[(PX+sx*.042*c45,sy*.042*c45) for sx,sy in A4]
nest=[(.30,-.12),(.30,.0),(.30,.12),(.30,.22)]
C={
'R1 motors':[('motor',sum([[(.12,.27+.0*i,.09,90,1.,'pick motor'),(*n,.11,90,1.,'motor into nest')] for i,n in enumerate(nest)],[])),
  ('soft',sum([[(.10,-.30,.09,0,1.,'pick pod'),(*n,.13,0,1.,'pod onto motor')] for n in nest],[])),
  ('screw',screws([(n[0]+a,n[1]+b) for n in nest for a in(-.0095,.0095) for b in(-.0095,.0095)],.14))],
'R2 body':[('soft',[(.10,.30,.10,0,1.,'pick lower shell'),(PX,0,PZ+.01,0,1.,'shell onto pallet')]),('elec',[(.16,.30,.09,0,1.,'pick FC+ESC'),(PX,0,PZ+.02,0,1.5,'stack onto bosses')]),
  ('screw',screws(S2,PZ+.03)),('tube',sum([[(.18,-.24+.0*i,.09,0,1.,'pick arm'),(PX+sx*.075,sy*.075,PZ+.02,45 if sx*sy<0 else -45,1.5,'arm into cradle')] for i,(sx,sy) in enumerate(A4)],[]))],
'R3 close':[('vac',[(.12,.30,.10,0,1.,'pick upper shell'),(PX,0,PZ+.04,0,1.5,'close shell')]),('screw',screws(top,PZ+.035)),('cam',[(PX,0,PZ+.12,0,2.,'photo + barcode'),(PX+.05,0,PZ+.12,0,2.,'photo screws')])]}
if __name__=='__main__':
    n=sys.argv[1]; r=cell(n,C[n]); json.dump(r,open(f"factory/cell_{n.split()[0]}.json",'w'))
