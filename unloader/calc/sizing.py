"""Print farm unloader: lift belts, worm gear, peel force and tipping. python unloader/calc/sizing.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+"/../../common"); from sums import *
g=9.81; TRAY=5.2; SHEET=.35; PRINT=1.0; F=(TRAY+SHEET+PRINT)*g; r=.00637     # kg [EST]; 20-tooth GT2 pulley, 40 mm a turn
eff=.45; T=F*r*1.3; need('lift: 0.4 Nm motor at 0.2 through a 30:1 worm at 45 percent',.2*30*eff/T,'>=',3,'x'); lead=1.6; need('worm holds by friction: friction angle 5.7 (0.1) less its slope 1.9 deg',5.7-1.9,'>=',2,'deg'); need('lift speed at 600 rpm',600/60*40/30,'>=',10,'mm/s')
need('each lift belt, 10 mm steel-cored GT2, limit 100 N',F/2*1.5,'<=',100,'N'); need('lift shaft twist, 8 mm steel, 230 mm from the worm',F/2*r*.23/(7.9e10*math.pi*.008**4/32)*r*1000,'<=',.1,'mm')
PEEL=40.; print(f"     ASSUMED: {PEEL:.0f} N to start peeling a sheet by its tab. Measure yours with a spring scale; the limit is 90 N.")
need('peel by lifting the tab: worm lift force',.2*30*eff/r-F,'>=',PEEL*3,'N'); need('jaw pull, 0.59 Nm motor at 0.35, after belts',.35/r*.85,'>=',PEEL,'N')
S=2.0; f=S/.015; grip=f*23/61; need('jaw grip: 2 Nm servo, 15 mm horn, printed teeth at 0.5 friction, two faces',grip*.5*2,'>=',PEEL*1.2,'N')
A=1.2e4*.0; need('bridge sag, 2020, 348 mm, under the peel load',deflect(PEEL*2,348,7e4,.7e4),'<=',.5,'mm'); need('side rail twist: tray hangs forward of the posts',F*.09,'<=',12,'Nm')
W=(12+TRAY)*g; tip=60*1.5-W*.19; need('floor bolts, 60 N pull at 1.5 m',max(tip,0)/.42/2,'<=',500,'N'); print('     Unbolted it',('TIPS' if tip>0 else 'stays up'),'with that pull, so bolt it to the floor and to the printer stand.'); end()
