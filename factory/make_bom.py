"""Priced parts list -> factory/parts_list.csv and factory/parts_list.md. basis: found = seen in a search result on 2026-12-22; EST = my estimate, get a quote."""
import csv
F,E='found','EST'
R=[ # section,item,qty,unit,basis,where,url
('Drone (each)','T-Motor F90 2806.5 1300KV motor',4,29.90,F,'T-Hobby; DroneRacingParts','https://www.t-hobby.com/products/brushless-motor-x8-fpv-drones-f90-2806-5'),
('Drone (each)','HQProp 7x4x3 props, set of 4 (2 CW + 2 CCW)',1,5.49,F+' (old listing)','RotorBuilds listing; GetFPV, RaceDayQuads','https://rotorbuilds.com/build/28647'),
('Drone (each)','SpeedyBee F405 V4 55A stack (discontinued: buy while stock lasts, or V5 after checking ArduPilot support)',1,98.00,F,'Unmanned Tech US','https://unmannedtech.us/products/speedybee-f405-v4-stack-bls-55a-4-in-1-esc-fc'),
('Drone (each)','6S1P Molicel P42A 4200 mAh pack, XT60',1,102.00,F,'WREKD','https://wrekd.com/products/6s1p-21-6v-molicel-p42a-4200mah-li-ion-battery-pack'),
('Drone (each)','HGLRC M100-5883 GPS + compass',1,16.99,F,'YohoRC; fpvstorerc','https://yohorc.com/product/hglrc-m100-5883-gps-module/'),
('Drone (each)','RadioMaster RP3 ELRS receiver',1,21.99,F,'Progressive RC','https://www.progressiverc.com/products/radiomaster-rp3-elrs-2-4ghz-receiver'),
('Drone (each)','Analog video transmitter (BETAFPV A03) + Ratel 2 camera',1,55.98,F,'BETAFPV, Caddx dealers','https://blog.dronetrader.com/analog-vs-digital-fpv/'),
('Drone (each)','RunCam Thumb Pro 4K inspection camera',1,79.99,F,'FPVDeals (compares shops)','https://fpvdeals.com/p/runcam-thumb-pro-4k/?loc=x'),
('Drone (each)','Holybro Remote ID module',1,29.59,F,'Holybro','https://holybro.com/products/remote-id'),
('Drone (each)','Carbon tube 16x14 mm, 500 mm (cuts into 4 arms of 109 mm)',1,15.50,F,'Walmart (2 for $30.99)','https://www.walmart.com/ip/6048071839'),
('Drone (each)','PETG-CF filament, 170 g of a 1 kg spool',.17,40.49,F,'Bambu Lab','https://us.store.bambulab.com/collections/carbon-fiber'),
('Drone (each)','PA6-CF filament, 95 g (priced as a 0.5 kg spool)',.19,42.99,F,'Bambu Lab','https://us.store.bambulab.com/collections/carbon-fiber'),
('Drone (each)','Screws, inserts, wire, connectors, 1000 uF 35 V capacitor, strap, pad',1,14.00,E,'McMaster-Carr, Amazon',''),
('Ground kit (one per pilot)','RadioMaster Pocket ELRS radio',1,76.99,F,'HeliDirect; Motion RC','https://www.helidirect.com/products/radiomaster-pocket-elrs-charcoal'),
('Ground kit (one per pilot)','EV800D analog goggles',1,159.99,F,'RaceDayQuads','https://racedayquads.com/products/ev800d-5-8g-40ch-diversity-fpv-goggles-with-dvr'),
('Ground kit (one per pilot)','6S Li-ion balance charger + power supply + fire-safe box',1,150.00,E,'ISDT, HOTA dealers',''),
('Printing','Bambu Lab P1S (enclosed, for PA6-CF and PETG-CF)',6,349.00,F+' (sale; normally $399)','Bambu Lab store','https://mizumakes.com/posts/bambu-lab-extended-black-friday-prices-december-2026/'),
('Printing','Hardened 0.4 mm nozzle set and spare build plate, per printer',6,60.00,E,'Bambu Lab store',''),
('Printing','Filament dryer (PA6-CF must be dry)',2,60.00,E,'Sunlu, Bambu Lab',''),
('Printing','Racks, fume extraction, extinguisher, smoke alarm',1,500.00,E,'Uline, Grainger',''),
('Robots','AR4-MK5 arm: kit $1,229 + motors, drivers, supply $699',3,1928.00,F,'Annin Robotics; StepperOnline','https://anninrobotics.com/6-axis-robot-arm-price'),
('Robots','AR4 printed covers, freight and tax allowance, per arm',3,200.00,E,'Print in house',''),
('Robots','Small Windows PC, USB camera and IO wiring, per arm',3,260.00,E,'Any PC shop',''),
('Conveyors','VEVOR 59 x 23.6 in belt conveyor, adjustable speed, guardrails',2,562.99,F,'VEVOR','https://www.vevor.com/belt-conveyor-c_10439/belt-conveyor-pvc-conveyor-belt59x-23-6-inch-motorized-conveyor-w-guardrails-p_010686970198'),
('Conveyors','Pallet stops, position sensors, motor relay control, 4 pallets',1,300.00,E,'AutomationDirect, Amazon',''),
('Hands','270-degree 20 kg servo (DS3218 class), one per jaw hand',6,18.58,F,'RobotShop (SunFounder SF3218MG)','https://www.robotshop.com/products/sunfounder-sf3218mg-metal-gear-digital-servo-20kg-high-torque'),
('Hands','MGN9 100 mm rail with MGN9C block, two per jaw hand',12,9.99,F,'cncproshop (uxcell)','https://cncproshop.com/products/uxcell-mgn9-100mm-linear-guide-rail-with-mgn9c-carriage-block'),
('Hands','Pololu 4741 gearmotor for the screwdriver hand',3,38.95,F,'Pololu','https://www.pololu.com/product/4741'),
('Hands','12 V vacuum pump',1,25.50,F,'SparkFun','https://www.sparkfun.com/vacuum-pump-12v.html'),
('Hands','12 V valve, two 20 mm cups, vacuum switch, tubing',1,45.00,E,'Amazon, McMaster-Carr',''),
('Hands','USB camera + ring light for the camera hand',1,60.00,E,'Amazon',''),
('Hands','Magnets, steel discs, dowels, pogo contacts, bits, springs, per hand',11,18.00,E,'K&J Magnetics, McMaster-Carr',''),
('Hands','Filament for all hands (PETG-CF + TPU 95A)',1,90.00,E,'Bambu Lab',''),
('Assembly','M1-M5 screw feeder',3,121.69,F,'eBay, Walmart','https://ebay.com/itm/386892374890'),
('Assembly','Heat-set insert press, solder station, crimpers, hand tools',1,450.00,E,'Amazon, Digi-Key',''),
('Assembly','Work benches, trays, screw-down nests',1,900.00,E,'Uline',''),
('Assembly','Caged motor test stand, bench supply, smoke stopper, scale',2,250.00,E,'Amazon',''),
('Safety','Guard panels, interlocked doors, E-stops, safety relay (needs a quote)',3,1500.00,E,'AutomationDirect, Vention',''),
('Safety','Netted indoor flight area, eye protection, battery storage cabinet',1,900.00,E,'Uline, Grainger','')]
secs=list(dict.fromkeys(r[0] for r in R)); tot={s:sum(r[2]*r[3] for r in R if r[0]==s) for s in secs}
with open('factory/parts_list.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['Section','Item','Qty','Unit price USD','Line total USD','Price basis','Where to buy','Link']); [w.writerow([a,b,c,d,round(c*d,2),e,g,h]) for a,b,c,d,e,g,h in R]
fac=[s for s in secs if 'Drone' not in s and 'Ground' not in s]; T=sum(tot[s] for s in fac); est=sum(r[2]*r[3] for r in R if r[0] in fac and r[4]==E)
o=['# Parts list and where to buy','','Prices in USD, before tax and shipping. **found** = seen in a search result on 22 December 2026 (I did not open every shop page, so check before ordering). **EST** = my estimate.','',f'- One drone: **${tot[secs[0]]:,.0f}** in parts',f'- Ground kit: **${tot[secs[1]]:,.0f}** per pilot',f'- Full factory (6 printers, 3 arms, 2 conveyors): **about ${T:,.0f}**, of which ${est:,.0f} is estimated','']
for s in secs:
    o+=[f'## {s}: ${tot[s]:,.0f}','','| Item | Qty | Each | Total | Basis | Where |','|---|---|---|---|---|---|']+[f"| {b} | {c:g} | ${d:,.2f} | ${c*d:,.2f} | {e} | {f'[{g}]({h})' if h else g} |" for a,b,c,d,e,g,h in R if a==s]+['']
open('factory/parts_list.md','w',encoding='utf-8').write('\n'.join(o)); print(tot,'factory',T,'est part',est)
