"""Counting and bagging machine: disc, sealing crank and heat. python bagger/calc/sizing.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../../common"); from sums import *
g=9.81; need('disc motor, 0.59 Nm at 0.35, against 0.5 kg of parts and a brush',.35/(.5*g*.5*.05+.02),'>=',1.5,'x'); need('parts a minute at 0.45 s a slot',60/.45,'>=',60,'')
r=20.; L=82.; S=2.0                                                       # crank mm, link mm, servo Nm
def x(a): return r*math.cos(a)+math.sqrt(L*L-(r*math.sin(a))**2)
need('crank stroke',x(0)-x(math.pi),'>=',39.9,'mm'); a=math.radians(20); f=S/((x(0)-x(0.0001) if 0 else (x(a-.001)-x(a+.001))/.002)/1000); need('sealing force 20 degrees before the end of the crank',f,'>=',60,'N')
hot=130.; k=30.; A=4*math.pi*.004**2-4*math.pi*.0015**2; Rc=.008/(k*A); steat=.010/(2.5*A); air=.010/(.03*.1*.024); back=1/(8*.164*.024*2); q=lambda R:(hot-25)/(R+back); Ts=25+q(1/(.5/steat+1/air))*back     # two female-female steatite (2.5 W/mK) spacers, 10 mm long, whose end screws do not meet, and 10 mm of air (.5: two spacers where Rc counted four)
need('G09 behind the hot bar stays below: ABS or ASA softens near 95 C',Ts,'<=',75,'C'); need('40 W heater: warm-up of a 100x14x6 aluminium bar',100*14*6*2.7e-6*900*105/40,'<=',60,'s'); need('thermal fuse rating above the working heat',192-hot,'>=',30,'C')
W=9*g; need('push at the top to tip it, on its feet',W*.13/.43,'>=',25,'N'); end()
