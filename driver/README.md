# Screwdriving robot

A three-axis bench machine. The table moves front to back; the head moves sideways and up and down, and drives M3 screws from a rack on the table. The driver floats on two springs so it presses evenly.

![Screwdriving robot](images/machine.png)

**Designed and simulated only.** Nothing has been printed, wired or run on real hardware.

## Before you build
- M3 only, and someone fills the 87-place screw rack by hand.
- You must make the holder for your part.
- Strength and torque are worked out, not measured.
- Have someone qualified check it before people work near it.

## Results
- Simulation, running the real control code against a pretend machine: [simulation.txt](results/simulation.txt)
  - 192 screws driven, 30 s each
  - 15 fault and safety checks pass
- Strength, motor and tipping sums all pass: [sizing.txt](results/sizing.txt). Lines marked ASSUMED need measuring.
- CAD: 62 parts in 8 positions, no clashes: [clash.txt](results/clash.txt). Print files are closed shapes that fit a 256 mm printer; some need supports.

## Build
Parts: [bom.csv](bom.csv), with cut lengths taken from the model. Belts are estimates, so measure first.
1. Bolt the frame together and square it. Fit both table rails, then the table.
2. Fit the crossbeam, its rail, the head plate (V07) and Z slide (V08).
3. Fit the driver on its spring pins. It must slide up 6 mm by hand and return by itself.
4. Fit the pump plate (V16), hose and nozzle, and the screw rack (V15) on the table.
5. Bolt a holder for your own part to the table so the part cannot turn.

## Wiring
| Signal | ESP32 pin |
|---|---|
| X motor step, direction | 25, 26 |
| Y motor step, direction | 27, 14 |
| Z motor step, direction | 4, 13 |
| X home switch | 32 |
| Y home switch | 33 |
| Z home switch | 15 |
| motor power present (through a divider to 3.3 V) | 36 |
| guard door switch | 34 |
| spring switch, driver pushed up 5 mm | 35 |
| screw held (vacuum switch) | 18 |
| driver at its torque limit | 19 |
| light | 5 |
| driver on | 16 |
| vacuum pump | 23 |
| vent valve | 17 |

Motor power goes through the E-stop relay. Shared wiring rules are in [common](../common/README.md).

## First start
1. Motors off: press each switch by hand and watch `STATUS` change.
2. Press the E-stop: motor power must go off with the ESP32 unplugged.
3. Home it with a hand on the E-stop.
4. Set the torque limit on scrap first. Start low and work up.
5. Set the spring switch to trip at 5 mm.
6. Run one screw into a scrap part with the guard closed.

## Run
```
python driver/driver.py COM6 home
python driver/driver.py COM6 run job.csv
```
`job.csv` has one screw a line: `x,y,top,length` in mm. 0,0 is the middle of the table, `top` is the height of the screw seat above the table. The bit reaches y -120 to 8, and seats 36.5 to 43 mm high for screws up to 12 mm.

Test again: `python driver/sim.py`, `python driver/calc/sizing.py`, `sh common/cad/build.sh driver`. Hardware licence CERN-OHL-P, code MIT, as in the [main page](../README.md).
