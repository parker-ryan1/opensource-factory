"""Small helper that writes SolidCraft command scripts (mm, Z up)."""
import json
from math import *
class Doc:
    def __init__(s): s.C=[]; s.seen=[]; s.n=0
    def cmd(s,c,**p): s.C.append({"command":c,"params":p})
    def _op(s,b,k):
        s.n+=1
        if b not in s.seen: s.seen.append(b); return dict(operation="new",body_name=b,name=f"{b}_{s.n}")
        return dict(operation=k,targets=[b],name=f"{b}_{s.n}")
    def box(s,b,lo,hi,k="join"):
        s.cmd("solid.box",length=round(hi[0]-lo[0],4),width=round(hi[1]-lo[1],4),height=round(hi[2]-lo[2],4),corner=[round(x,4) for x in lo],**s._op(b,k))
    def cyl(s,b,base,d,h,k="join",axis=(0,0,1)):
        s.cmd("solid.cylinder",diameter=d,height=round(h,4),base=[round(x,4) for x in base],axis=[round(x,6) for x in axis],**s._op(b,k))
    def poly(s,b,pts,z0,h,k="join",o=(0,0),ang=0):
        """polygon in a horizontal plane at z0, turned by ang about Z at o, extruded up by h"""
        c,q=cos(radians(ang)),sin(radians(ang)); nm=f"sk_{b}_{s.n}"
        s.cmd("sketch.create",plane={"origin":[o[0],o[1],z0],"x_dir":[c,q,0],"y_dir":[-q,c,0]},name=nm)
        s.cmd("sketch.line",points=[[round(x,4),round(y,4)] for x,y in pts],closed=True); s.cmd("sketch.finish")
        s.cmd("solid.extrude",sketch=nm,distance=h,**s._op(b,k))
    def vpoly(s,b,pts,o,xd,t,k="join"):
        """polygon in a vertical plane: u along horizontal direction xd, v = Z; extruded by t to the right of xd, centred"""
        nx,ny=xd[1],-xd[0]; nm=f"sk_{b}_{s.n}"
        s.cmd("sketch.create",plane={"origin":[round(o[0]-nx*t/2,5),round(o[1]-ny*t/2,5),o[2]],"x_dir":[xd[0],xd[1],0],"y_dir":[0,0,1]},name=nm)
        s.cmd("sketch.line",points=[[round(x,4),round(y,4)] for x,y in pts],closed=True); s.cmd("sketch.finish")
        s.cmd("solid.extrude",sketch=nm,distance=t,**s._op(b,k))
    def color(s,c,bs): s.cmd("appearance.assign",bodies=bs,color=c)
    def save(s,p): json.dump({"commands":s.C},open(p,"w")); print(p,len(s.C),"commands",len(s.seen),"bodies")
def rect(x0,x1,y0,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
