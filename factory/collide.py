"""Checks every planned robot path for collisions, 1 deg at a time. python factory/collide.py [R1 R2 R3]
Arm links are capsules with [EST] radii (AR4 castings were not measured). Table, belt, work and the arm's own base are solids.
The tool tip is allowed to touch the work only on the straight down/up part of an operation, never while travelling between points."""
import json,os,sys,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from ar4 import fk
from cells import T,APP
RAD=dict(upper=.055,fore=.045,wrist=.040,tool=.030)      # m [EST]
CARRY=.015                                                # part hanging below the tip while carried [EST]
BASE=(.085,.20)                                           # radius, height of the fixed base and turret [EST]
BELT=dict(R1=[((.24,.36),(-.17,.27),.11)],                # x range, y range, top z: motor nests
          R2=[((.25,.45),(-.60,.60),.10)],R3=[((.25,.45),(-.60,.60),.125)])   # belt with shell / nearly closed drone
def seg(a,b,n=12): return a+(b-a)*np.linspace(0,1,n)[:,None]
def box_gap(P,b):
    (x0,x1),(y0,y1),z=b; d=np.stack([np.maximum(np.maximum(x0-P[:,0],P[:,0]-x1),0),np.maximum(np.maximum(y0-P[:,1],P[:,1]-y1),0),np.maximum(P[:,2]-z,0)],1); return np.linalg.norm(d,axis=1)
def tool_of(lab,cur):
    return lab.split()[1] if lab.startswith(('fetch','return')) else cur
def check(cell):
    tr=json.load(open(f'{H}/cell_{cell}.json'))['track']; worst={}; cur=None; hits=[]
    def rec(k,g,t,lab):
        if k not in worst or g<worst[k][0]: worst[k]=(g,t,lab)
        if g<0: hits.append((k,round(g*1000),t,lab))
    for (t0,q0,l0),(t1,q1,l1) in zip(tr,tr[1:]):
        q0,q1=np.array(q0),np.array(q1); n=max(2,int(np.degrees(abs(q1-q0).max()))+1)
        if l1.startswith('fetch'): cur=l1.split()[1]
        rack=l1.startswith(('fetch','return')); tl=.02 if rack else T.get(cur,.02)
        A,B=fk(q0,tl)[0],fk(q1,tl)[0]; vertical=np.hypot(*(A-B)[:2])<.004
        for f in np.linspace(0,1,n):
            e,R,Z,L=fk(q0+(q1-q0)*f,tl); sh,el,wr,fl=L[2],L[3],L[5],L[6]; t=round(t0+(t1-t0)*f,1)
            parts=dict(upper=seg(sh,el),fore=seg(el,wr),wrist=seg(wr,fl)); 
            for k,P in parts.items():
                r=RAD[k]
                if k!='upper': rec('arm - table',P[:,2].min()-r,t,l1); rec('arm - own base',np.min(np.hypot(np.hypot(P[:,0],P[:,1])-0,np.maximum(P[:,2]-BASE[1],0)))-BASE[0]-r if k=='wrist' else 9,t,l1)
                for b in BELT[cell]: rec('arm - belt/work',box_gap(P,b).min()-r,t,l1)
            if not vertical:
                P=seg(fl,e); rec('tool - table',e[2]-CARRY,t,l1); rec('tool - own base',np.hypot(P[:,0],P[:,1]).min()-BASE[0]-RAD['tool'] if P[:,2].min()<BASE[1] else 9,t,l1)
                for b in BELT[cell]: 
                    (x0,x1),(y0,y1),z=b
                    if x0-.03<e[0]<x1+.03 and y0-.03<e[1]<y1+.03: rec('tool - belt/work',e[2]-CARRY-z,t,l1)
    return worst,hits
if __name__=='__main__':
    bad=0
    for c in sys.argv[1:] or('R1','R2','R3'):
        w,h=check(c); bad+=len(h); print(f'{c}: {"CLEAR" if not h else "COLLIDES"}')
        for k,(g,t,l) in sorted(w.items()): print(f'   {k:18} smallest gap {g*1000:7.0f} mm at {t:6.1f} s ({l})')
        if h: print('   steps affected:',sorted({(x[0],x[3]) for x in h})[:14])
    sys.exit(bad>0)
