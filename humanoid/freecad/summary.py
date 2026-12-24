"""Prints the strength results as a table and writes results/strength.txt. python summary.py"""
import json, os
from glob import glob
H = os.path.dirname(os.path.abspath(__file__)); L = ['part | load | highest stress, coarse to fine mesh (MPa) | factor on 503 MPa yield, fine | away from held and loaded areas (MPa) | factor there | moves (mm) | elements coarse, fine']
for f in sorted(glob(H + '/results/strength_*.json')):
    r = json.load(open(f)); a, b = r['coarse'], r['fine']
    for c, y in b['cases'].items():
        x = a['cases'][c]; L.append(f"{r['part']} | {c} | {x['peak_MPa']:.0f} to {y['peak_MPa']:.0f} | {y['factor']:.2f} | {x['away_MPa']:.0f} to {y['away_MPa']:.0f} | {y['away_factor']:.2f} | {y['moves_mm']:.2f} | {a['elements']}, {b['elements']}")
free, held = (H + f'/results/strength_hip_bracket_{n}.json' for n in ('pin_free', 'with_back_plate'))
if os.path.exists(free) and os.path.exists(held):
    # The motor's rear pin has 0.15 mm of play. Until it touches, the back plate is free; after that it is held. The stresses add up, so this is an upper limit.
    a, b = (json.load(open(f))['fine']['cases'] for f in (free, held)); L.append('')
    for c in a: k = min(1, .15 / a[c]['bore_moves_mm']); s = k * a[c]['peak_MPa'] + (1 - k) * b[c]['peak_MPa']; L.append(f"hip_bracket and back plate with 0.15 mm of play at the pin | {c} | at most {s:.0f} MPa | factor {503 / s:.2f} | free, the bore would move {a[c]['bore_moves_mm']:.2f} mm, so the pin touches at {100 * k:.0f} % of the load")
open(H + '/results/strength.txt', 'w', newline='\n').write('\n'.join(L) + '\n'); print('\n'.join(L))
