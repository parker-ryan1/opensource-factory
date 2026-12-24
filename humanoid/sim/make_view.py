"""Turns recorded runs into files for the 3D viewer. Nothing is animated by hand: every pose comes from the physics.
python humanoid/sim/make_view.py OUT_FOLDER "key|Title|run.view|cell.xml|run.txt|captions|shove" ...
Make a recording with: VIEW=run.view humanoid/out/sim.exe fetch > run.txt
captions (optional): "Standing still;1.5=Shoved forward" - text without a time is the note shown until the first timed one.
shove (optional): "time,force x,force y" in seconds and newtons, drawn as an arrow at the chest while the force acts (0.1 s in the simulator).
How a run ended is read from the simulator's own output, so a fall is always captioned as a fall."""
import sys,os,json,re
import numpy as np
import xml.etree.ElementTree as E
from scipy.spatial import cKDTree
OUT=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__)); M=HERE+'/../model/'; os.makedirs(OUT,exist_ok=True); HZ=25
def stl(f):
    b=open(f,'rb').read(); n=int.from_bytes(b[80:84],'little'); return np.frombuffer(b,dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('c','<u2')]),offset=84,count=n)['v'].astype(float)
def nums(s): return [float(x) for x in s.split()]
def parts(xml):
    """bodies in MuJoCo's order, with the meshes and boxes each one carries"""
    r=E.parse(M+xml).getroot(); A={m.get('name'):(m.get('file'),m.get('scale','').startswith('-1')) for m in r.iter('mesh') if m.get('file')}; B=[('world',[],[])]
    for b in r.iter('body'):
        me=[]; bx=[]
        for g in b.findall('geom'):
            if g.get('mesh'): f,mir=A[g.get('mesh')]; me.append([f,mir,g.get('material'),nums(g.get('pos','0 0 0'))])
            elif g.get('class')=='thing' and g.get('type')=='box': bx.append([nums(g.get('pos','0 0 0')),nums(g.get('size')),nums(g.get('rgba','.7 .7 .7 1'))[:3]])
        B.append((b.get('name'),me,bx))
    return B
# the simulator prints a line when a step is finished; the viewer says what the robot does next
NEXT={'tote seen on the bench':'walking to the bench','near the bench':'raising its arms and closing in','at the bench':'sliding both hands under the rims','hands under the rims':'taking the weight','taking the weight':'lifting the tote','lifted':'holding it steady','ready to carry':'backing away with the tote','backed away':'turning and carrying it to the second bench','turned and carried':'stepping up to the second bench','at the second bench':'setting it down','set down':'letting go and backing off'}
def weld(T): _,vid=np.unique(np.round(T.reshape(-1,3)*1e5).astype(int),axis=0,return_inverse=True); return vid.ravel()
def faces(T): n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(n,axis=1); return n/np.maximum(a,1e-15)[:,None],a
def polish(T,reach=.012,turns=4):
    """The display meshes were thinned on a 5 mm grid, which leaves the covers dimpled by a millimetre or so. Average each face's direction with its
    neighbours that point roughly the same way, then ease the corners onto those directions. Edges stay, and no corner moves more than 1.5 mm."""
    T=T[faces(T)[1]>1e-12]; vid=weld(T); k=len(T); V=np.zeros((vid.max()+1,3)); V[vid]=T.reshape(-1,3); V0=V.copy(); tri=vid.reshape(-1,3); u,a=faces(T); mid=T.mean(1)
    pr=cKDTree(mid).query_pairs(reach,output_type='ndarray'); I=np.r_[pr[:,0],pr[:,1],np.arange(k)]; J=np.r_[pr[:,1],pr[:,0],np.arange(k)]; w=a[J]*np.exp(-((mid[I]-mid[J])**2).sum(1)/(2*(reach/2)**2))
    for _ in range(turns):
        g=w*np.maximum(0,(u[I]*u[J]).sum(1)-.6); S=np.c_[[np.bincount(I,g*u[J,c],k) for c in range(3)]].T; l=np.linalg.norm(S,axis=1); ok=l>1e-15; u[ok]=S[ok]/l[ok,None]
    cnt=np.bincount(vid)
    for _ in range(12):
        c=V[tri].mean(1); d=np.repeat(c,3,0)-V[vid]; m=np.repeat(u,3,0); d=m*(d*m).sum(1)[:,None]; V+=np.c_[[np.bincount(vid,d[:,x]) for x in range(3)]].T/cnt[:,None]
    move=V-V0; l=np.linalg.norm(move,axis=1); V=V0+move*np.minimum(1,.0015/np.maximum(l,1e-12))[:,None]; return V[tri],u
