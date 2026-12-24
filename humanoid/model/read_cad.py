"""Turns the 3D design into rigid links: weight, balance point, inertia, joint axes and a light display mesh.
python humanoid/model/read_cad.py EXPORT_FOLDER   (a copy of the design with one STL per different part)
Writes links.json and mesh/*.stl beside this file. Only needed again when the 3D design changes."""
import json,re,sys,os
import numpy as np
X=sys.argv[1]; HERE=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(X+'/uses.json')); P=X+'/project/'
RHO={'7075-T6':2.81,'6061-T6':2.70,'304 stainless':8.0,'1018 steel':7.87,'PETG':1.27,'PA12':1.01,'ABS':1.04,'FR4':1.85,'polycarbonate':1.20}
def stl(f):
    b=open(f,'rb').read(); n=int.from_bytes(b[80:84],'little')
    return np.frombuffer(b,dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('c','<u2')]),offset=84,count=n)['v'].astype(float)
def solid(T):
    """volume, centroid and inertia about the origin (density 1) from signed tetrahedra"""
    a,b,c=T[:,0],T[:,1],T[:,2]; v=np.einsum('ij,ij->i',a,np.cross(b,c))/6; V=v.sum(); s=a+b+c; m=(v[:,None]*s/4).sum(0)
    S=np.einsum('i,ij,ik->jk',v/20,s,s)+sum(np.einsum('i,ij,ik->jk',v/20,q,q) for q in(a,b,c)); return V,m/V,S
def text(p): return open(P+p+'.txt',encoding='utf8').read()
def frames(p,args):
    t=text(p); env={m[0]:float(m[1]) for m in re.findall(r'param (\w+): \w+ = ([-\d.]+)',t)}
    for a in filter(None,args.split(', ')): k,v=a.split(':'); env[k]=float(v)
    F={}
    for n,o,z,x in re.findall(r'frame (\w+) = place\(origin: \[([^\]]*)\], z: \[([^\]]*)\], x: \[([^\]]*)\]\)',t):
        g=lambda s:np.array([eval(q,{},env) for q in s.split(',')],float); z,x=g(z),g(x); R=np.c_[x,np.cross(z,x),z]; M=np.eye(4); M[:3,:3]=R; M[:3,3]=g(o); F[n]=M
    return F
U={u['name']:u for u in D['U']}
def flip(M):
    z,x=M[:3,2]*[-1,1,1],M[:3,0]*[-1,1,1]; N=np.eye(4); N[:3,:3]=np.c_[x,np.cross(z,x),z]; N[:3,3]=M[:3,3]*[-1,1,1]; return N
for u in U.values():
    u['F']=frames(u['part'],u['args'])
    if u['mirror']: u['F']={k:flip(v) for k,v in u['F'].items()}
def side(n): return n.startswith(('leg_r','arm_r'))
# poses of every body with every joint at zero (mirrored limbs are worked out as left limbs, then reflected)
J=[j for j in D['J'] if not side(j['a']) and not side(j['b'])]; Rz=lambda q:np.array([[np.cos(q),-np.sin(q),0,0],[np.sin(q),np.cos(q),0,0],[0,0,1,0],[0,0,0,1.]])
def poses(q={}):
    T={'pelvis':np.eye(4)}; todo=list(J)
    while todo:
        left=[]
        for j in todo:
            a,fa=j['a'].rsplit('.',1); b,fb=j['b'].rsplit('.',1)
            if a in T: T[b]=T[a]@U[a]['F'][fa]@Rz(q.get(j['name'],0))@np.linalg.inv(U[b]['F'][fb])
            elif b in T: T[a]=T[b]@U[b]['F'][fb]@Rz(-q.get(j['name'],0))@np.linalg.inv(U[a]['F'][fa])
            else: left.append(j)
        assert len(left)<len(todo),left; todo=left
    return T
# check the maths against the places the CAD program itself prints
at={}
for j in J:
    m=re.search(r'at: (-?[\d.]+) deg',j['rest']); at[j['name']]=np.radians(float(m[1])) if m else 0
for j in J:
    m=re.search(r'follows: (\w+), ratio: ([-\d./ ]+)',j['rest'])
    if m: at[j['name']]=0. # a linkage follows from the pose it is drawn in
A=poses(at); worst=0
for l in open(X+'/places.txt',encoding='utf8'):
    m=re.match(r'main.asm#(\S+) .*origin \[([^\]]*)\]',l)
    if m and m[1] in A: e=np.abs(A[m[1]][:3,3]-np.array([float(x) for x in m[2].split(',')])).max(); worst=max(worst,e); e>.01 and print(m[1],e)
print('largest difference from the CAD program: %.4f mm'%worst); assert worst<.01
T0=poses()
# links: bodies joined by fixed joints, plus the small linkage pieces lumped with the part that carries them
LUMP={'act_l_tilt','act_r_tilt','act_l_top','act_r_top','leg_l.crank_a_pitch','leg_l.crank_b_pitch','leg_l.crank_a_turn','leg_l.crank_b_turn','leg_l.rod_a_roll','leg_l.rod_b_roll'}
SKIP={'leg_l.rod_a_pitch','leg_l.rod_b_pitch'}
up={n:n for n in T0}
def find(n):
    while up[n]!=n: n=up[n]
    return n
