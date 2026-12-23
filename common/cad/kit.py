"""Bought parts and small features used by every machine's CAD, on top of sclib.Doc. mm. Axis is '+x','-x','+y','-y','+z' or '-z'."""
import json,os,sys; from sclib import *
class Kit(Doc):
    def __init__(s): super().__init__(); s.ctx=[]; s.ex=[]; s.metal=[]; s.dark=[]; s.meant=[]
    def pt(s,o,ax,u,v,h):
        g=1 if ax[0]=='+' else -1; h*=g; return {'z':(o[0]+u,o[1]+v,o[2]+h),'x':(o[0]+h,o[1]+u,o[2]+v),'y':(o[0]+u,o[1]+h,o[2]+v)}[ax[1]]
    def b(s,b,x0,x1,y0,y1,z0,z1,k="join"): s.box(b,(min(x0,x1),min(y0,y1),min(z0,z1)),(max(x0,x1),max(y0,y1),max(z0,z1)),k)
    def ob(s,b,o,ax,u0,u1,v0,v1,h0,h1,k="join"): p,q=s.pt(o,ax,u0,v0,h0),s.pt(o,ax,u1,v1,h1); s.b(b,p[0],q[0],p[1],q[1],p[2],q[2],k)
    def c(s,b,o,ax,d,h0,h1,k="join",u=0,v=0):
        a=s.pt(o,ax,u,v,min(h0,h1)); g=1 if ax[0]=='+' else -1; s.cyl(b,a,d,abs(h1-h0),k,tuple(g*(1 if i==ax[1] else 0) for i in 'xyz'))
    def holes(s,b,o,ax,uv,d,h0,h1):
        for u,v in uv: s.c(b,o,ax,d,h0,h1,"cut",u,v)
    def nema(s,b,o,ax,L=40,sh=24,w=42.3):
        """motor whose mounting face is centred on o and whose shaft points along ax"""
        s.ob(b,o,ax,-w/2,w/2,-w/2,w/2,-L,0); sh and s.c(b,o,ax,5,0,sh); s.dark.append(b)
    def nema_holes(s,b,o,ax,t): s.c(b,o,ax,23,-.5,t+.5,"cut"); s.holes(b,o,ax,[(i,j) for i in(-15.5,15.5) for j in(-15.5,15.5)],3.4,-.5,t+.5)
    def bar(s,b,x0,x1,y0,y1,z0,z1): s.b(b,x0,x1,y0,y1,z0,z1,"new"); s.metal.append(b)              # aluminium profile, drawn as a plain bar
    def rail(s,b,o,ax,L,up='z',g=1,h=8,w=12):
        """MGN12 rail: o is the middle of its underside at one end"""
        lo,hi=list(o),list(o); i='xyz'.index(ax); j='xyz'.index(up); k=3-i-j; hi[i]+=L; hi[j]+=g*h; lo[k]-=w/2; hi[k]+=w/2; s.b(b,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]); s.metal.append(b)
    def block(s,b,o,ax,up='z',g=1,L=34.7,W=27,H=13):
        """rail carriage centred on o (a point on the rail's underside line)"""
        i='xyz'.index(ax); j='xyz'.index(up); k=3-i-j; lo,hi=list(o),list(o); lo[i]-=L/2; hi[i]+=L/2; lo[k]-=W/2; hi[k]+=W/2; lo[j]+=g*3; hi[j]+=g*H; s.b(b,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]); lo[i]-=1; hi[i]+=1; lo[k]=o[k]-6.2; hi[k]=o[k]+6.2; lo[j]=o[j]+g*2; hi[j]=o[j]+g*8.2; s.b(b,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],"cut"); s.metal.append(b)
    def world(s,b): s.ctx.append(b)
    def out(s,b,f,face): s.ex.append((b,f,face))
    def finish(s,H,name,main="#e07b1a",second=(),poses=None,colors=None):
        P=[e[0] for e in s.ex]; s.color(main,[b for b in P if b not in second]); second and s.color("#3b4048",list(second)); s.metal and s.color("#b9bec6",[b for b in dict.fromkeys(s.metal) if b in s.seen]); s.dark and s.color("#22252a",[b for b in dict.fromkeys(s.dark)])
        for c,bs in(colors or {}).items(): s.color(c,bs)
        M=os.path.basename(os.path.dirname(os.path.dirname(os.path.join(H,'x')))); s.save(H+'/model.json'); C=[]
        for b,f,_ in s.ex:
            for k in('step','stl'): C.append({"command":f"file.export_{k}","params":{"path":f"{M}/{k}/{f}.{k}","bodies":[b]}})
        C.append({"command":"file.export_step","params":{"path":f"{M}/step/{name}.step","bodies":[b for b in s.seen if b not in s.ctx]}})
        json.dump({"commands":C},open(H+'/export.json','w')); json.dump({f:o for _,f,o in s.ex},open(H+'/orient.json','w')); json.dump({"bodies":[b for b in s.seen if b not in s.ctx],"context":s.ctx,"poses":poses or {},"meant":s.meant},open(H+'/bodies.json','w'))
