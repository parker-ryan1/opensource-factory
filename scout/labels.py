"""Bin labels and the program that finds and reads them in a picture. Needs only numpy and Pillow.
python scout/labels.py make 1 30      draws labels for bins 1 to 30 on A4 pages (labels_1.png, ...). Print at 300 dpi, 100 percent size: each label is 36 mm wide.
python scout/labels.py read photo.jpg
A label is a black square of 8 x 8 cells. The inner 6 x 6 hold a bin number from 0 to 65535, three corner marks that show which way is up, and a check code that throws out misreadings."""
import sys,numpy as np
from PIL import Image,ImageDraw
N=8; MARK={(0,0):1,(0,5):1,(5,0):1,(5,5):0}; CELLS=[(r,c) for r in range(6) for c in range(6) if (r,c) not in MARK]
def crc(v):
    c=0xFFFF
    for i in range(15,-1,-1): c=((c<<1)^(0x1021 if ((c>>15)^(v>>i))&1 else 0))&0xFFFF
    return c
def cells(v):
    b=(v<<16)|crc(v); g=np.zeros((N,N),bool); [g.__setitem__((r+1,c+1),bool(m)) for (r,c),m in MARK.items()]; [g.__setitem__((r+1,c+1),bool(b>>(31-i)&1)) for i,(r,c) in enumerate(CELLS)]; return g          # True = white
def value(g):
    """bin number from an 8 x 8 grid of white or black, or None"""
    if g[0].any() or g[-1].any() or g[:,0].any() or g[:,-1].any(): return None
    q=g[1:7,1:7]
    for _ in range(4):
        if all(q[p]==bool(m) for p,m in MARK.items()):
            b=0
            for p in CELLS: b=b<<1|int(q[p])
            if crc(b>>16)==b&0xFFFF: return b>>16
        q=np.rot90(q)
    return None
def draw(v,cell=53):
    I=Image.new('L',((N+2)*cell,(N+2)*cell),255); d=ImageDraw.Draw(I); g=cells(v); [d.rectangle(((c+1)*cell,(r+1)*cell,(c+2)*cell-1,(r+2)*cell-1),fill=0) for r in range(N) for c in range(N) if not g[r,c]]; d.text((cell*1.2,(N+1)*cell+8),f'bin {v}',fill=0,font_size=cell*.7); return I
def blur(a,n):
    p=np.pad(a,((n+1,n),(n+1,n)),'edge').cumsum(0).cumsum(1); w=2*n+1; return (p[w:,w:]-p[:-w,w:]-p[w:,:-w]+p[:-w,:-w])/w/w
def runs(b):
    """joined-up dark areas as lists of (row, start, end)"""
    par=[]; R=[]; prev=[]
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for y in range(len(b)):
        d=np.diff(np.concatenate(([0],b[y].astype(np.int8),[0]))); cur=[]; i=0
        for a,e in zip(np.flatnonzero(d==1).tolist(),np.flatnonzero(d==-1).tolist()):
            k=len(par); par.append(k); R.append((y,a,e)); cur.append((a,e,k))
            while i<len(prev) and prev[i][1]<=a: i+=1                          # both rows run left to right, so step along them together
            j=i
            while j<len(prev) and prev[j][0]<e: par[f(k)]=f(prev[j][2]); j+=1
        prev=cur
    G={}
    for k,r in enumerate(R): G.setdefault(f(k),[]).append(r)
    return G.values()
def warp(c):
    """maps the unit square to four corners, clockwise from the first"""
    A=[];B=[]
    for (u,v),(x,y) in zip(((0,0),(1,0),(1,1),(0,1)),c): A+=[[u,v,1,0,0,0,-u*x,-v*x],[0,0,0,u,v,1,-u*y,-v*y]]; B+=[x,y]
    return np.append(np.linalg.solve(np.array(A,float),np.array(B,float)),1).reshape(3,3)
def find(I):
    """[(bin number, x, y, width in pixels)] for every label in the picture"""
    a=np.asarray(I.convert('L') if hasattr(I,'convert') else I,float); H,W=a.shape; m=blur(a,max(12,W//40)); b=blur(a,1)<m-12;                    # a light blur first, so camera noise doesn't look like thousands of specks
    out={}
    for g in runs(b):
        if len(g)<16: continue
        g=np.array(g); h=np.ptp(g[:,0])+1; w=g[:,2].max()-g[:,1].min(); n=(g[:,2]-g[:,1]).sum()
        if not(16<=h<=H*.8 and .4<w/h<2.5 and n>.3*w*h*.5): continue
        P=np.concatenate([np.stack([g[:,1],g[:,0]],1),np.stack([g[:,2],g[:,0]],1),np.stack([g[:,1],g[:,0]+1],1),np.stack([g[:,2],g[:,0]+1],1)]).astype(float)
        for t in(0,.39,.785,-.39):                                              # the corners are the points that stick out furthest, tried at four tilts
            c,s=np.cos(t),np.sin(t); u,v=P[:,0]*c+P[:,1]*s,-P[:,0]*s+P[:,1]*c; C=P[[np.argmin(u+v),np.argmax(u-v),np.argmax(u+v),np.argmin(u-v)]]
            if min(np.hypot(*(C[i]-C[i-1])) for i in range(4))<12: continue
            try: M=warp(C)
            except np.linalg.LinAlgError: continue
            k=(np.arange(N*3)+.5)/(N*3); U,V=np.meshgrid(k,k); q=M@np.stack([U.ravel(),V.ravel(),np.ones(U.size)]); x,y=q[0]/q[2]-.5,q[1]/q[2]-.5; x0,y0=np.clip(np.floor(x).astype(int),0,W-2),np.clip(np.floor(y).astype(int),0,H-2); fx,fy=np.clip(x-x0,0,1),np.clip(y-y0,0,1)
            z=(a[y0,x0]*(1-fx)*(1-fy)+a[y0,x0+1]*fx*(1-fy)+a[y0+1,x0]*(1-fx)*fy+a[y0+1,x0+1]*fx*fy).reshape(N*3,N*3)[1::3,1::3]; lo,hi=np.percentile(z,20),z.max()
            if hi-lo<25: continue
            r=value(z>(lo+hi)/2)
            if r is not None: e=C.mean(0); out[(r,round(e[0]/8),round(e[1]/8))]=(r,float(e[0]),float(e[1]),float(np.hypot(*(C[1]-C[0])))); break
    return list(out.values())
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)==3 and a[0]=='make':
        L=list(range(int(a[1]),int(a[2])+1)); s=draw(0).width
        for p in range(0,len(L),20):
            I=Image.new('L',(2480,3508),255); [I.paste(draw(v),(120+i%4*560,140+i//4*650)) for i,v in enumerate(L[p:p+20])]; I.save(f'labels_{p//20+1}.png',dpi=(300,300)); print(f'labels_{p//20+1}.png')
    elif len(a)==2 and a[0]=='read': [print(f'bin {v} at {x:.0f},{y:.0f}') for v,x,y,w in find(Image.open(a[1]))]
    else: print(__doc__)
