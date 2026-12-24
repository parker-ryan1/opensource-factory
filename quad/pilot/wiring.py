"""Draws wiring.svg. Run it again after a change: python quad/pilot/wiring.py"""
import os
B = {  # name: x, y, w, lines
 'Battery': (30, 60, 190, ['6S lithium-ion', '4200 mAh, XT60']), 'Speed controller': (30, 230, 190, ['4-in-1, 45 A', '1000 uF capacitor']), '4 motors': (30, 430, 190, ['Check the order with', 'the propellers off']),
 'Flight controller': (420, 230, 230, ['Matek H743-SLIM V4', 'ArduPilot Copter 4.7', 'Keeps it stable, fence,', 'coming home, landing']), '5 V supply': (420, 60, 230, ['3 A, input 30 V or more']),
 'Raspberry Pi Zero 2 W': (850, 60, 230, ['Passes messages and', 'pictures, decides nothing']), 'AI camera': (850, 230, 230, ['Camera Module 3']), 'GPS and compass': (850, 340, 230, ['On the mast']), 'Radio receiver': (850, 450, 230, ['ExpressLRS, 868/915 MHz']),
 'Wi-Fi access point': (1280, 60, 210, ['2.4 GHz, WPA2 or WPA3']), 'AMD Halo': (1280, 230, 210, ['Vision model', 'Safety rules', 'Control panel']), 'Pilot\'s radio': (1280, 450, 210, ['Switch: Loiter / AI / Home', 'Always wins over the AI'])}
W = [('Battery', 'b', 'Speed controller', 't', ['Main power', '12 AWG'], 'p'), ('Battery', 'r', '5 V supply', 'l', ['Battery power, 3 A fuse'], 'p'), ('5 V supply', 'r', 'Raspberry Pi Zero 2 W', 'l', ['5 V to pin 2', 'ground to pin 6'], 'p'),
 ('Speed controller', 'b', '4 motors', 't', ['3 wires to each'], 'p'), ('Speed controller', 'r', 'Flight controller', 'l', ['Battery +, ground,', 'current, S1 to S4'], 's'),
 ('Raspberry Pi Zero 2 W', 'b', 'AI camera', 't', ['Ribbon cable'], 's'), ('Flight controller', 'r', 'AI camera', 'none', [], 's'), ('Raspberry Pi Zero 2 W', 'r', 'Wi-Fi access point', 'l', ['Wi-Fi'], 'w'), ('Wi-Fi access point', 'b', 'AMD Halo', 't', ['Ethernet'], 's'), ('Radio receiver', 'r', 'Pilot\'s radio', 'l', ['Own radio link'], 'w')]
H = lambda n: 46 + 24 * len(B[n][3])
o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1520 590" font-family="Segoe UI,Arial,sans-serif" font-size="16" fill="#1c2a22"><title>Wiring for the camera quad and its AI pilot</title><rect width="1520" height="590" fill="#fff"/>',
     '<rect x="14" y="14" width="1088" height="562" rx="8" fill="#f2f5f2"/><text x="30" y="42" font-weight="700">On the drone</text><rect x="1262" y="14" width="246" height="562" rx="8" fill="#f2f5f2"/><text x="1280" y="42" font-weight="700">On the ground</text>']
C = dict(p='stroke="#b3261e" stroke-width="4"', s='stroke="#0b6b3a" stroke-width="3"', w='stroke="#2456a6" stroke-width="3" stroke-dasharray="9 7"')
def at(n, s): x, y, w, _ = B[n]; h = H(n); return dict(r=(x + w, y + h / 2), l=(x, y + h / 2), t=(x + w / 2, y), b=(x + w / 2, y + h))[s]
def label(x, y, lines, mid=True):
    for i, t in enumerate(lines): o.append(f'<text x="{x}" y="{y + i * 19}" font-size="14"{" text-anchor=\"middle\"" if mid else ""}>{t}</text>')
for a, s, b, e, t, k in W:
    if e == 'none': continue
    p, q = at(a, s), at(b, e); o.append(f'<path d="M{p[0]} {p[1]}L{q[0]} {q[1] if s in "tb" else p[1]}" fill="none" {C[k]}/>')
    if s == 'b': label(p[0] + 12, (p[1] + q[1]) / 2 - 9 * (len(t) - 1) + 5, t, False)
    else: label((p[0] + q[0]) / 2, p[1] - 10 - 19 * (len(t) - 1), t)
fx, fy = 650, 230   # the flight controller's three signal cables, each in its own lane
for y0, lane, y1, x1, t in ((250, 690, 142, 850, ['Tx7 to pin 10, Rx7 to pin 8, ground']), (300, 690, 375, 850, ['5 V, ground, Tx2, Rx2, CL1, DA1']), (340, 670, 485, 850, ['5 V, ground, Tx6, Rx6'])):
    o.append(f'<path d="M{fx} {y0}H{lane}V{y1}H{x1}" fill="none" {C["s"]}/>')
label(700, 195, ['Tx7 to pin 10', 'Rx7 to pin 8', 'and ground'], False); label(700, 332, ['5 V, ground, Tx2,', 'Rx2, CL1, DA1'], False); label(700, 442, ['5 V, ground,', 'Tx6, Rx6'], False)
for n, (x, y, w, L) in B.items():
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{H(n)}" rx="6" fill="#fff" stroke="#1c2a22" stroke-width="2"/><text x="{x + 14}" y="{y + 29}" font-weight="700">{n}</text>' + ''.join(f'<text x="{x + 14}" y="{y + 53 + 24 * i}" font-size="15">{t}</text>' for i, t in enumerate(L)))
o.append('<g font-size="14"><path d="M300 545h44" stroke="#b3261e" stroke-width="4"/><text x="352" y="550">Power</text><path d="M430 545h44" stroke="#0b6b3a" stroke-width="3"/><text x="482" y="550">Signal cable</text><path d="M600 545h44" stroke="#2456a6" stroke-width="3" stroke-dasharray="9 7"/><text x="652" y="550">Radio</text></g></svg>')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wiring.svg'), 'w', encoding='utf8', newline='\n').write('\n'.join(o))
