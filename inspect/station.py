"""Runs the inspection station. python inspect/station.py COM6 zero | scale 200 | learn gear | check gear     (needs: pip install pyserial numpy opencv-python)
zero: empty platform. scale 200: with a known 200 g weight on. learn: put good parts on one at a time, at least 10, and press START. check: put parts on and press START; each is swept into the good or reject bin.
It compares each part with the good ones: weight, outline seen from above, holes, and height and width seen from the side. It can't see marks, cracks or colour."""
import json,os,sys; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../common/sim']
import numpy as np; from shop import Trouble
GOOD,BAD,PLATE,RING=1,2,3,4; NAMES=('weight g','area','length','width','holes','hole area','smallest hole','outline','outline far','side area','side height','side width')
FLOOR=(1.,.007,.008,.010,.4,.08,.2,.005,.005,.03,.03,.02)                               # smallest allowed difference: grams, then share of the good value (holes: a count)
def blobs(b):
    """labels joined-up areas; returns [(size, touches the picture's edge)]"""
    H_,W=b.shape; par=[]; runs=[]; prev=[]
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for y in range(H_):
        d=np.diff(np.concatenate(([0],b[y].astype(np.int8),[0]))); cur=[]
        for a,e in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1)):
            k=len(par); par.append(k); runs.append((e-a,y in(0,H_-1) or a==0 or e==W)); cur.append((a,e,k))
            for(p,q,j) in prev:
                if p<e and a<q: par[f(k)]=f(j)
        prev=cur
    G={}
    for k,(n,t) in enumerate(runs): r=f(k); g=G.get(r,(0,False)); G[r]=(g[0]+int(n),g[1] or t)
    return list(G.values())
def dark(g):
    """part = dark against the lit background; the cut is halfway between the two"""
    g=g.astype(float); g=(g+np.roll(g,1,0)+np.roll(g,-1,0)+np.roll(g,1,1)+np.roll(g,-1,1))/5; hi=np.percentile(g,98); lo=np.percentile(g,.5)
    if hi-lo<60: return np.zeros(g.shape,bool)
    return g<(hi+lo)/2
def shape(top,side):
    b=dark(top); n=int(b.sum())
    if n<300: raise Trouble('no part seen: is it on the platform and is the light on?')
    if b[0].any() or b[-1].any() or b[:,0].any() or b[:,-1].any(): raise Trouble('part is over the edge of the picture: put it nearer the middle')
    y,x=np.nonzero(b); q=np.stack([x-x.mean(),y-y.mean()],1).astype(float); best=None
    for a in np.radians(np.arange(0,180,3)):
        w=np.ptp(q@(np.cos(a),np.sin(a))); best=(w,a) if best is None or w<best[0] else best
    w,a=min((np.ptp(q@(np.cos(t),np.sin(t))),t) for t in best[1]+np.radians(np.arange(-3,3.1,.5))); l=np.ptp(q@(-np.sin(a),np.cos(a))); h=[s for s,e in blobs(~b) if not e and s>12]; big=[s for s,e in blobs(b) if s>60]
    if len(big)>1: raise Trouble('more than one part on the platform')
    e=int((b[1:]!=b[:-1]).sum()+(b[:,1:]!=b[:,:-1]).sum()); r=np.sqrt((q**2).sum(1)); s=dark(side); m=int(s.sum()); sy,sx=np.nonzero(s) if m else (np.zeros(1),np.zeros(1))
    return [n,l+1,w+1,len(h),sum(h),min(h,default=0),r.mean()/np.sqrt(n),(r**6).mean()**(1/6)/np.sqrt(n),m,np.ptp(sy)+1,np.ptp(sx)+1]
def learn(rows):
    if len(rows)<10: raise Trouble('show it at least 10 good parts')
    A=np.array(rows,float); mid=np.median(A,0); d=A.std(0,ddof=1); tol=[max(4*d[i],FLOOR[i] if i in(0,4) else FLOOR[i]*(mid[i] or 1)) for i in range(len(mid))]
    for i in(9,11): tol[i]=max(tol[i],1.15*float(np.abs(A[:,i]-mid[i]).max()))              # seen from the side, these depend on how the part is turned
    return dict(mid=mid.tolist(),tol=[float(t) for t in tol])
