"""Lays each STL on its print face: turned so that face is down, moved to z=0 and centred. Also checks the mesh is closed."""
import json,sys,numpy as np
M=sys.argv[1]
o=json.load(open(M+'/cad/orient.json')); dt=np.dtype([('n','<3f4'),('v','<(3,3)f4'),('a','<u2')])
R={'-Z':np.eye(3),'+Z':np.diag([1,-1,-1]),'-X':np.array([[0,0,-1],[0,1,0],[1,0,0]]),'+X':np.array([[0,0,1],[0,1,0],[-1,0,0]]),'-Y':np.array([[1,0,0],[0,0,-1],[0,1,0]]),'+Y':np.array([[1,0,0],[0,0,1],[0,-1,0]])}
q=2**-.5; R['NE']=R['+X']@np.array([[q,q,0],[-q,q,0],[0,0,1]])          # a face looking halfway between +x and +y
for n,k in o.items():
    p=f'{M}/stl/{n}.stl'; raw=open(p,'rb').read(); c=int.from_bytes(raw[80:84],'little'); t=np.frombuffer(raw[84:84+50*c],dt).copy(); v=t['v'].astype(float)
    T=R[k]; assert abs(np.linalg.det(T)-1)<1e-9
    v=v@T.T; q=v.reshape(-1,3); mn,mx=q.min(0),q.max(0); v-=[(mn[0]+mx[0])/2,(mn[1]+mx[1])/2,mn[2]]
    nn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); a=np.linalg.norm(nn,axis=1); u=nn/np.maximum(a,1e-12)[:,None]
    vol=np.einsum('ij,ij->i',v[:,0],np.cross(v[:,1],v[:,2])).sum()/6
    bed=a[(u[:,2]<-.999)&(v[:,:,2].max(1)<.01)].sum()/2
    ov=a[(u[:,2]<-.7072)&(v[:,:,2].min(1)>.3)].sum()/2
    key=np.round(v.reshape(-1,3),3); _,idx=np.unique(key,axis=0,return_inverse=True); idx=idx.reshape(-1,3)
    e=np.sort(np.concatenate([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]),1); _,cn=np.unique(e,axis=0,return_counts=True)
    t['n']=u; t['v']=v; open(p,'wb').write(raw[:80]+c.to_bytes(4,'little')+t.tobytes())
    print(f"{n:28} size {np.round(mx-mn,1)} vol {vol/1000:7.1f}cm3 bed {bed:7.0f}mm2 overhang>45: {ov:6.0f}mm2 open_edges {(cn%2).sum()}")
