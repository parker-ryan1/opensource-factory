# Box packing cell

A plunger pushes a flat, creased cardboard blank through a frame so its walls fold up. A slide moves the box to the filling place, a curved plough folds the lid over, and a peel-off label holds it shut.

Drawn for one box size: 160 x 120 x 60 mm.

![Box packing cell](images/machine.png)

**Designed and simulated only.** Nothing has been printed, wired or run on real hardware.

## Before you build
- **Folding is the big unknown.** Cardboard thickness, creases and damp all change it, and the simulation cannot test that.
- Someone lays each blank and fills each box.
- The plunger can crush fingers. Do not run it with the guard open.
- Have someone qualified check it before people work near it.

## Results
- Simulation, running the real control code against a pretend machine: [simulation.txt](results/simulation.txt)
  - 40 boxes, 38 s each with a quick person
  - 10 fault and safety checks pass
- Strength, motor and tipping sums all pass: [sizing.txt](results/sizing.txt). Lines marked ASSUMED need measuring.
- CAD: 114 parts in 4 positions, no clashes: [clash.txt](results/clash.txt). Print files are closed shapes that fit a 256 mm printer; some need supports.

## Build
Parts: [bom.csv](bom.csv), with cut lengths taken from the model. Belts are estimates, so measure first.
1. **Make the forming corners (P02) and plunger (P03) first, and push one box through by hand with a scale.** The limit is 100 N; I assumed 30 N.
2. If that works, build the frame, table blocks and slide.
3. Fit the plunger, plough, side guides, roller and label unit. Thread the backing paper round the peel edge (P14).

## Wiring
| Signal | ESP32 pin |
|---|---|
| P motor step, direction | 25, 26 |
| S motor step, direction | 27, 14 |
| T motor step, direction | 4, 13 |
| P home switch | 32 |
| S home switch | 33 |
| motor power present (through a divider to 3.3 V) | 36 |
| guard door switch | 16 |
| label gap sensor | 17 |
| blank in place | 18 |
| FILLED button | 19 |
| box at the filling place | 23 |
| light: waiting for a person | 5 |

Motor power goes through the E-stop relay. Shared wiring rules are in [common](../common/README.md).

## First start
1. Motors off: press each switch by hand and watch `STATUS` change.
2. Press the E-stop: motor power must go off with the ESP32 unplugged.
3. Home it with a hand on the E-stop.
4. Run without cardboard first and watch the slide miss the plunger.
5. Then one box at a time, guard closed, hand on the E-stop.

## Run
```
python packer/packer.py COM6 home
python packer/packer.py COM6 run 5
```

Test again: `python packer/sim.py`, `python packer/calc/sizing.py`, `sh common/cad/build.sh packer`. Hardware licence CERN-OHL-P, code MIT, as in the [main page](../README.md).