def judge(g,row): return [f'{NAMES[i]} {row[i]:.4g}, should be {g["mid"][i]:.4g} within {g["tol"][i]:.2g}' for i in range(len(row)) if abs(row[i]-g['mid'][i])>g['tol'][i]]
class Station:
    def __init__(s,m,see,path): s.m=m; s.see=see; s.path=path; s.c=json.load(open(path)) if os.path.exists(path) else dict(zero=0,scale=0,kinds={})
    def save(s): json.dump(s.c,open(s.path,'w'),indent=1)
    def raw(s): return float(s.m.do('WEIGH').split()[1])
    def home(s): s.m.set(GOOD,0); s.m.set(BAD,0); s.m.go('HOME'); s.m.set(PLATE,1); s.m.pause(1.)
    def zero(s): s.c['zero']=sum(s.raw() for _ in range(5))/5; s.save()
    def scale(s,g):
        d=sum(s.raw() for _ in range(5))/5-s.c['zero']
        if abs(d)<1000: raise Trouble('the scale did not notice that weight: check its wiring')
        s.c['scale']=g/d; s.save()
    def grams(s):
        if not s.c['scale']: raise Trouble('set the scale first: zero, then scale')
        return (s.raw()-s.c['zero'])*s.c['scale']
    def look(s):
        w=s.grams()
        if w<.5: raise Trouble('nothing on the platform')
        return [w]+shape(*s.see())
    def sweep(s,o):
        s.m.set(o,1); s.m.pause(1.2); s.m.set(o,0); s.m.pause(1.2)
        if abs(s.grams())>1.5: raise Trouble('something is still on the platform')
        s.c['zero']+=.15*(s.raw()-s.c['zero']); s.save()                       # follows slow drift, without trusting any one reading
    def check(s,kind):
        if kind not in s.c['kinds']: raise Trouble(f'it has not learned {kind} yet')
        try: why=judge(s.c['kinds'][kind],s.look())
        except Trouble as e:
            if 'nothing on' in str(e) or 'scale' in str(e): raise
            why=[str(e)]
        s.sweep(BAD if why else GOOD); return why
def cameras(top=0,side=1):
    import cv2; C=[cv2.VideoCapture(i) for i in(top,side)]
    def see():
        P=[]
        for c in C:
            for _ in range(4): ok,p=c.read()                                   # throw away old pictures
            if not ok: raise Trouble('a camera does not answer')
            P.append(cv2.cvtColor(p,cv2.COLOR_BGR2GRAY))
        a=json.load(open(H+'/crop.json')) if os.path.exists(H+'/crop.json') else None                     # [[top,bottom,left,right],[...]]: just the lit area of each picture
        return [p[c[0]:c[1],c[2]:c[3]] for p,c in zip(P,a)] if a else P
    return see
if __name__=='__main__':
    from shop import Usb; a=sys.argv[1:]
    if len(a)<2: sys.exit(__doc__)
    s=Station(Usb(a[0]),cameras(),H+'/station.json')
    def start():
        while not s.m.inputs()[1]: s.m.pause(.1)
    try:
        s.home()
        if a[1]=='zero': s.zero()
        elif a[1]=='scale': s.scale(float(a[2]))
        elif a[1]=='learn':
            R=[]
            while True:
                print(f'good part {len(R)+1}: press START, or Ctrl+C when finished')
                try: start(); R.append(s.look()); print(R[-1]); s.sweep(GOOD)
                except KeyboardInterrupt: break
            s.c['kinds'][a[2]]=learn(R); s.save()
        else:
            while True: start(); w=s.check(a[2]); print('REJECT: '+'; '.join(w) if w else 'good')
    except Trouble as e: sys.exit(f'STOPPED: {e}')
