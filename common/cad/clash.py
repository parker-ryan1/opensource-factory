"""Checks every pair of parts for overlap in seconds. python common/cad/clash.py binlift
Each part is a list of boxes, cylinders and outlines added and cut in order, so any point can be tested exactly. Up to 120,000 points are tried in the space each pair shares.
Overlaps thinner than about 0.02 mm (flush faces) don't count. Pairs of surroundings (shelf, bench, bins) are left out."""
import json,sys,time,numpy as np
from concurrent.futures import ProcessPoolExecutor
SKIN=.01
def load(M):
    B={}; sk={}
    for c in json.load(open(M+'/cad/model.json'))['commands']:
        k,p=c['command'],c['params']
        if k=='sketch.create': cur=p; continue
        if k=='sketch.line': sk[cur['name']]=(cur['plane'],np.array(p['points'],float)); continue
        if k=='solid.box': lo=np.array(p['corner'],float); s=('box',lo,lo+[p['length'],p['width'],p['height']]); bb=(s[1],s[2])
        elif k=='solid.cylinder':
            b=np.array(p['base'],float); a=np.array(p['axis'],float); a/=np.linalg.norm(a); e=b+a*p['height']; r=p['diameter']/2; w=r*np.sqrt(np.maximum(0,1-a*a)); s=('cyl',b,a,r,p['height']); bb=(np.minimum(b,e)-w,np.maximum(b,e)+w)
        elif k=='solid.extrude':
            pl,q=sk[p['sketch']]; o,x,y=(np.array(pl[i],float) for i in('origin','x_dir','y_dir')); n=np.cross(x,y); P=o+q[:,:1]*x+q[:,1:]*y; P=np.concatenate([P,P+n*p['distance']]); s=('poly',o,x,y,n,q,p['distance']); bb=(P.min(0),P.max(0))
        elif k=='solid.revolve':                                              # about an upright axis, profile drawn in an upright plane
            pl,q=sk[p['sketch']]; a=np.array(p['axis']['origin'],float); o,x=(np.array(pl[i],float) for i in('origin','x_dir')); q=q+[(o-a)@x,o[2]]; r=abs(q[:,0]).max(); s=('rev',a,q); bb=(np.array([a[0]-r,a[1]-r,q[:,1].min()]),np.array([a[0]+r,a[1]+r,q[:,1].max()]))
        elif k.startswith('solid.'): raise SystemExit('clash check does not know '+k)
        else: continue
        b=p.get('body_name') or p['targets'][0]; op=p['operation']; B.setdefault(b,[]).append((op,s,bb))
    return B
def box(ops): J=[b for o,_,b in ops if o!='cut']; return np.min([b[0] for b in J],0),np.max([b[1] for b in J],0)
def inside(s,P,g):
    """g>0 grows the shape, g<0 shrinks it"""
    if s[0]=='box': return ((P>s[1]-g)&(P<s[2]+g)).all(1)
    if s[0]=='cyl': d=P-s[1]; h=d@s[2]; return (h>-g)&(h<s[4]+g)&(((d-h[:,None]*s[2])**2).sum(1)<(s[3]+g)**2)
    if s[0]=='rev': q=s[2]; m=np.ones(len(P),bool); u=np.hypot(P[:,0]-s[1][0],P[:,1]-s[1][1])*(1 if q[:,0].max()>0 else -1); v=P[:,2]
    else: _,o,x,y,n,q,t=s; d=P-o; h=d@n; m=(h>-g)&(h<t+g); u,v=d[m]@x,d[m]@y
    r=np.zeros(len(u),bool); near=np.full(len(u),1e9); a=q; b=np.roll(q,-1,0)
    for (x0,y0),(x1,y1) in zip(a,b):
        if y0!=y1: c=((y0>v)!=(y1>v)); r^=c&(u<(x1-x0)*(v-y0)/(y1-y0)+x0)
        l=(x1-x0)**2+(y1-y0)**2; f=np.clip(((u-x0)*(x1-x0)+(v-y0)*(y1-y0))/max(l,1e-12),0,1); near=np.minimum(near,np.hypot(u-x0-f*(x1-x0),v-y0-f*(y1-y0)))
    m[m]=np.where(r,near>-g,near<g); return m
