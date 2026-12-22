"""Exploded view (bodies moved apart) from arm_parts.sc"""
import json
from math import *
g=json.load(open('cad/groups.json')); mv={}
def m(p,t):
    for b in sum(g.values(),[]):
        if b.startswith(p): mv[b]=t
base=dict(P01=-150,SO35=-105,DS5160_J1=-60,P03=-20,P22=10,P04_J1=60)
for k,z in base.items(): m(k,(0,0,z))
m('6802_J1',(0,0,95)); m('P05_J1',(0,0,130)); m('P02',(0,0,215))
for k,(a) in enumerate([45,135,225,315,0,90,180,270]):
    for b in (f'P06_{k+1}',f'608_R{k+1}'):
        r=130 if b[0]=='P' else 100; mv[b]=(r*cos(radians(a)),r*sin(radians(a)),215)
m('PIN6_J1',(0,0,300)); m('P07',(0,0,320)); m('P08',(0,0,350)); m('P09',(0,0,385))
U=480
for s,y in (('R',1),('L',-1)):
    m('DS51150_J2'+s,(0,y*10,U)); m('P05_J2'+s,(0,y*50,U)); m('6802_J2'+s,(0,y*85,U)); m('P10'+s,(0,y*140,U)); m('P11'+s,(60,y*260,U)); m('PIN8_S'+s,(0,y*190,U)); m('PIN8_A'+s,(0,y*190,U)); m('P12'+s,(100,y*150,U))
m('P13',(110,0,U)); m('P14',(140,75,U)); m('P15',(140,-75,U)); m('P16_J3',(140,-150,U))
F=330
m('P18',(F,-75,U)); m('P19',(F,0,U)); m('P17',(F,75,U)); m('DS51150_J3',(F,0,U+100)); m('DS5160_J4',(F,0,U+100))
for t in ('J3','J4'): m('P04_'+t,(F,120,U)); m('6802_'+t,(F,170,U)); m('P05_'+t,(F,200,U)); m('608_'+t,(F,-125,U)); m('PIN6_'+t,(F,-125,U))
X=440
m('P20',(X,0,U)); m('P16_J4',(X,-120,U)); m('DS3235_J5',(X+70,0,U)); m('P05_J5',(X+110,0,U)); m('6802_J5',(X+140,0,U)); m('P21',(X+185,0,U)); m('PIN4',(X+225,0,U)); m('P23',(X+235,0,U))
T=X+290
m('P24',(T,0,U)); m('DS3235_G',(T,0,U-90)); m('P26',(T,0,U+35)); m('608_G',(T,0,U+65)); m('P25',(T,0,U+95)); m('P27',(T+60,60,U)); m('P28',(T+60,-60,U))
m('P29',(-150,0,0)); m('P30',(-150,0,90)); m('P31',(-150,150,0))
assert not set(sum(g.values(),[]))-set(mv),set(sum(g.values(),[]))-set(mv)
by={}
for b,t in mv.items(): by.setdefault(tuple(round(x,3) for x in t),[]).append(b)
json.dump({"commands":[{"command":"solid.move","params":{"bodies":bs,"translate":list(t)}} for t,bs in by.items()]},open('cad/explode.json','w'))
D=lambda j,v:{"command":"joint.drive","params":{"joint":j,"value":v,"quiet":True}}
json.dump({"commands":[D('J2',60),D('J3',-75),D('J4',-40),D('Grip',100)]},open('cad/pose_work.json','w'))
json.dump({"commands":[D('J2',115),D('J3',-110),D('J4',-90)]},open('cad/pose_park.json','w'))
