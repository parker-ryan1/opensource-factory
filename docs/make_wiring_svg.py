o=[];W,H=1500,1010
o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Arial,Helvetica,sans-serif" font-size="12"><rect width="{W}" height="{H}" fill="#fff"/>')
def B(x,y,w,h,t,*s,f="#f4f6f8"):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{f}" stroke="#222" stroke-width="1.4"/><text x="{x+w/2}" y="{y+17}" text-anchor="middle" font-weight="bold">{t}</text>')
    for i,l in enumerate(s): o.append(f'<text x="{x+w/2}" y="{y+33+15*i}" text-anchor="middle" font-size="11">{l}</text>')
R,Y,K,S,G="#c62828","#e07b00","#111","#1565c0","#2e7d32"
def L(c,*p,w=2.5,t=None,at=None):
    o.append(f'<polyline points="{" ".join(f"{a},{b}" for a,b in p)}" fill="none" stroke="{c}" stroke-width="{w}"/>')
    if t: o.append(f'<text x="{at[0]}" y="{at[1]}" fill="{c}" font-size="11">{t}</text>')
def D(x,y,c): o.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{c}"/>')
o.append('<text x="20" y="28" font-size="19" font-weight="bold">5-DOF arm - power and signal wiring</text><text x="20" y="46" font-size="12">Red 12 V, orange 7.4 V, green 5 V / 3.3 V, blue signal. Every ground returns on its own wire to the star point GND*. Terminal numbers are in 03_wiring.md.</text>')
B(20,80,120,66,"PSU","12 V 29 A","LRS-350-12"); B(175,80,90,66,"J0 XT60","input"); B(300,80,90,66,"SW1","main switch"); B(425,80,90,66,"F1","30 A")
for a,b in((140,175),(265,300),(390,425)): L(R,(a,113),(b,113),w=5)
L(R,(515,113),(660,113),w=5,t="12 AWG",at=(535,105)); D(570,113,R)
B(660,80,130,66,"K1 contact","40 A min, NO","cuts BOTH servo rails",f="#ffe9e6")
L(R,(790,113),(1010,113),w=5,t="12V_SW",at=(800,105)); B(850,140,120,66,"TVS1 + C1","5KP15A, 2200 uF","R3 220R bleed"); L(R,(910,113),(910,140)); D(910,113,R)
B(1010,80,120,66,"U4 ACS758","12 V current")
L(R,(1130,113),(1185,113),w=5); L(R,(1185,95),(1185,330),w=5)
for y,f,n,m in((80,"F3 10 A","J2-R","DS51150, 12 V"),(150,"F4 10 A","J2-L","DS51150, 12 V"),(220,"F5 10 A","J3","DS51150, 12 V")):
    L(R,(1185,y+25),(1215,y+25)); B(1215,y,80,50,f); L(R,(1295,y+25),(1340,y+25)); B(1340,y,140,50,n,m)
L(R,(1185,330),(1130,330)); B(1050,305,80,50,"F6 15 A"); L(R,(1050,330),(1000,330)); B(860,290,140,80,"U3 buck","12 V to 7.4 V, 20 A","set BEFORE connecting")
L(Y,(930,370),(930,410),w=4); B(860,410,140,66,"U5 ACS712-20A","7.4 V current","TVS2 5KP8.5A, C2 1000 uF")
L(Y,(1000,443),(1185,443),w=4,t="7V4_SW",at=(1020,435)); L(Y,(1185,390),(1185,625),w=4)
for y,f,n,m in((365,"F7 7.5 A","J1","DS5160, 7.4 V"),(435,"F8 7.5 A","J4","DS5160, 7.4 V"),(505,"F9 3 A","J5","DS3235, 7.4 V"),(575,"F10 3 A","GRIP","DS3235, 7.4 V")):
    L(Y,(1185,y+25),(1215,y+25)); B(1215,y,80,50,f); L(Y,(1295,y+25),(1340,y+25)); B(1340,y,140,50,n,m)
