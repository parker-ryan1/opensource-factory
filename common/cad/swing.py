"""Turns some parts about an upright axis and looks for anything they would hit. python common/cad/swing.py NAME x y from to step part,part [skip,skip]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from clash import *
M=sys.argv[1]; ox,oy,a0,a1,st=map(float,sys.argv[2:7]); T=sys.argv[7].split(','); K=set(sys.argv[8].split(',')) if len(sys.argv)>8 else set(); B=load(M); R=np.random.default_rng(1); O=np.array([ox,oy,0]); hit={}; n=0
P=[]
for t in T:
    lo,hi=box(B[t]); p=lo+R.random((400000,3))*(hi-lo); P.append(p[solid(B[t],p)])
P=np.concatenate(P)-O
for a in np.arange(a0,a1+.01,st):
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); Q=P@np.array([[c,s,0],[-s,c,0],[0,0,1]])+O; n+=1
    for b in B:
        if b not in T and b not in K and solid(B[b],Q).any(): hit.setdefault(b,[]).append(round(float(a)))
print(f"{M}: {len(P)} points, {n} angles;",'hits: '+str({b:(min(v),max(v)) for b,v in hit.items()}) if hit else 'hits nothing'); sys.exit(bool(hit))
