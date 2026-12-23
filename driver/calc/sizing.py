"""Screwdriving robot: press force, frame bend, motors. python driver/calc/sizing.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../../common"); from sums import *
g=9.81; PRESS=30.; HEAD=1.6; F=PRESS+HEAD*g                                  # N on the bit; kg moving up and down [EST]
need('z motor, 0.4 Nm at half, screw 8x2',.2/(screw_torque(F,7,2)+.03),'>=',2,'x'); need('gantry bend down, 2040 on edge, 480 mm',deflect(PRESS,480,7e4,2.7e4),'<=',.1,'mm')
T=PRESS*.132*1000; J=1.2e3; need('gantry twist moves the bit (box 20x40 closed estimate)',T*240/2/(2.6e4*1.2e4)*250,'<=',.5,'mm'); need('x rail block tipping load, two MGN12 blocks at 13 Nm each',PRESS*.132+HEAD*g*.06,'<=',8,'Nm')
SPR=2*PRESS/2/6; need('driver spring rate for 30 N at 6 mm, each of two',SPR,'<=',6,'N/mm'); need('table motor, 0.4 Nm at half, 2.5 kg at 1 m/s2',.2/.00637/(2.5+2.5*g*.02+4),'>=',2,'x')
need('driving torque for M3 into a brass insert, limit set at 0.6 Nm: M3 8.8 steel limit 1.2',1.2/.6,'>=',1.8,'x'); need('part must be held: twist on a 60 mm part',.6/.03,'<=',30,'N'); need('screw held by suction: 60 kPa under a 5.5 mm head less the 2.5 mm hex, 0.6 g screw',60e3*math.pi/4*(5.5**2-2.5**2)*1e-6*.3/(.0006*g),'>=',5,'x'); end()