def solid(ops,P):
    r=np.zeros(len(P),bool)
    if not len(P): return r
    lo,hi=P.min(0),P.max(0)
    for o,s,b in ops:
        if (b[1]<lo).any() or (b[0]>hi).any(): continue
        t=~r if o!='cut' else r.copy(); t&=((P>b[0]-SKIN)&(P<b[1]+SKIN)).all(1); i=np.flatnonzero(t)      # only the points this step could change
        if len(i): j=i[inside(s,P[i],SKIN if o=='cut' else -SKIN)]; r[j]=o!='cut'
    return r
def pair(a):
    na,A,nb,B=a; la,ha=box(A); lb,hb=box(B); lo,hi=np.maximum(la,lb),np.minimum(ha,hb); d=hi-lo
    if (d<.02).any(): return None
    st=max((d.prod()/1.2e5)**(1/3),.05); n=[int(max(4,min(250,np.ceil(x/st)))) for x in d]; R=np.random.default_rng(1)
    if len(A)>len(B): na,A,nb,B=nb,B,na,A
    G=np.stack(np.meshgrid(*[np.arange(k) for k in n],indexing='ij'),-1).reshape(-1,3); P=lo+(G+R.random(G.shape))*(d/n)
    P=P[solid(A,P)]; P=P[solid(B,P)] if len(P) else P
    return (na,nb,len(P)*d.prod()/len(G),P.min(0),P.max(0)) if len(P) else (na,nb,0,None,None)
def shift(ops,d):
    d=np.array(d,float); f=lambda s:(s[0],s[1]+d,s[2]+d) if s[0]=='box' else (s[0],s[1]+d,s[2]+[0,d[2]]) if s[0]=='rev' else (s[0],s[1]+d,*s[2:])
    return [(o,f(s),(b[0]+d,b[1]+d)) for o,s,b in ops]
def main(M):
    """bodies.json: bodies, context, meant [[a,b,why]], poses {name:{"move":[[[parts],[dx,dy,dz]]],"skip":[parts left out]}}. Each pose checks only what moved."""
    t=time.time(); J=json.load(open(M+'/cad/bodies.json')); C=set(J['context']); B=load(M); N=list(B); ok={tuple(sorted(x[:2])) for x in J.get('meant',[])}
    miss=[b for b in J['bodies'] if b not in B]; assert not miss,miss
    W=[]; who=[]; n0=0; poses={'as drawn':{}}; poses.update(J.get('poses',{}))
    for pn,p in poses.items():
        D={b:np.zeros(3) for b in N}
        for g,d in p.get('move',[]):
            for b in g: D[b]=D[b]+np.array(d,float)
        Q={b:shift(B[b],D[b]) if D[b].any() else B[b] for b in N if b not in p.get('skip',())}; bb={b:box(Q[b]) for b in Q}; L=list(Q)
        for i,x in enumerate(L):
            for y in L[i+1:]:
                if x in C and y in C or tuple(sorted((x,y))) in ok or(pn!='as drawn' and np.allclose(D[x],D[y])): continue
                n0+=1
                if (np.minimum(bb[x][1],bb[y][1])-np.maximum(bb[x][0],bb[y][0])>=.02).all(): W.append((x,Q[x],y,Q[y])); who.append(pn)
    with ProcessPoolExecutor(6) as e: R=[(p,r) for p,r in zip(who,e.map(pair,W,chunksize=2)) if r]
    H=[(p,r) for p,r in R if r[2]>0]
    print(f"{len(N)-len(C)} parts + {len(C)} surroundings, {len(poses)} poses, {n0} pairs, {len(W)} close, {len(H)} clashes, {len(ok)} meant, {time.time()-t:.0f} s")
    for p,r in H: print('  clash',f'[{p}]',r[0],r[1],round(r[2],1),np.round(r[3],1).tolist(),np.round(r[4],1).tolist())
    json.dump(dict(parts=len(N)-len(C),poses=len(poses),clashes=len(H)),open(M+'/out/check.json','w')); return len(H)
if __name__=='__main__': sys.exit(main(sys.argv[1])>0)
