"""AR4 kinematics (joint origins and MK3 limits from the ar4_ros_driver URDF, the newest published there), IK, and joint-move timing."""
import numpy as np
from math import *
def rpy(r,p,y):
    cr,sr,cp,sp,cy,sy=cos(r),sin(r),cos(p),sin(p),cos(y),sin(y)
    return np.array([[cy*cp,cy*sp*sr-sy*cr,cy*sp*cr+sy*sr],[sy*cp,sy*sp*sr+cy*cr,sy*sp*cr-cy*sr],[-sp,cp*sr,cp*cr]])
h=1.5707963; J=[((0,0,0),(pi,0,0),(0,0,1)),((0,.0642,-.16977),(h,0,-h),(0,0,-1)),((0,-.305,.007),(0,0,pi),(0,0,-1)),((0,0,0),(h,0,-h),(0,0,-1)),((0,0,-.22263),(pi,0,-h),(1,0,0)),((0,0,.041),(0,0,pi),(0,0,1))]
J=[(np.array(a),rpy(*b),np.array(c,float)) for a,b,c in J]
LIM=np.radians([[-170,170],[-42,90],[-89,52],[-180,180],[-105,105],[-180,180]]); VMAX,AMAX=radians(60),radians(30)
def fk(q,tool=0.,pts=False):
    R=np.eye(3); p=np.zeros(3); L=[p]; Z=[]
    for (o,r,ax),a in zip(J,q):
        p=p+R@o; R=R@r; Z.append((p,R@ax)); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); R=R@(np.eye(3)+sin(a)*K+(1-cos(a))*K@K); L.append(p)
    e=p+R[:,2]*tool; L.append(e); return (e,R,Z,L)
def ik(target,yaw,tool,q0=None,seeds=30,rng=np.random.default_rng(0)):
    """tool axis straight down, fingers opening along yaw (same grip every 180 deg)"""
    best=None
    for s in range(seeds):
        q=np.array(q0,float) if (q0 is not None and s==0) else rng.uniform(LIM[:,0],LIM[:,1])*.7
        if not(q0 is not None and s==0): q[0]=np.clip(atan2(target[1],target[0]),*LIM[0]) if s%2 else q[0]
        for y in(yaw,yaw+pi):
            x=q.copy(); Rt=np.array([[cos(y),sin(y),0],[sin(y),-cos(y),0],[0,0,-1.]])
            for _ in range(80):
                e,R,Z,_l=fk(x,tool); dp=target-e; dr=.5*sum(np.cross(R[:,k],Rt[:,k]) for k in range(3)); 
                if R[:,2]@Rt[:,2]<-.9: dr=dr+.3*R[:,0]
                E=np.r_[dp,dr*.3]
                if np.linalg.norm(dp)<2e-4 and np.linalg.norm(dr)<2e-3 and R[:,2]@Rt[:,2]>.99 and R[:,0]@Rt[:,0]>.99: break
                Jm=np.array([np.r_[np.cross(z,e-p),z*.3] for p,z in Z]).T; d=Jm.T@np.linalg.solve(Jm@Jm.T+1e-4*np.eye(6),E); n=abs(d).max(); x=np.clip(x+d*min(1,.35/max(n,1e-9)),LIM[:,0],LIM[:,1])
            else: continue
            c=abs(x-(q0 if q0 is not None else 0)).max(); 
            if best is None or c<best[0]: best=(c,x)
        if best is not None and s>=5: break
    return None if best is None else best[1]
def move(q0,q1):   # synchronised trapezoid, slowest joint sets the time
    d=np.abs(np.array(q1)-q0).max(); return 2*sqrt(d/AMAX) if d<VMAX**2/AMAX else d/VMAX+VMAX/AMAX