for j in J:
    if j['kind']=='fixed' or j['name'] in LUMP or j['name'] in SKIP: up[find(j['b'].rsplit('.',1)[0])]=find(j['a'].rsplit('.',1)[0])
# the push rods hang from the foot in the design; their weight belongs mostly to the shin
def cluster(T,h=2.5):
    """light display mesh: merge corners that share a small cube"""
    k=np.round(T.reshape(-1,3)/h).astype(int); _,f,i=np.unique(k,axis=0,return_index=True,return_inverse=True); i=i.reshape(-1,3)
    s=np.zeros((len(f),3)); np.add.at(s,i.ravel(),T.reshape(-1,3)); s/=np.bincount(i.ravel())[:,None]
    i=i[(i[:,0]!=i[:,1])&(i[:,1]!=i[:,2])&(i[:,0]!=i[:,2])]; return s[i]
def save(f,T):
    a=np.zeros(len(T),dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('c','<u2')])); a['v']=T
    open(f,'wb').write(b'\0'*80+len(T).to_bytes(4,'little')+a.tobytes())
COL=lambda p,t:('trim' if p.startswith('chest_line') else 'visor' if p.startswith('visor') else 'rubber' if 'TPU' in t else 'cover' if 'PETG' in t else 'dark' if 'mass' in t or 'ABS' in t or 'FR4' in t else 'metal')
os.makedirs(HERE+'/mesh',exist_ok=True); L={}; vol={}
for n in T0:
    u=U[n]; t=text(u['part']); g=stl(f"{X}/out/zz{u['v']}.stl"); 
    if u['mirror']: g=(g*[-1,1,1])[:,::-1]
    M=T0[n]; g=g@M[:3,:3].T+M[:3,3]; V,c,S=solid(g); assert V>0,(n,V)
    m=re.search(r'\bmass ([\d.]+) g',t); d=re.search(r'density: ([\d.]+)',t); mat=re.search(r'material "([^"]+)"',t)[1]
    kg=float(m[1])/1000 if m else V*(float(d[1])/1000 if d else RHO[mat]*1e-6)
    l=L.setdefault(find(n),dict(bodies=[],m=0,mc=np.zeros(3),S=np.zeros((3,3)),tri={})); l['bodies'].append(n); l['m']+=kg; l['mc']+=kg*c; l['S']+=kg/V*S
    l['tri'].setdefault(COL(u['part'],t),[]).append(cluster(g,2.5 if ".hand." in n else 5))
out={}
for r,l in L.items():
    c=l['mc']/l['m']; S=l['S']-l['m']*np.outer(c,c); I=np.trace(S)*np.eye(3)-S
    col={}
    for k,v in l['tri'].items(): q=np.concatenate(v); save(f"{HERE}/mesh/{r.replace('.','_')}-{k}.stl",q/1000); col[k]=len(q)
    allv=np.concatenate([x for v in l['tri'].values() for x in v]).reshape(-1,3)
    out[r]=dict(kg=l['m'],com=(c/1000).tolist(),I=(I*1e-6).tolist(),box=[(allv.min(0)/1000).tolist(),(allv.max(0)/1000).tolist()],mesh=col,bodies=l['bodies'])
joints=[]
for j in J:
    if j['kind']=='fixed' or j['name'] in LUMP|SKIP: continue
    a,fa=j['a'].rsplit('.',1); M=T0[a]@U[a]['F'][fa]; m=re.search(r'limit: (-?\d+)\.\.(-?\d+)',j['rest']); f=re.search(r'follows: (\w+), ratio: ([-\d./ ]+)',j['rest'])
    f0=re.search(r'at: (-?[\d.]+) deg',next((q['rest'] for q in J if f and q['name']==j['name'].rsplit('.',1)[0]+'.'+f[1]),''))
    joints.append(dict(name=j['name'],start=float(f0[1]) if f0 else 0,parent=find(a),child=find(j['b'].rsplit('.',1)[0]),at=(M[:3,3]/1000).tolist(),axis=np.round(M[:3,2],6).tolist(),limit=[int(m[1]),int(m[2])] if m else None,follows=(j['name'].rsplit('.',1)[0]+'.'+f[1]) if f else None,ratio=eval(f[2]) if f else None))
json.dump(dict(links=out,joints=joints),open(HERE+'/links.json','w'),indent=1)
l=sum(v['kg'] for k,v in out.items() if k.startswith('leg_l')); a=sum(v['kg'] for k,v in out.items() if k.startswith('arm_l'))
tot=sum(v['kg'] for v in out.values())+l+a; print('leg %.3f kg, arm %.3f kg, whole robot %.2f kg, %d display triangles'%(l,a,tot,sum(sum(v['mesh'].values()) for v in out.values())))
for k,v in out.items(): print('%-26s %6.3f kg  com %s  box %s %s'%(k,v['kg'],np.round(v['com'],3),np.round(v['box'][0],3),np.round(v['box'][1],3)))
