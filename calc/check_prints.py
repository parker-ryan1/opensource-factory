"""Checks every print file: closed surface, consistent facing, positive volume, fits the printer. python calc/check_prints.py"""
import glob,sys,numpy as np
BED=(256,256,256); bad=0; tot=0
for d in('stl','hands/stl','quad/stl','sorter/stl','cart/stl','binlift/stl','tower/stl','unloader/stl','scout/stl','driver/stl','inspect/stl','bagger/stl','packer/stl'):
    for f in sorted(glob.glob(d+'/*.stl')):
        b=open(f,'rb').read(); n=int.from_bytes(b[80:84],'little'); assert len(b)==84+50*n,f
        t=np.frombuffer(b[84:],np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]))['v'].astype(float)
        _,ix=np.unique(np.round(t.reshape(-1,3),4),axis=0,return_inverse=True); ix=ix.reshape(-1,3); ix=ix[(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,0]!=ix[:,2])]
        e=np.concatenate([ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]]); N=ix.max()+1; k=np.sort(e[:,0].astype(np.int64)*N+e[:,1]); r=np.sort(e[:,1].astype(np.int64)*N+e[:,0]); opened=int((k!=r).sum())
        vol=np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6000; s=np.ptp(t.reshape(-1,3),axis=0)
        ok=opened==0 and vol>0 and all(a<=b for a,b in zip(sorted(s),BED)); bad+=not ok; tot+=1
        if not ok: print('FAIL',f,'size',s.round(1),'vol',round(vol,2),'unmatched edges',opened)
print(tot,'print files,',bad,'failed'); sys.exit(bad>0)
