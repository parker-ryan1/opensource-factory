# Inspection station

Weighs a part, photographs it from above and from the side over a glowing plate, then a servo arm sweeps it into the good or reject bin. It learns from good parts and rejects what differs.

![Inspection station](images/machine.png)

**Designed and simulated only.** Nothing has been printed, wired or run on real hardware.

## Before you build
- **Tested on drawn pictures only.** Real shadows and shiny parts will be harder.
- It checks weight, outline, holes and height. It cannot see scratches, cracks or colour.
- Do not use it as the only check on parts that people's safety depends on.
- The sweeper has no guard. It is weak, but keep fingers clear.
- Have someone qualified check it before people work near it.

## Results
- Simulation, running the real control code against a pretend machine: [simulation.txt](results/simulation.txt)
  - good parts: 359 of 360 accepted
  - missing hole: 48 of 48 rejected
  - small hole: 48 of 48 rejected
  - broken edge: 48 of 48 rejected
  - too small: 48 of 48 rejected
  - too short: 48 of 48 rejected
  - light inside: 48 of 48 rejected
  - 8 fault and safety checks pass
- Strength, motor and tipping sums all pass: [sizing.txt](results/sizing.txt). Lines marked ASSUMED need measuring.
- CAD: 36 parts, no clashes: [clash.txt](results/clash.txt). Print files are closed shapes that fit a 256 mm printer; some need supports.

## Build
Parts: [bom.csv](bom.csv), with cut lengths taken from the model. Belts are estimates, so measure first.
1. Bolt the base and mast together. Fit the load cell foot (I02), load cell, spacer (I14) and platform (I03).
2. The platform must touch nothing but the load cell.
3. Fit the cameras, ring light, backdrop and sweeper. Turn the sweeper by hand through its whole swing.

## Wiring
| Signal | ESP32 pin |
|---|---|
| motor power present (through a divider to 3.3 V) | 36 |
| start button | 18 |
| busy light | 5 |
| glowing plate | 23 |
| ring light | 19 |
| sweeper servo | 33 |
| HX711 data | 16 |
| HX711 clock | 17 |

Motor and servo power goes through the E-stop relay. Shared wiring rules are in [common](../common/README.md).

## First start
1. Motors off: press each switch by hand and watch `STATUS` change.
2. Press the E-stop: motor power must go off with the ESP32 unplugged.
3. Home it with a hand on the E-stop.
4. `zero` with the platform empty, then `scale 200` with a known 200 g weight on.
5. `learn` with at least 10 good parts, more if they vary.
6. Check 20 good parts and some you have spoiled on purpose before trusting it.

## Run
```
python inspect/station.py COM6 zero
python inspect/station.py COM6 scale 200
python inspect/station.py COM6 learn gear
python inspect/station.py COM6 check gear
```

Test again: `python inspect/sim.py`, `python inspect/calc/sizing.py`, `sh common/cad/build.sh inspect`. Hardware licence CERN-OHL-P, code MIT, as in the [main page](../README.md).