def smooth(T,u=None,cos=.72):
    """per-corner normals averaged over neighbouring faces that bend less than about 44 degrees, then welded"""
    n,a=faces(T); u=n if u is None else u; ok=a>1e-12; T,u,a=T[ok],u[ok],a[ok]; vid=weld(T); P=np.round(T.reshape(-1,3)*1e4).astype(int); face=np.repeat(np.arange(len(T)),3); order=np.argsort(vid,kind='stable'); start=np.r_[0,np.flatnonzero(np.diff(vid[order]))+1,len(order)]; N=np.zeros((len(vid),3))
    for i,j in zip(start[:-1],start[1:]):
        c=order[i:j]; f=face[c]; N[c]=(u[f]@u[f].T>cos)@(u[f]*a[f,None])
    N/=np.linalg.norm(N,axis=1)[:,None]; Q=np.c_[P,np.round(N*127).astype(int)]; V,idx=np.unique(Q,axis=0,return_inverse=True); return V,idx.ravel()
runs=[(a.split('|')+['',''])[:7] for a in sys.argv[2:]]; blob=bytearray(); info=dict(meshes={},runs=[])
for key,title,view,xml,txt,cap,shove in runs:
    B=parts(xml); raw=open(view,'rb').read(); nf,nb=np.frombuffer(raw,'<i4',2); assert nb==len(B),(nb,len(B)); D=np.frombuffer(raw,'<f4',offset=8).reshape(nf,nb,7)
    keep=[i for i,b in enumerate(B) if b[1] or b[2]]
    for i in keep:
        for f,*_ in B[i][1]:
            if f in info['meshes']: continue
            T=stl(M+'mesh/'+f); V,idx=smooth(*(polish(T) if re.search('-(cover|visor)',f) and '_hand_' not in f else (T,))); assert np.abs(V[:,:3]).max()<32767; w='<u2' if len(V)<65536 else '<u4'
            def put(a,t):
                while len(blob)%4: blob.append(0)
                o=len(blob); blob.extend(a.astype(t).tobytes()); return o
            info['meshes'][f]=dict(n=len(V),k=len(idx),p=put(V[:,:3],'<i2'),q=put(V[:,3:],'i1'),i=put(idx,w),w=int(w[2]))
    still=[bool(np.abs(D[:,i]-D[:1,i]).max()<1e-6) for i in keep]; move=[i for i,s in zip(keep,still) if not s]; X=D[:,move].copy(); assert np.abs(X[...,:3]).max()<6.5
    q=np.concatenate([np.round(X[...,:3]*5000),np.round(X[...,3:]*32767)],-1).astype('<i2'); open(f'{OUT}/{key}.bin','wb').write(q.tobytes())
    log=open(txt,encoding='utf8').read(); say=[[float(a),NEXT.get(b.strip(),b.strip())] for a,b in re.findall(r'^ +([\d.]+) s  (.{34}) tote',log,re.M) if 'hands moved' not in b]
    note=''; end=(nf-1)/HZ
    for c in filter(None,cap.split(';')):
        a,eq,b=c.partition('=')
        if eq: say.append([float(a),b.strip()])
        else: note=c.strip()
    v=re.search(r'^\w+: (FELL|standing) after',log,re.M); assert v,txt+' has no result line, is the run finished?'; fell=v[1]=='FELL'
    stop=re.search(r'^  stopped: (.+)',log,re.M); got=re.search(r'^  (NOT )?DELIVERED: tote (\d+) mm',log,re.M); steps=re.search(r' steps (\d+)',log)
    if fell: last='Fell over'
    elif stop: last='Stopped: '+stop[1].strip()
    elif got: last=('Not delivered' if got[1] else 'Delivered')+', tote %s mm from its mark'%got[2]
    elif shove: last='Still standing, after %s steps'%steps[1] if int(steps[1]) else 'Still standing, without taking a step'
    else: last='Arrived, still standing'
    late=.3 if fell else 1; say=[c for c in say if c[1]!="done" and c[0]<end-late]+[[round(max(0,end-late),2),last]]
    info['runs'].append(dict(key=key,title=title,frames=int(nf),hz=HZ,note=note,say=say,fell=fell,shove=[float(x) for x in shove.split(',')] if shove else None,bodies=[dict(name=B[i][0],mesh=B[i][1],box=B[i][2],still=None if not s else [round(float(x),5) for x in D[0,i]]) for i,s in zip(keep,still)]))
open(OUT+'/robot.bin','wb').write(blob); info['size']=len(blob); json.dump(info,open(OUT+'/info.json','w'),separators=(',',':'))
print('robot %.1f MB, runs: %s'%(len(blob)/1e6,', '.join('%s %d frames %.1f MB'%(r['key'],r['frames'],os.path.getsize(f"{OUT}/{r['key']}.bin")/1e6) for r in info['runs'])))