# control
L(R,(570,113),(570,225),(140,225),t="12 V, always on when SW1 is closed",at=(330,218)); B(20,195,120,60,"F2 3 A + D1","SB560 blocks","reversed supply")
L(R,(80,255),(80,300))
B(20,300,120,60,"S1 E-STOP","contact A, NC","terminals 11-12",f="#ffe9e6"); L(R,(140,330),(200,330)); D(170,330,R)
B(200,300,130,60,"S2 RESET","NO, momentary","hold 0.5 s"); B(200,385,130,50,"K2a contact","NO, self-latch"); L(R,(170,330),(170,410),(200,410)); L(R,(330,330),(370,330)); L(R,(330,410),(350,410),(350,330)); D(350,330,R)
B(370,300,110,60,"K2 coil","MY2N 12 VDC","D2 1N4007"); L(R,(480,330),(520,330)); B(520,300,120,60,"Q1 IRLZ44N","low side","R1 10k pull-down"); L(K,(580,360),(580,395),t="GND*",at=(588,392))
L(R,(170,330),(170,287),(655,287),(655,250)); B(600,200,110,50,"K2b contact","NO"); L(R,(655,200),(655,185)); B(600,152,110,36,"K1 coil + D3"); L(R,(710,170),(725,170),(725,146),w=1.5)
o.append('<text x="740" y="164" font-size="11">coil return to GND*</text>')
L(R,(140,240),(160,240),(160,275),(20,275),(10,275),(10,520),(20,520)); B(20,490,120,60,"U2 buck","12 V to 5 V, 5 A","D24V50F5")
# logic
L(G,(140,520),(250,520),t="5 V",at=(180,512)); B(250,480,250,330,"U1 ESP32 DevKit",f="#eef5ff")
pins=[("GPIO26 PERMIT",515),("GPIO27 E-STOP sense",545),("GPIO32 J2 park",575),("GPIO33 J3 park",605),("GPIO34 I 12 V",635),("GPIO35 I 7.4 V",665),("GPIO36 12V_SW sense",695),("GPIO21 SDA / 22 SCL",725),("GPIO25 /OE",755),("3V3, GND",785)]
for t,y in pins: o.append(f'<text x="490" y="{y+4}" text-anchor="end" font-size="11">{t}</text>')
L(S,(500,515),(510,515),(510,330),(520,330),w=1.6)
B(600,520,190,46,"S1 E-STOP contact B","NC 21-22 to GND*",f="#ffe9e6"); L(S,(500,545),(600,545),w=1.6)
B(600,575,190,60,"SW2, SW3 park switches","NC to GND*, on J2 and J3"); L(S,(500,575),(560,575),(560,595),(600,595),w=1.6); L(S,(500,605),(550,605),(550,620),(600,620),w=1.6)
B(600,643,190,68,"Dividers","10k/10k from U4, U5","47k/10k from 12V_SW"); L(S,(500,635),(540,635),(540,665),(600,665),w=1.6); L(S,(500,665),(530,665),(530,682),(600,682),w=1.6); L(S,(500,695),(600,695),w=1.6)
B(600,720,190,90,"U6 PCA9685, 0x40","VCC = 3.3 V","V+ terminal LEFT EMPTY","R2 10k: /OE to 3V3"); L(S,(500,725),(600,740),w=1.6); L(S,(500,755),(600,760),w=1.6); L(G,(500,785),(600,785),w=1.6)
L(S,(790,765),(1100,765),(1100,665),w=2.4); o.append(f'<text x="800" y="783" fill="{S}" font-size="11">PWM only, 24 AWG: CH0 J1, CH1 J2-R, CH2 J2-L, CH3 J3, CH4 J4, CH5 J5, CH6 GRIP</text>')
B(1030,625,140,40,"to servo connector pin 3")
# star
L(K,(60,880),(1440,880),w=7); o.append('<text x="60" y="868" font-size="14" font-weight="bold">GND* star point: one M6 stud in the electronics box</text>')
for i,t in enumerate(["PSU -  12 AWG","J2-R -  16 AWG","J2-L -  16 AWG","J3 -  16 AWG","U3 buck -  14 AWG","7.4 V servos -  one each","K1, K2 / Q1 -  20 AWG","U2 5 V -  20 AWG","ESP32 + PCA9685 -  20 AWG"]):
    x=110+i*155; L(K,(x,880),(x,915)); D(x,880,K); o.append(f'<text x="{x}" y="931" text-anchor="middle" font-size="11">{t}</text>')
o.append('<text x="60" y="965" font-size="12" font-weight="bold">Latch: </text><text x="102" y="965" font-size="12">E-STOP closed + Q1 on (firmware self-test passed) + RESET pressed pulls in K2, which holds itself and closes K1. The E-stop also feeds the K1 coil directly, so it works even if K2 sticks. Only a new RESET press restores them.</text>')
o.append('<text x="60" y="985" font-size="12">Losing servo power lets a raised arm sink. Reversed supply: D1 blocks the control feed, so K1 cannot close and the servo rails stay dead.</text></svg>')
open('docs/wiring.svg','w',encoding='utf8').write('\n'.join(o))
