"""Adds components, joints and motion studies on top of arm_parts.sc -> arm_master.sc"""
import json
L1,L2,L3=215,175,160; ZS=194; E=L1; W=L1+L2; P=W+127.2
g=json.load(open('cad/groups.json')); C=[]
def cmd(c,**p): C.append({"command":c,"params":p})
for n,b in g.items():
    cmd("component.create",name=n,parent="root",activate=False); cmd("component.move_bodies",bodies=b,component=n)
cmd("occurrence.ground",occurrence="Base:1",grounded=True); cmd("occurrence.ground",occurrence="Electronics:1",grounded=True)
def j(t,n,a,b,pt,z,lim): cmd("joint.as_built",type=t,name=n,a=a,b=b,at={"occurrence":a,"point":pt,"z":z},limits=[lim])
j("revolute","J1","Base","Turret",[0,0,100],[0,0,1],[-125,125])
j("revolute","J2","Turret","UpperArm",[0,0,ZS],[0,-1,0],[-20,115])
j("revolute","J3","UpperArm","Forearm",[E,0,ZS],[0,-1,0],[-110,65])
j("revolute","J4","Forearm","Wrist",[W,0,ZS],[0,-1,0],[-90,90])
j("revolute","J5","Wrist","Tool",[W+90,0,ZS],[1,0,0],[-120,120])
j("revolute","Grip","Tool","Pinion",[P,0,ZS+26],[0,0,-1],[0,143])
j("slider","JawR","Tool","FingerR",[P,0,ZS+26],[0,1,0],[0,30])
j("slider","JawL","Tool","FingerL",[P,0,ZS+26],[0,-1,0],[0,30])
r=12*3.14159265/180
cmd("joint.motion_link",a="Grip",b="JawR",ratio=r); cmd("joint.motion_link",a="Grip",b="JawL",ratio=r)
json.dump({"commands":C},open('cad/asm.json','w'))
